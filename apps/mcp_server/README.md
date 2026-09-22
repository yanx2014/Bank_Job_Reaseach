# ChatGPT MCP bridge

This directory is reserved for the ChatGPT-facing MCP server. Phase 1 defines the
safe result contract in `schemas/mcp_tool_contract.schema.json`; it does not expose
the local database, browser, mailbox or credential manager to a remote service.

The bridge will be added only after authentication, origin allowlisting, tool-level
authorization and audit controls have tests. Its tools will return status and
non-secret references, never credentials, mailbox bodies, verification codes,
reset links, cookies or access tokens.

