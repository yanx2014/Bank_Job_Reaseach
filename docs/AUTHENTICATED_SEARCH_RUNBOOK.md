# Authenticated job search integration

The approved specification is tracked under issue #10 and private plan history. The search-only authentication subsystem uses the existing approved job-board CSV, its exact approval ledger, project-owned client controls and existing external account MCP tools. The external server is maintained separately.

## Check the policy

```powershell
.\.venv\Scripts\python.exe -m ats_automation.search.platform_access --root . linkedin list_accounts
```

Legacy CSV rows permit public search and lack explicit authenticated access scope. Authorization fields are mcp_platform, auth_mode, search_scopes, login_scopes, sso_scopes, and auth_operations. Scope maps bind HTTPS origins to operation-specific path prefixes. Derived hosts within the same reviewed approved platform parent domain inherit those paths without per-link approval. Separate registered domains and SSO origins require explicit policy authority. To prepare reviewed authorization fields, use the proposal command with a JSON policy file containing the six fields. Run the existing board approval command only after explicit user approval. A proposal does not activate authentication. Revision 3 migrates obsolete operations to the current contract using `python -m ats_automation.search.platform_access --root . all migrate-status-policy`. Migration changes no domain scope and preserves pending status; it never creates an account-access grant.

```powershell
.\.venv\Scripts\python.exe -m ats_automation.search.platform_access --root . linkedin propose-auth --policy <reviewed-policy.json>
.\.venv\Scripts\python.exe -m ats_automation.search.cli --root . approve boards linkedin
```

## Client and existing MCP tools

The project-owned account client maintains a persistent connection to existing account tools and enforces the approved CSV. The external contract now provides session_status instead of a page-read tool. Verify the tool inventory and argument schema at connection time, and refuse mismatched required capabilities. Its scoped inventory request binds the exact MCP platform mapping and expected catalog revision. Internally it calls the external server tool with that tool's existing signature. The client projects only matching account records into opaque aliases and availability metadata. No raw inventory or session identifiers are logged or stored. The PostToolUse hook independently validates the pre-call approval and the actual scoped response. Current documented Codex hooks lack direct arbitrary MCP result replacement, so filtering occurs within the project client before the model sees the result. The post-hook blocks unsafe results with the supported denial mechanism. Verify native hook delivery in the installed runtime before acceptance.

The client facade uses the project's MCP extra. A reviewed launch configuration must use the canonical project Python for `python -m ats_automation.search.account_mcp_facade --root <project-root> --executable <external-server-python> --server-script <existing-external-server-entrypoint>`. The external script is a trusted dependency path supplied at launch. Register the client as `application_accounts` so its hooks match. A separate raw MCP registration is unnecessary for this workflow. Verify the registered project connection and trust of the reviewed hooks before live account calls. Machine-local configuration is ignored by Git.

The native project hook denies direct raw account-server calls. Use the reviewed client entry point and the conditional skills. Never access protected authentication storage directly. The filesystem lexical guard is supplemental; OS-level isolation and server-side browser origin/identity guarantees are external and unverified. No administrator action, server configuration change or server source change is part of this project.

## Live use and search coverage

Validate existing MCP registration or an approved connection to the unchanged server. The external tool may require hands-on account authentication. Use provider-specific approved login/search scopes, user login where required, an owned session, bounded retries and safe cleanup. Do not retry an uncertain operation until the result is reconciled. Preserve user cancellation and MFA/CAPTCHA/terms handoff. No new account registration.

For bounded existing-account observations use `python -m ats_automation.search.cli observe-authenticated-target linkedin --market US` (or `indeed`). The command uses an existing unambiguous account only, closes its scoped browser, and reports missing inventory/selection explicitly. It does not initiate a login. `--target-id` can scope the probe to a planned search target. Each explicit account inventory read has at most three total attempts, including the first; ambiguous login/session-open outcomes remain durably blocked until reconciled.

The existing MCP tools provide session lifecycle and final URL/title from opening or navigation. Session status reports live state or an end reason retained for 60 seconds. It supplies no job content, filter state or current URL. The project keeps screenshot operations disabled and never accesses the protected screenshot path. Machine-wide list_sessions is filtered to owned opaque references. Use status to reconcile uncertain cleanup for owned handles, and retain durable ambiguity when terminal effects cannot be verified. Native facade operations require current scope approval. Internal cleanup of already owned handles remains available when the catalog is revoked.

Use independently authorized read-only browser observations and validated source receipts to establish exact search constraints, native filters, pagination, listings and full descriptions. Attribute separate browser observations to their actual context. MCP lifecycle-only coverage remains partial and does not establish authentication or job content. Search remains read-only. Report unavailable providers, native hook acceptance and actual source coverage separately from synthetic tests.

Use Markdown reports, test output logs and structured manifests. No image, screenshot or video proof.
## Revision 4 acceptance boundary

Verify approved account inventory, existing-account connection or reuse, exact approved destination, owned session status, and terminal cleanup. Confirm actual signed-in identity through a visible user-assisted session when required. An earlier ambiguous mutation requires authoritative evidence bound to that operation before reconciliation. Complete job-content capture, native filter execution and pagination belong to the separately planned job-search MCP under the parent search plan. Existing account tools and screenshot denial remain unchanged.

## Code Mode account MCP exposure

The verified machine-local project configuration uses:

```toml
[features]
code_mode = true
code_mode_tool_search = true

[mcp_servers.application_accounts]
omit_tools_from = ["direct", "deferred"]
```

These settings belong to the existing ignored .codex/config.toml registration; preserve its reviewed launch arguments. In Codex, discover the seven permitted facade tools with Code Mode tool search and invoke them through Code Mode. Require the existing platform and protected-storage PreToolUse hooks and the scoped list_accounts PostToolUse hook for native account operations. If discovery, trusted hook delivery or authorization cannot be verified, report blocked or partial coverage. Keep the approved CSV, scoped aliases, ownership, reconciliation, and screenshot denial in force.

The explicit observe-authenticated-target project CLI remains a separate client-only verification route with independent CSV and client checks. Its results cannot prove native Code Mode hook delivery. Code Mode exposure is a Codex configuration boundary; the existing filesystem guard remains supplemental to OS access control.

The current native Code Mode smoke verified six distinct existing-account lifecycle tools on LinkedIn, native unauthorized-platform and protected-storage denials, scoped inventory binding, and terminal cleanup. The seven-tool inventory includes connect_account, whose synthetic and authorization cases passed; a new live login was not repeated. The separate future job-search MCP still requires its own transport, ownership and authorization specification. See the [acceptance record](JOB_SEARCH_ACCEPTANCE.md).
