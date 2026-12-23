# Secure Account Connection and Authenticated Job Search Integration

State: PARTIAL — revision 4 limits acceptance to existing-account connection, scoped session lifecycle and hook enforcement. Both platform inventories passed native pre/post gates and Indeed passed bounded lifecycle observation. LinkedIn requires authoritative reconciliation of a previous rejected open. Screenshots remain disabled. Authenticated job-content coverage is assigned to the future separate search MCP under the parent plan.

- Issue: [#10](https://github.com/yanx2014/Bank_Job_Reaseach/issues/10)
- Baseline: 81e6cd502e812fae2713f35e84eced2249c6a226
- Approved plan and exact QA evidence: project-private plan history.
- [Revision 3 public artifact inventory](artifacts-r3.json)
- [Authenticated search runbook](../../AUTHENTICATED_SEARCH_RUNBOOK.md)

Existing account connection is in scope. Account registration is excluded. No new visual proof is generated.
- [Parent search plan and future MCP dependency](../2026-12-20-job-search-algorithm-2a8dc6c3/summary.md)
- [Account lifecycle corrective PR #13](https://github.com/yanx2014/Bank_Job_Reaseach/pull/13)
