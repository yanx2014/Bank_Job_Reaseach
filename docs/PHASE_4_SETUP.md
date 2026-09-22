# Phase 4 Local Security Setup

The code is implemented, but it cannot access a vault or mailbox until the local
providers are enrolled. Perform this setup on the machine that will run the browser
companion. Never paste any token, password, verification code or reset link into
ChatGPT or a GitHub file.

## 1. Install the local dependencies

```bash
python -m pip install -e ".[phase4]"
python -m playwright install chromium
```

Install the 1Password CLI separately and confirm `op --version` works.

## 2. Create the dedicated 1Password boundary

1. Create a vault named `Job Applications`.
2. Create one Login item per exact ATS account or employer origin.
3. Use the standard `username` and `password` fields.
4. Create a service account with read-only access to this vault only.
5. Do not grant access to personal, banking, identity or unrelated vaults.

Store the service-account token through the hidden local prompt:

```bash
ats-automation auth-store-1password-token
```

The token is saved in the operating-system credential store. It is not written to
the repository, SQLite database or shell history.

## 3. Register a Microsoft application

Create a Microsoft Entra application that supports personal Microsoft accounts.
Enable public-client device-code authentication and grant delegated `Mail.Read`.
Do not grant `Mail.ReadWrite`, application-wide mailbox access or mail-send scopes.

Put the non-secret application client ID in the local process environment:

```powershell
$Env:ATS_GRAPH_CLIENT_ID = "your-application-client-id"
```

The first Outlook verification run starts Microsoft's device authorization. The
MSAL token cache is then stored in the operating-system credential store. Only the
approved mailbox `yann.brou222@outlook.com` is accepted by policy.

## 4. Register ATS metadata

Register only the exact HTTPS origin. The credential alias identifies an item, not
a field, and is safe to version because it contains no credential value.

```bash
ats-automation register-account \
  --account-key "greenhouse:example" \
  --platform Greenhouse \
  --origin "https://jobs.example.com" \
  --employer "Example" \
  --identifier-hint "yann.brou222@outlook.com" \
  --credential-alias "op://Job Applications/Example ATS"
```

Check readiness without revealing any secret:

```bash
ats-automation auth-provider-check
```

## 5. MCP development connection

Install the MCP extra and run the restricted server:

```bash
python -m pip install -e ".[mcp]"
ATS_AUTOMATION_DB=runtime/ats_automation.db \
  ATS_MCP_TRANSPORT=streamable-http \
  python apps/mcp_server/server.py
```

Before connecting it to ChatGPT developer mode, add transport authentication and
use a private secure tunnel. The MCP tools expose only authentication status and
approval records. Live vault and mailbox operations remain inside the local
companion.

## Non-negotiable boundary

- Passwords remain in 1Password.
- The 1Password service-account token and MSAL cache remain in the OS keyring.
- Codes, links and mailbox bodies exist only transiently inside the local broker.
- GitHub stores only origin, provider alias, hashes, status and timestamps.
- CAPTCHA, MFA, lockouts and ambiguous verification messages pause for the user.
- Account creation, password reset and final application submission each require a
  separate short-lived approval.
