# Approved project plan 2026-12-20-job-search-algorithm-2a8dc6c3

State: PARTIAL

Baseline: 7ec931911148a74a8e2c74adb648448650cb29d8

Tested source revision: abad7942ce604a2deebaecaa55bf622dc4994725

See [artifact manifest](artifacts.json) for changed files. Full approval and acceptance evidence is retained in project-private storage.

## Revision 4 — Future authenticated-search MCP

A separate job-search MCP is a future roadmap dependency for authenticated job-content discovery, native filters, pagination, expanded descriptions and canonical offer receipts. Its browser ownership, transport, approved CSV enforcement, adapters and test specification will be designed and approved as a distinct implementation step. The [account connection plan](../2026-12-21-authenticated-search-6b13f8a2/summary.md) supplies accepted account/session validation. The separate content MCP remains a future implementation step. Existing parent search acceptance remains partial until the live content work is verified.

## Code Mode compatibility follow-up

Issue #16 records the verified machine-local Code Mode-only account-tool exposure. Independent scope review determined that approved revision 4 already accommodates this exposure change. The account facade, policy, hooks and acceptance gates are the same. The native smoke supplies additional existing-account lifecycle evidence; the parent content coverage gate remains open. See [the acceptance record](../../JOB_SEARCH_ACCEPTANCE.md) and [operating contract](../../AUTHENTICATED_SEARCH_RUNBOOK.md).
