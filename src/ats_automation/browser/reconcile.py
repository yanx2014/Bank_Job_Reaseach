from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

from .contracts import BrowserPagePort


class BrowserPageState(StrEnum):
    FORM = "form"
    AUTHENTICATION = "authentication"
    CHALLENGE = "challenge"
    CONFIRMATION = "confirmation"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    state: BrowserPageState
    reason: str
    page_url: str


_CONFIRMATION_PATTERNS = (
    re.compile(r"thank you for applying", re.IGNORECASE),
    re.compile(r"application (?:has been )?received", re.IGNORECASE),
    re.compile(r"candidature (?:a bien été|envoyée|reçue)", re.IGNORECASE),
)

_FORM_PATTERNS = (
    re.compile(r"submit application", re.IGNORECASE),
    re.compile(r"send application", re.IGNORECASE),
    re.compile(r"envoyer (?:la|ma) candidature", re.IGNORECASE),
)


def reconcile_page(page: BrowserPagePort) -> ReconciliationResult:
    challenge = page.challenge_category()
    if challenge == "authentication_required":
        return ReconciliationResult(
            BrowserPageState.AUTHENTICATION,
            "authentication controls are present",
            page.url,
        )
    if challenge:
        return ReconciliationResult(
            BrowserPageState.CHALLENGE,
            challenge,
            page.url,
        )
    text = page.page_text()
    if any(pattern.search(text) for pattern in _CONFIRMATION_PATTERNS):
        return ReconciliationResult(
            BrowserPageState.CONFIRMATION,
            "an application receipt marker is present",
            page.url,
        )
    if any(pattern.search(text) for pattern in _FORM_PATTERNS):
        return ReconciliationResult(
            BrowserPageState.FORM,
            "an application form marker is present",
            page.url,
        )
    return ReconciliationResult(
        BrowserPageState.UNKNOWN,
        "no reliable form or confirmation marker was found",
        page.url,
    )

