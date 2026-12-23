"""Fail-closed platform authorization using the approved platform CSV only.

This module performs no vault access and no network calls. The service must
verify DNS/network destinations and browser redirects at execution time.
"""
from __future__ import annotations

import ipaddress
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .catalog import (
    AUTH_FIELDS, DEFERRED_PROVIDERS, unique_json_pairs, authorization_snapshot,
    load_catalog, revision, write_catalog,
)


AUTH_MODES = {"required", "preferred", "when-needed"}
INVENTORY_OPERATIONS = {"list_accounts", "list_sessions"}
LOGIN_OPERATIONS = {"connect_account", "login_redirect"}
SEARCH_OPERATIONS = {"open_session", "session_navigate", "session_status"}
# Earlier revisions proposed content/interactive operations that are absent
# from the observed external MCP contract. The CSV migration never turns them
# into newly approved operations.
OBSOLETE_OPERATIONS = {
    "session_read_page", "session_health", "session_search",
    "session_apply_filters", "session_enumerate_results", "session_next_page",
    "session_expand_description", "session_extract_detail", "session_inspect",
}
OPERATIONS = INVENTORY_OPERATIONS | LOGIN_OPERATIONS | SEARCH_OPERATIONS | {"close_session"}
PLATFORM_NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,126}")
HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
AMBIGUOUS_ESCAPE = re.compile(r"%(?:2e|2f|5c|25|00|3f|23)", re.IGNORECASE)
ScopeMap = dict[str, tuple[str, ...]]
# Reviewed provider-to-registered-domain bindings. Merely choosing a public
# suffix (such as co.uk) as the MCP platform must never expand authority.
PROVIDER_PARENT_DOMAINS = {
    "linkedin": frozenset({"linkedin.com"}),
    "indeed": frozenset({"indeed.com", "indeed.fr", "indeed.co.uk"}),
}


@dataclass(frozen=True)
class AccessDecision:
    """Safe authorization decision; the fields contain only public policy."""
    allowed: bool
    reason: str
    platform_id: str = ""
    mcp_platform: str = ""
    operation: str = ""
    revision: str = ""
    auth_mode: str = ""
    search_scopes: ScopeMap = field(default_factory=dict)
    login_scopes: ScopeMap = field(default_factory=dict)
    sso_scopes: ScopeMap = field(default_factory=dict)


def url_scope(url: str) -> tuple[str, str]:
    """Parse a canonical HTTPS origin and unambiguous path for scope matching."""
    if (not isinstance(url, str) or not url
            or any(ord(char) < 33 or ord(char) == 127 for char in url)
            or "\\" in url):
        raise ValueError("invalid_target")
    parts = urlsplit(url)
    host = parts.hostname or ""
    if (parts.scheme != "https" or not host or parts.username is not None
            or parts.password is not None or parts.port is not None
            or parts.netloc.lower() != host or "." not in host
            or not all(HOST_LABEL.fullmatch(label) for label in host.split("."))
            or host.endswith((".localhost", ".local", ".internal", ".invalid", ".onion"))):
        raise ValueError("invalid_target")
    # Reject numeric IP destinations (including ambiguous browser IPv4 spellings).
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if host.rsplit(".", 1)[-1].isdigit() or re.fullmatch(r"(?:0x[0-9a-f]+|[0-9]+)(?:\.(?:0x[0-9a-f]+|[0-9]+))*", host):
            raise ValueError("invalid_target")
    else:
        raise ValueError("invalid_target")
    raw_path = parts.path or "/"
    if AMBIGUOUS_ESCAPE.search(raw_path) or re.search(r"%(?![0-9a-fA-F]{2})", raw_path):
        raise ValueError("invalid_path")
    path = unquote(raw_path, errors="strict")
    if (any(segment in (".", "..") for segment in path.split("/"))
            or any(ord(char) < 32 or ord(char) == 127 for char in path)
            or "\\" in path or "//" in path):
        raise ValueError("invalid_path")
    return f"https://{host}", path


def _same_parent(host: str, parent: str) -> bool:
    return host == parent or host.endswith("." + parent)


def matches_scope(url: str, scopes: ScopeMap, *, approved_parent: str | None = None) -> bool:
    """Match exact HTTPS origin/path, or inherited paths in a reviewed parent domain.

    The caller may supply a registered parent only after checking its provider
    mapping and the approved CSV. Exact external scopes and SSO stay separate.
    """
    try:
        origin, path = url_scope(url)
        prefixes = list(scopes.get(origin, ()))
        if approved_parent and _same_parent(urlsplit(origin).hostname or "", approved_parent):
            for seed_origin, seed_prefixes in scopes.items():
                if _same_parent(urlsplit(seed_origin).hostname or "", approved_parent):
                    prefixes.extend(seed_prefixes)
        return any(prefix == "/" or path == prefix or path.startswith(prefix + "/")
                   for prefix in prefixes)
    except (ValueError, UnicodeError, TypeError):
        return False


def _parse_scopes(value: str) -> ScopeMap:
    if not value:
        return {}
    raw = json.loads(value, object_pairs_hook=unique_json_pairs)
    if not isinstance(raw, dict):
        raise ValueError("invalid_scope")
    scopes = {}
    for origin, paths in raw.items():
        parsed, _ = url_scope(origin)
        if origin != parsed or not isinstance(paths, list) or not paths:
            raise ValueError("invalid_scope")
        normalized = []
        for prefix in paths:
            if (not isinstance(prefix, str) or not prefix.startswith("/")
                    or "?" in prefix or "#" in prefix or "%" in prefix):
                raise ValueError("invalid_scope")
            _, valid = url_scope(origin + prefix)
            if prefix != valid or (prefix != "/" and prefix.endswith("/")):
                raise ValueError("invalid_scope")
            normalized.append(prefix)
        if len(set(normalized)) != len(normalized):
            raise ValueError("duplicate_scope")
        scopes[origin] = tuple(normalized)
    return scopes


def _parse_operations(value: str) -> frozenset[str]:
    raw = json.loads(value)
    if not isinstance(raw, list) or not raw or any(not isinstance(item, str) for item in raw):
        raise ValueError("invalid_operations")
    operations = frozenset(raw)
    if len(operations) != len(raw) or not operations <= OPERATIONS:
        raise ValueError("invalid_operations")
    return operations


class PlatformAccess:
    """Authorize a single operation against a trusted root's canonical CSV.

    Set root in trusted configuration, never from untrusted tool parameters.
    Legacy rows remain searchable publicly but cannot authorize authentication.
    Approval fingerprints bind every authorization field to the existing ledger.
    """

    def __init__(self, root: Path):
        self.catalog_path = Path(root).absolute() / "runtime/private/search/approved_job_boards.csv"

    def authorize_url(self, operation: str, url: str, *,
                      extra_origins: tuple[str, ...] = (),
                      expected_revision: str | None = None) -> AccessDecision:
        """Resolve an original MCP login request lacking a platform argument.

        Bind the choice to the same catalog revision across authorization
        checks. A shared login URL cannot confer authority to either platform.
        The native tool receives its original URL and domain inputs only.
        """
        if operation != "connect_account":
            return AccessDecision(False, "explicit_platform_required")
        try:
            ledger_path = self.catalog_path.with_suffix(".approvals.json")
            if (self.catalog_path.resolve(strict=True) != self.catalog_path
                    or ledger_path.resolve(strict=True) != ledger_path):
                return AccessDecision(False, "invalid_catalog_path")
            rows, policy_revision = authorization_snapshot(self.catalog_path)
            if expected_revision is not None and expected_revision != policy_revision:
                return AccessDecision(False, "stale_catalog_revision")
            approved = []
            for row in rows:
                decision = self.authorize(row["id"], operation, url,
                                          extra_origins=extra_origins,
                                          expected_revision=policy_revision)
                if decision.allowed:
                    approved.append(decision)
            if len(approved) != 1:
                return AccessDecision(False, "unknown_or_ambiguous_platform")
            return approved[0]
        except (OSError, ValueError, UnicodeError, TypeError, KeyError):
            return AccessDecision(False, "invalid_catalog_authorization")

    def authorize(self, platform: str, operation: str, url: str | None = None, *,
                  extra_origins: tuple[str, ...] = (),
                  expected_revision: str | None = None,
                  catalog_path: Path | None = None) -> AccessDecision:
        """Return a scoped decision or a safe denial without showing raw inputs."""
        def deny(reason: str) -> AccessDecision:
            return AccessDecision(False, reason)

        if (not isinstance(platform, str) or not PLATFORM_NAME.fullmatch(platform)
                or not isinstance(operation, str) or operation not in OPERATIONS):
            return deny("invalid_scope")
        try:
            if catalog_path is not None and Path(catalog_path).absolute() != self.catalog_path:
                return deny("invalid_catalog_path")
            ledger_path = self.catalog_path.with_suffix(".approvals.json")
            # Refuse relocated catalog/ledger files, including Windows junctions.
            if (self.catalog_path.resolve(strict=True) != self.catalog_path
                    or ledger_path.resolve(strict=True) != ledger_path):
                return deny("invalid_catalog_path")
            rows, policy_revision = authorization_snapshot(self.catalog_path)
            if expected_revision is not None and expected_revision != policy_revision:
                return deny("stale_catalog_revision")
            matching = [row for row in rows
                        if platform in (row["id"], row["mcp_platform"])]
            if len(matching) != 1:
                return deny("unknown_or_ambiguous_platform")
            row = matching[0]
            mcp_name = row["mcp_platform"]
            if (row["provider"] in DEFERRED_PROVIDERS or row["enabled"] != "true"
                    or row["approval"] != "approved"):
                return deny("platform_not_approved")
            if not row.get("_auth_approved") or not any(row[name] for name in AUTH_FIELDS):
                return deny("authentication_not_approved")
            if (not PLATFORM_NAME.fullmatch(mcp_name)
                    or row["auth_mode"] not in AUTH_MODES
                    or sum(mcp_name in (candidate["id"], candidate["mcp_platform"])
                           for candidate in rows) != 1):
                return deny("invalid_platform_mapping")
            search = _parse_scopes(row["search_scopes"])
            login = _parse_scopes(row["login_scopes"])
            sso = _parse_scopes(row["sso_scopes"])
            operations = _parse_operations(row["auth_operations"])
            if not search or operation not in operations:
                return deny("operation_not_approved")
            if row["tenant"] and row["provider"] != "workday":
                # A non-root prefix alone cannot establish tenant ownership.
                # Other tenant-bearing platforms require a reviewed provider mapping.
                return deny("tenant_mapping_unsupported")
            if row["provider"] == "workday":
                if not row["tenant"] or any("/" in prefixes for scope in (search, login)
                                            for prefixes in scope.values()):
                    return deny("tenant_scope_missing")
                if row["provider"] == "workday":
                    # Existing Workday adapter identifies a site as host/site.
                    # Restrict all search/login paths to that exact site, with an
                    # optional locale prefix, to prevent cross-tenant expansion.
                    host, sep, site = row["tenant"].partition("/")
                    origin = f"https://{host}"
                    if (not sep or not re.fullmatch(r"[A-Za-z0-9_-]+", site)
                            or not host.endswith(".myworkdayjobs.com")
                            or any(set(scope) - {origin} for scope in (search, login))
                            or any(not re.match(r"^/(?:[a-z]{2}-[A-Z]{2}/)?"
                                               + re.escape(site) + r"(?:/|$)", prefix)
                                   for scope in (search, login)
                                   for prefixes in scope.values() for prefix in prefixes)):
                        return deny("tenant_scope_mismatch")
            parent = (mcp_name if mcp_name in PROVIDER_PARENT_DOMAINS.get(row["provider"], ())
                      and not row["tenant"] else None)
            if operation in LOGIN_OPERATIONS:
                if not url or not (
                    matches_scope(url, login, approved_parent=parent) or
                    (operation == "login_redirect" and matches_scope(url, sso))
                ):
                    return deny("login_origin_not_approved")
                if not isinstance(extra_origins, (tuple, list)) or any(
                    not isinstance(origin, str) or origin not in sso
                    for origin in extra_origins
                ):
                    return deny("sso_origin_not_approved")
            elif extra_origins:
                return deny("sso_not_allowed")
            elif operation in SEARCH_OPERATIONS:
                if not url or not matches_scope(url, search, approved_parent=parent):
                    return deny("search_origin_not_approved")
            elif url is not None:
                return deny("unexpected_url")
            return AccessDecision(True, "approved", row["id"], mcp_name, operation,
                                  policy_revision, row["auth_mode"], search, login, sso)
        except (OSError, ValueError, UnicodeError, TypeError, KeyError):
            return deny("invalid_catalog_authorization")

def propose_authentication(root: Path, platform: str, policy: dict) -> str:
    """Stage an authentication scope for later explicit approval.

    A proposal does not add a platform or give it authentication rights.
    Existing public search approval survives an auth-only policy edit.
    """
    if not isinstance(policy, dict) or set(policy) != set(AUTH_FIELDS):
        raise ValueError("invalid_auth_policy")
    path = PlatformAccess(root).catalog_path
    current_revision = revision(path)
    rows = load_catalog(path)
    matching = [row for row in rows if row["id"] == platform]
    if len(matching) != 1 or matching[0]["provider"] in DEFERRED_PROVIDERS:
        raise ValueError("unknown_or_deferred_platform")
    scope_fields = {"search_scopes", "login_scopes", "sso_scopes", "auth_operations"}
    values = {}
    for key in AUTH_FIELDS:
        if key in scope_fields:
            values[key] = json.dumps(policy[key], sort_keys=True, separators=(",", ":"))
        elif not isinstance(policy[key], str):
            raise ValueError("invalid_auth_policy")
        else:
            values[key] = policy[key]
    if (not PLATFORM_NAME.fullmatch(values["mcp_platform"])
            or values["auth_mode"] not in AUTH_MODES
            or not _parse_scopes(values["search_scopes"])):
        raise ValueError("invalid_auth_policy")
    _parse_scopes(values["login_scopes"])
    _parse_scopes(values["sso_scopes"])
    _parse_operations(values["auth_operations"])
    matching[0].update(values)
    write_catalog(path, rows, current_revision)
    return revision(path)


def migrate_status_policy(root: Path) -> int:
    """Stage contract-compatible CSV operations without adding approvals.

    A previous page-read permission can be proposed as lifecycle-only status.
    Other retired operations are removed. A changed auth fingerprint must
    remain pending until explicitly authorized under the current contract.
    """
    path = PlatformAccess(root).catalog_path
    current_revision = revision(path)
    rows = load_catalog(path)
    changed = 0
    for row in rows:
        if not row["auth_operations"]:
            continue
        operations = json.loads(row["auth_operations"])
        if (not isinstance(operations, list)
                or any(not isinstance(item, str) for item in operations)
                or len(set(operations)) != len(operations)
                or not set(operations) <= OPERATIONS | OBSOLETE_OPERATIONS):
            raise ValueError("invalid_migration_operation")
        migrated = list(dict.fromkeys(
            "session_status" if item == "session_read_page" else item
            for item in operations
            if item not in OBSOLETE_OPERATIONS or item == "session_read_page"
        ))
        if migrated != operations:
            row["auth_operations"] = json.dumps(migrated, separators=(",", ":"))
            changed += 1
    if changed:
        write_catalog(path, rows, current_revision)
    return changed


def main(argv: list[str] | None = None) -> int:
    """Inspect access or explicitly stage a policy proposal without approval."""
    import argparse
    from dataclasses import asdict

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("platform")
    parser.add_argument("operation")
    parser.add_argument("--url")
    parser.add_argument("--policy", type=Path,
                        help="JSON file for a propose-auth operation; does not approve")
    args = parser.parse_args(argv)
    if args.operation == "migrate-status-policy":
        if args.platform != "all" or args.policy is not None or args.url is not None:
            parser.error("migrate-status-policy requires platform all and no additional arguments")
        try:
            changed = migrate_status_policy(args.root)
        except (OSError, ValueError, TypeError, KeyError, RuntimeError):
            print(json.dumps({"status": "error", "reason": "migration_rejected"}))
            return 1
        print(json.dumps({"status": "migrated", "rows_changed": changed}))
        return 0
    if args.operation == "propose-auth":
        if args.policy is None or args.url is not None:
            parser.error("propose-auth requires --policy and no --url")
        try:
            policy = json.loads(args.policy.read_text(encoding="utf-8"), object_pairs_hook=unique_json_pairs)
            policy_revision = propose_authentication(args.root, args.platform, policy)
        except (OSError, ValueError, TypeError, KeyError, RuntimeError):
            print(json.dumps({"status": "error", "reason": "proposal_rejected"}))
            return 1
        print(json.dumps({"status": "proposed", "csv_revision": policy_revision}))
        return 0
    if args.policy is not None:
        parser.error("--policy requires propose-auth")
    decision = PlatformAccess(args.root).authorize(args.platform, args.operation, args.url)
    print(json.dumps(asdict(decision), sort_keys=True))
    return 0 if decision.allowed else 1


if __name__ == "__main__":
    raise SystemExit(main())
