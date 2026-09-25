# Phase 5 SeleniumBase and CAPTCHA Plan

## Decision

Phase 5 uses SeleniumBase as part of the browser architecture. SeleniumBase starts
a visible persistent Chromium session and the existing synchronous Playwright
adapter attaches to it through Chrome DevTools Protocol (CDP). CAPTCHA handling is
manual-only: detection pauses the affected application, preserves a secret-free
checkpoint, emits a high-priority notification and keeps the browser open for the
user. The workflow resumes only after the challenge disappears.

This deliberately uses SeleniumBase for browser startup and session reliability,
not its CAPTCHA-solving or automatic challenge-clicking helpers. That boundary is
required by the approved CAPTCHA policy.

## Analysis of the three SeleniumBase Playwright formats

The upstream SeleniumBase documentation defines three Stealthy Playwright formats:

1. `sb_cdp` synchronous format: CDP launches Chromium without WebDriver and
   synchronous Playwright attaches with `connect_over_cdp()`. It has the smallest
   integration surface and matches the current synchronous Phase 3/4 code.
2. `SB()` nested synchronous format: WebDriver launches the browser, SeleniumBase
   activates CDP, and Playwright attaches inside the `SB()` context. It provides
   WebDriver, SeleniumBase, CDP and Playwright APIs, but adds a modified driver and
   lifecycle that this project does not need.
3. `cdp_driver` asynchronous format: CDP launches Chromium and async Playwright
   attaches. It is suitable for concurrent sessions, but adopting it now would
   require rewriting the synchronous browser, authentication and test contracts.

Selected format: `sb_cdp` synchronous. The project keeps Playwright locators and
form logic while SeleniumBase owns browser startup. No silent fallback to the plain
Playwright runtime is allowed when the configured SeleniumBase runtime is missing.

## Runtime sequence

1. Load `config/browser_policy.json` and create the ignored
   `runtime/browser-profile` directory.
2. Start headed Chromium with `seleniumbase.sb_cdp.Chrome()` using that dedicated
   profile. Never reuse a normal personal Chrome profile.
3. Read the local CDP endpoint and attach synchronous Playwright with
   `chromium.connect_over_cdp()`.
4. Navigate only to an allowlisted HTTPS ATS origin.
5. Inspect the main document and child frames for reCAPTCHA, hCaptcha, Cloudflare
   Turnstile, Arkose/FunCaptcha, DataDome, PerimeterX and generic CAPTCHA signals.
6. If detected, write the existing secret-free browser checkpoint, ring the
   terminal bell, show a Windows notification containing only ATS name, job key and
   origin, and poll without interacting with the challenge.
7. After the user solves it, confirm the CAPTCHA signal is gone and run preparation
   again from the saved workflow state.
8. If the 30-minute wait expires, close the runtime cleanly and leave the job in a
   resumable paused state.

## Account-management sequence

For each exact ATS origin, search 1Password first. If there is no saved credential,
check the ATS with `yann.brou222@outlook.com`. Reset an existing account only after
origin-bound approval; otherwise create a new account after approval. Generate and
store every password inside 1Password, and complete expected verification through
the restricted Outlook broker without exposing the link or code.

If a username is required, the only allowed sequence is:

1. `yannebrou`
2. `yannebrou_`
3. `yannebrou__`
4. `yannebrou___`

After the fourth rejection, stop and notify the user.

## Verification gates

- Unit tests verify CAPTCHA priority, French text detection, policy loading and the
  exact four username candidates.
- Existing tests must continue to prove that CAPTCHA pauses before form filling and
  that checkpoints do not contain answers or secrets.
- A headed local smoke test must confirm SeleniumBase startup, Playwright CDP
  attachment, persistent profile reuse and manual pause/resume on a controlled test
  page before any live ATS pilot.
- Greenhouse and SuccessFactors pilots remain final Phase 5 acceptance tests.
- Final submission remains disabled and still requires the existing one-use user
  approval.

## Upstream references

- SeleniumBase Stealthy Playwright formats:
  https://seleniumbase.io/examples/cdp_mode/playwright/ReadMe/
- SeleniumBase CDP Mode:
  https://seleniumbase.io/examples/cdp_mode/ReadMe/
- SeleniumBase manual verification pattern (MasterQA):
  https://seleniumbase.io/seleniumbase/masterqa/ReadMe/
- Playwright `connect_over_cdp()` limitations:
  https://playwright.dev/python/docs/api/class-browsertype#browser-type-connect-over-cdp
