# 0001 — Local production and risk-based governance

Status: accepted on 2026-12-20 by the project owner.

Change: [issue #3](https://github.com/yanx2014/Bank_Job_Reaseach/issues/3).

Context: The existing Python ATS package, CLI, MCP server and fixtures already have CI. The restored branch is the integration branch. The owner requires lifecycle governance, traceability and complete retrieval/recovery.

Decision: Keep the package layout and approved document paths. Use GitHub issues and PRs as the change history, a documentation index for retrieval, risk-based review and tagged source releases with Windows-local deployment. Use encrypted, portable private backups of explicitly allowed durable runtime state. Isolate restored state until external effects are reconciled and fresh authorization obtained.

Consequences: CI verifies synthetic workflows, local production health is separately recorded, and existing live ATS acceptance rules remain enforced. Credentials and browser session caches are recovered through their providers instead of being exported. The approved plan is available in the private planning workspace.
