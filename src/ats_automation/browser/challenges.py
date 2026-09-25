from __future__ import annotations

import base64
import os
import subprocess
import time
from dataclasses import dataclass
from urllib.parse import urlparse


CAPTCHA_SELECTORS = (
    'iframe[src*="recaptcha" i]',
    'iframe[src*="hcaptcha" i]',
    'iframe[src*="challenges.cloudflare.com" i]',
    'iframe[src*="arkoselabs" i]',
    'iframe[src*="funcaptcha" i]',
    'iframe[src*="captcha-delivery.com" i]',
    '[id*="captcha" i]',
    '[class*="captcha" i]',
    '[data-sitekey]',
    '[aria-label*="captcha" i]',
    '[id*="px-captcha" i]',
)

CAPTCHA_TEXT_MARKERS = (
    "captcha",
    "verify you are human",
    "verification required",
    "i am not a robot",
    "je ne suis pas un robot",
    "confirmez que vous êtes humain",
    "confirmez que vous etes humain",
    "security check",
    "cloudflare ray id",
)

MFA_TEXT_MARKERS = (
    "verification code",
    "two-factor authentication",
    "multi-factor authentication",
    "code de vérification",
    "code de verification",
)


def classify_challenge_signals(
    *,
    captcha_visible: bool,
    password_visible: bool,
    one_time_code_visible: bool,
    page_text: str,
) -> str | None:
    """Classify a blocking page without attempting to solve any challenge."""
    normalized = page_text.casefold()
    if captcha_visible or any(marker in normalized for marker in CAPTCHA_TEXT_MARKERS):
        return "captcha"
    if password_visible:
        return "authentication_required"
    if one_time_code_visible or any(marker in normalized for marker in MFA_TEXT_MARKERS):
        return "mfa_or_verification_code"
    return None


def detect_playwright_challenge(page: object) -> str | None:
    """Inspect the main document and child frames for known blocking signals."""
    frames = tuple(getattr(page, "frames", ()) or ())
    scopes = frames or (page,)
    captcha_visible = _any_visible(scopes, ", ".join(CAPTCHA_SELECTORS))
    password_visible = _any_visible(scopes, 'input[type="password"]:visible')
    one_time_code_visible = _any_visible(
        scopes, '[autocomplete="one-time-code"]:visible'
    )
    text_parts: list[str] = []
    for scope in scopes:
        try:
            text_parts.append(scope.locator("body").inner_text(timeout=1500)[:50000])
        except Exception:
            continue
    return classify_challenge_signals(
        captcha_visible=captcha_visible,
        password_visible=password_visible,
        one_time_code_visible=one_time_code_visible,
        page_text="\n".join(text_parts),
    )


def _any_visible(scopes: tuple[object, ...], selector: str) -> bool:
    for scope in scopes:
        try:
            if scope.locator(selector).count() > 0:
                return True
        except Exception:
            continue
    return False


@dataclass(frozen=True, slots=True)
class CaptchaNotice:
    job_key: str
    ats_name: str
    origin: str

    @classmethod
    def from_page(cls, *, job_key: str, ats_name: str, page_url: str) -> CaptchaNotice:
        parsed = urlparse(page_url)
        origin = f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme and parsed.netloc else ""
        return cls(job_key=job_key, ats_name=ats_name, origin=origin)


def notify_manual_captcha(notice: CaptchaNotice, *, desktop: bool = True) -> None:
    """Emit a secret-free high-priority notice; never include page contents."""
    message = (
        f"CAPTCHA requires manual action | ATS: {notice.ats_name} | "
        f"application: {notice.job_key} | origin: {notice.origin}"
    )
    print("\a" + message, flush=True)
    if desktop and os.name == "nt":
        script = (
            "Add-Type -AssemblyName PresentationFramework; "
            "$null=[System.Windows.MessageBox]::Show("
            + repr(message)
            + ", 'ATS CAPTCHA - action required', 'OK', 'Warning')"
        )
        encoded_script = base64.b64encode(script.encode("utf-16le")).decode("ascii")
        try:
            subprocess.Popen(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-EncodedCommand",
                    encoded_script,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            pass


def wait_for_manual_captcha(
    page: object,
    *,
    timeout_seconds: int,
    poll_interval_seconds: float,
) -> bool:
    """Keep the headed browser alive until the user clears the CAPTCHA or timeout."""
    if timeout_seconds < 1:
        raise ValueError("manual CAPTCHA timeout must be positive")
    if poll_interval_seconds <= 0:
        raise ValueError("CAPTCHA poll interval must be positive")
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if detect_playwright_challenge(page) != "captcha":
            return True
        time.sleep(poll_interval_seconds)
    return False
