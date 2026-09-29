from __future__ import annotations

import os

from ats_automation.database import WorkflowDatabase
from ats_automation.mcp_facade import SafeMcpFacade

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:  # pragma: no cover - optional runtime dependency
    raise SystemExit("Install the MCP extra with: pip install -e '.[mcp]'") from exc


database_path = os.environ.get("ATS_AUTOMATION_DB", "runtime/ats_automation.db")
facade = SafeMcpFacade(WorkflowDatabase(database_path))
mcp = FastMCP(
    "ATS secure control plane",
    instructions=(
        "Expose only non-secret ATS status and approval controls. "
        "Never request or return passwords, verification codes, reset links, cookies, "
        "mailbox bodies, service-account tokens, or Microsoft access tokens."
    ),
)


@mcp.tool()
def application_status(job_key: str) -> dict[str, object]:
    """Read safe application/checkpoint state; never resumes browser actions."""
    return facade.application_status(job_key).as_dict()


@mcp.tool()
def request_submission_action(
    job_key: str,
    ttl_minutes: int = 30,
) -> dict[str, object]:
    """Request a short-lived approval; never clicks the ATS submit action."""
    return facade.request_submission_action(
        job_key=job_key,
        ttl_minutes=ttl_minutes,
    ).as_dict()


@mcp.tool()
def approve_submission_action(job_key: str, approval_id: str) -> dict[str, object]:
    """Approve one job-bound submission action; never executes it through MCP."""
    return facade.approve_submission_action(
        job_key=job_key,
        approval_id=approval_id,
    ).as_dict()


@mcp.tool()
def auth_status(job_key: str, account_key: str) -> dict[str, object]:
    """Read non-secret authentication status for one job and ATS account."""
    return facade.auth_status(job_key, account_key).as_dict()


@mcp.tool()
def request_auth_action(
    job_key: str,
    account_key: str,
    action: str,
    ttl_minutes: int = 30,
) -> dict[str, object]:
    """Request approval for create_account or reset_password; never performs it."""
    return facade.request_auth_action(
        job_key=job_key,
        account_key=account_key,
        action=action,
        ttl_minutes=ttl_minutes,
    ).as_dict()


@mcp.tool()
def approve_auth_action(approval_id: str) -> dict[str, object]:
    """Approve one previously requested, origin-bound authentication action."""
    return facade.approve_auth_action(approval_id).as_dict()


@mcp.tool()
def request_campaign_authorization(
    label: str,
    actions: list[str],
    countries: list[str],
    platforms: list[str],
    ttl_days: int = 30,
) -> dict[str, object]:
    """Request one explicit, scope-limited campaign mandate."""
    return facade.request_campaign_authorization(
        label=label,
        actions=actions,
        countries=countries,
        platforms=platforms,
        ttl_days=ttl_days,
    ).as_dict()


@mcp.tool()
def approve_campaign_authorization(authorization_id: str) -> dict[str, object]:
    """Activate one pending campaign mandate after explicit user approval."""
    return facade.approve_campaign_authorization(authorization_id).as_dict()


@mcp.tool()
def authorize_auth_action(
    authorization_id: str,
    job_key: str,
    account_key: str,
    action: str,
    ttl_minutes: int = 30,
) -> dict[str, object]:
    """Derive an audited one-use auth approval from an active campaign mandate."""
    return facade.authorize_auth_action(
        authorization_id=authorization_id,
        job_key=job_key,
        account_key=account_key,
        action=action,
        ttl_minutes=ttl_minutes,
    ).as_dict()


@mcp.tool()
def authorize_submission_action(
    authorization_id: str,
    job_key: str,
    ttl_minutes: int = 30,
) -> dict[str, object]:
    """Derive an audited one-use submission approval from an active mandate."""
    return facade.authorize_submission_action(
        authorization_id=authorization_id,
        job_key=job_key,
        ttl_minutes=ttl_minutes,
    ).as_dict()


if __name__ == "__main__":
    mcp.run(transport=os.environ.get("ATS_MCP_TRANSPORT", "stdio"))
