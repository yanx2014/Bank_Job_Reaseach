# Authenticated job search integration

The approved specification is tracked under issue #10 and private plan history. The search-only authentication subsystem requires the existing approved job-board CSV, its exact approval ledger, a reviewed isolated account MCP broker and trusted hooks.

## Current development state

The local validator is available for read-only inspection. The deployed authenticated browser service is pending. The native MCP pre-hook blocks every account-server operation until a reviewed isolated service is registered. The deterministic CSV admission and post-hook projection logic are exercised separately with synthetic fixtures. No real vault or browser is opened by these commands.

```powershell
.\.venv\Scripts\python.exe -m ats_automation.search.platform_access --root . linkedin list_accounts
```

Use the canonical root. Legacy CSV rows permit public search and lack explicit authenticated access scope. Authorization fields are mcp_platform, auth_mode, search_scopes, login_scopes, sso_scopes, and auth_operations. Scope maps bind exact HTTPS origins to explicit path prefixes. An approved policy edit requires an explicit ledger update. To prepare reviewed authorization fields, use the proposal command with a JSON policy file containing the six fields. Run the existing board approval command only after explicit user approval; a proposal does not activate authentication.

```powershell
.\.venv\Scripts\python.exe -m ats_automation.search.platform_access --root . linkedin propose-auth --policy <reviewed-policy.json>
.\.venv\Scripts\python.exe -m ats_automation.search.cli --root . approve boards linkedin
```

Do not invent regional login/search endpoints. A service-controlled policy publication process remains mandatory to prevent agent-side changes from granting privileges.

## Account inventory contract

After the approved CSV lookup, call list_accounts with the exact MCP platform mapping and expected_revision. The service returns a structured wrapper plus JSON text with status, count and a scoped accounts array. Successful records contain platform, account_alias and persistent only. The PostToolUse gate independently revalidates the recorded pre-call approval and the actual response. Unexpected fields or another platform's data cause rejection. Current documented Codex hooks cannot directly replace arbitrary structured MCP output, so the broker must sanitize and filter before returning the result. The post-hook blocks unsafe results using the supported block mechanism. Native hook acceptance still needs an observed synthetic test in the installed runtime.

## Production prerequisites

- A reviewed account MCP service release under a distinct Windows identity or an equivalent demonstrably isolated broker. Restrict its executable, configuration and approved policy snapshot to service-controlled permissions. The agent and arbitrary child processes must not be able to access the protected authentication directories.
- Provisioning requires an authorized administrator. Establish recovery and user-facing interactive login handoff first. Existing DPAPI-encrypted material is user-bound; the deployment must use a supported supervised migration or fresh existing-account authentication. Never copy key material into the search repository.
- Verify safe migration on synthetic storage and test the actual effective identity/ACL boundary. Do not run real account tools or install the live MCP integration until the boundary is confirmed.
- Register the reviewed server endpoint on Codex after deployment. Review/trust exact project hook definitions and verify all native pre/post behavior using synthetic responses.
- Approve the exact provider-specific auth/search scopes in the canonical CSV and publish reviewed policy. Then validate persistent identity and authorized read-only job discovery.

Record original text logs, exact tested versions and Markdown acceptance evidence. A lexical path hook is supplemental to OS isolation. No screenshot or video proof.
