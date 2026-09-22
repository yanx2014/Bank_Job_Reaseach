from __future__ import annotations

from collections.abc import Iterable

from .contracts import BrowserTabPort


def close_completed_tabs(
    tabs: Iterable[BrowserTabPort],
    *,
    completed_url_prefixes: tuple[str, ...],
    keep_urls: tuple[str, ...] = (),
) -> tuple[str, ...]:
    """Close completed job/application tabs while preserving explicitly active URLs."""
    closed: list[str] = []
    for tab in tabs:
        if tab.closed or tab.url in keep_urls:
            continue
        if any(tab.url.startswith(prefix) for prefix in completed_url_prefixes):
            url = tab.url
            tab.close()
            closed.append(url)
    return tuple(closed)

