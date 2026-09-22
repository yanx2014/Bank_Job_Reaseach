# ChatGPT MCP bridge

This directory contains the Phase 4 ChatGPT-facing MCP control plane. It exposes
only non-secret status and approval operations through
`schemas/mcp_tool_contract.schema.json`. The server does not expose the browser,
mailbox, credential manager or local database as open-ended tools.

Its tools return status and non-secret references, never credentials, mailbox
bodies, verification codes, reset links, cookies or access tokens. Credential and
mailbox material remains inside the local companion process.

Install and run the development server locally:

```bash
python -m pip install -e ".[mcp]"
ATS_AUTOMATION_DB=runtime/ats_automation.db \
  python apps/mcp_server/server.py
```

The default transport is `stdio`. Set `ATS_MCP_TRANSPORT=streamable-http` for a
private development endpoint and protect it with authentication before connecting
it to ChatGPT developer mode. Do not expose an unauthenticated local server to the
internet.
