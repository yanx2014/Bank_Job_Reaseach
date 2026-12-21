"""Selector-configured, read-only browser discovery and full-offer extraction.

Only explicitly verified selectors and origins are used. A missing terminal
indicator, unknown layout, or unavailable authenticated session is incomplete.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Mapping
from urllib.parse import urljoin

from .base import DiscoveryResult, listing_record, snapshot
from ..health import blocked_page, https_host
from ..query_plan import verify_observed_scope


class ReadOnlyPlaywrightPort:
    """Open fresh pages, optionally in a caller-owned synchronous context.

    The caller must supply a context created in the calling worker thread and
    verified selector config. The port never signs in or submits an application.
    """

    def __init__(self, config_by_provider: Mapping[str, Mapping], *,
                 context_factory=None, fetcher=None, timeout_ms: int = 15000):
        self.config_by_provider = config_by_provider
        self.context_factory = context_factory
        self.fetcher = fetcher
        self.timeout_ms = timeout_ms

    def _config(self, provider: str, target: Mapping) -> dict:
        return dict(self.config_by_provider.get(provider, {}), **(target.get("browser_config") or {}))

    @contextmanager
    def _page(self, allowed: set[str]):
        if self.context_factory is not None:
            # Caller owns authentication, lifetime and thread affinity; close only
            # the page we create, not any user page or the existing context.
            context = self.context_factory()
            page = context.new_page()
            try:
                self._restrict(page, allowed)
                yield page
            finally:
                page.close()
            return
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(service_workers="block")
            page = context.new_page()
            try:
                self._restrict(page, allowed)
                yield page
            finally:
                context.close()
                browser.close()

    def _restrict(self, page, allowed: set[str]):
        def read_only(route):
            request = route.request
            try:
                valid = request.method in {"GET", "HEAD"} and https_host(request.url) in allowed
            except ValueError:
                valid = False
            if not valid:
                route.abort()
                return
            try:
                # Playwright's network routing may only see the first URL in a
                # redirect chain. Fetch just the initial response and refuse a
                # redirect; newly verified final origins enter a later run.
                if self.fetcher is not None:
                    self.fetcher(route)
                    return
                response = route.fetch(max_redirects=0, timeout=self.timeout_ms)
                if 300 <= response.status < 400:
                    route.abort()
                else:
                    route.fulfill(response=response)
            except Exception:
                route.abort()
        page.route("**/*", read_only)
        page.on("popup", lambda popup: popup.close())
        page.set_default_timeout(15000)

    def _navigate(self, page, url: str, allowed: set[str]):
        if https_host(url) not in allowed:
            raise ValueError("unapproved_browser_origin")
        response = page.goto(url, wait_until="domcontentloaded", timeout=self.timeout_ms)
        if response is None or response.status != 200 or https_host(page.url) not in allowed:
            raise ValueError("browser_page_unavailable")
        marker = blocked_page(page.content())
        if marker:
            raise ValueError(marker)

    @staticmethod
    def _visible(page, selector) -> bool:
        return bool(selector and page.locator(selector).first.is_visible())

    @staticmethod
    def _scope_observed(page, plan, config) -> bool:
        """Only a unique visible DOM control with the expected observed value proves a filter.

        Configured labels map UI values to normalized policy values; an invisible,
        ambiguous, or absent control leaves the tactic unverified.
        """
        if not plan:
            return True
        selectors = config.get("scope_observation_selectors") or {}
        fields = {"keywords": plan["keywords"], "location": plan["location"],
                  **plan["native_filters"]}
        observed = {}
        for field in fields:
            rule = selectors.get(field) or {}
            if not rule.get("selector"):
                return False
            locator = page.locator(rule["selector"])
            if locator.count() != 1 or not locator.is_visible():
                return False
            mode = rule.get("read", "text")
            if mode == "input_value":
                raw = locator.input_value()
            elif mode == "text":
                raw = locator.inner_text()
            elif mode in {"aria-checked", "aria-pressed", "aria-selected"}:
                raw = locator.get_attribute(mode)
            else:
                return False
            raw = str(raw or "").strip()
            observed[field] = (rule.get("values") or {}).get(raw, raw)
        return verify_observed_scope(plan, {"keywords": observed.pop("keywords"),
                   "location": observed.pop("location"), "native_filters": observed})

    def discover(self, provider: str, target: Mapping) -> DiscoveryResult:
        """Follow actual result links and stop naturally only on verified termination."""
        rows: list[dict] = []
        pages = 0
        config = self._config(provider, target)
        needed = ("approved_hosts", "result_selector", "title_selector", "link_selector")
        if not all(config.get(key) for key in needed):
            return DiscoveryResult(reason="missing_verified_browser_configuration")
        allowed = set(config["approved_hosts"])
        url = str(target.get("url") or target.get("career_url") or "")
        visited = set()
        observed_scope = True
        plan = target.get("query_plan")
        try:
            with self._page(allowed) as page:
                while url:
                    if url in visited:
                        return DiscoveryResult(rows, False, "repeated_browser_page", pages)
                    visited.add(url)
                    self._navigate(page, url, allowed)
                    pages += 1
                    selector = config["result_selector"]
                    # Empty results must be positively indicated by the verified
                    # selector; an unloaded or drifted page must remain incomplete.
                    markers = [selector] + [config[key] for key in (
                        "empty_selector", "boundary_selector", "end_selector") if config.get(key)]
                    page.locator(", ".join(markers)).first.wait_for(state="visible", timeout=self.timeout_ms)
                    observed_scope = observed_scope and self._scope_observed(page, plan, config)
                    items = page.locator(selector)
                    boundary = page.locator(config["boundary_selector"]).first if config.get("boundary_selector") else None
                    boundary_visible = boundary is not None and boundary.is_visible()
                    for index in range(items.count()):
                        item = items.nth(index)
                        if boundary_visible:
                            # Compare DOM positions; this avoids storing broadened suggestions.
                            after = item.evaluate("(item, selector) => {const node=document.querySelector(selector);return Boolean(node && node.compareDocumentPosition(item) & Node.DOCUMENT_POSITION_FOLLOWING)}", config["boundary_selector"])
                            if after:
                                return DiscoveryResult(rows, observed_scope, "exact_result_boundary" if observed_scope else "native_filter_scope_unverified", pages)
                        if config.get("broadened_selector") and item.locator(config["broadened_selector"]).count():
                            return DiscoveryResult(rows, observed_scope, "exact_result_boundary" if observed_scope else "native_filter_scope_unverified", pages)
                        title = item.locator(config["title_selector"]).first.inner_text()
                        link = item.locator(config["link_selector"]).first.get_attribute("href")
                        absolute = urljoin(page.url, link or "")
                        if not link or https_host(absolute) not in allowed:
                            return DiscoveryResult(rows, False, "unverified_result_origin", pages)
                        identifier = item.get_attribute(config["id_attribute"]) if config.get("id_attribute") else ""
                        metadata = {}
                        listing = listing_record(provider, target, source_id=identifier or "",
                            url=absolute, title=title, tenant=str(target.get("tenant") or ""), metadata=metadata)
                        listing["browser_config"] = config
                        if config.get("company_selector"):
                            listing["company"] = item.locator(config["company_selector"]).first.inner_text()
                        if config.get("linkedin_fit_selector"):
                            listing["linkedin_fit"] = item.locator(config["linkedin_fit_selector"]).first.inner_text()
                        rows.append(listing)
                    if boundary_visible:
                        return DiscoveryResult(rows, observed_scope, "exact_result_boundary" if observed_scope else "native_filter_scope_unverified", pages)
                    if self._visible(page, config.get("end_selector")) or self._visible(page, config.get("empty_selector")):
                        return DiscoveryResult(rows, observed_scope, "verified_terminal_indicator" if observed_scope else "native_filter_scope_unverified", pages)
                    if not self._visible(page, config.get("next_selector")):
                        return DiscoveryResult(rows, False, "browser_exhaustion_unverified", pages)
                    next_url = page.locator(config["next_selector"]).first.get_attribute("href")
                    if not next_url:
                        return DiscoveryResult(rows, False, "unsupported_pagination_control", pages)
                    url = urljoin(page.url, next_url)
        except Exception as exc:
            # A browser timeout or selector drift is an observable partial run.
            return DiscoveryResult(rows, False, f"browser_incomplete:{type(exc).__name__}", pages)
        return DiscoveryResult(rows, False, "browser_exhaustion_unverified", pages)

    def detail(self, provider: str, listing: Mapping) -> dict:
        """Require verified job identity and positive completeness before qualification."""
        config = self._config(provider, listing)
        if not all(config.get(key) for key in ("approved_hosts", "description_selector",
                                               "detail_complete_selector", "detail_title_selector")):
            return snapshot(listing, "", complete=False, reason="unverified_detail_configuration")
        allowed = set(config["approved_hosts"])
        url = str(listing.get("canonical_url") or "")
        try:
            with self._page(allowed) as page:
                self._navigate(page, url, allowed)
                title = page.locator(config["detail_title_selector"]).first.inner_text()
                if page.url != url or title.strip().casefold() != str(listing.get("title", "")).strip().casefold():
                    return snapshot(listing, "", complete=False, reason="browser_detail_identity_mismatch")
                if config.get("expand_selector") and self._visible(page, config["expand_selector"]):
                    # Only allow verified read-only disclosure controls.
                    control = page.locator(config["expand_selector"]).first
                    if control.get_attribute("aria-expanded") != "false":
                        return snapshot(listing, "", complete=False, reason="unverified_expand_control")
                    control.click()
                page.locator(config["detail_complete_selector"]).first.wait_for(state="visible",
                    timeout=self.timeout_ms)
                text = page.locator(config["description_selector"]).first.inner_text()
                metadata = dict(listing.get("metadata") or {})
                for key, selector in (config.get("detail_metadata_selectors") or {}).items():
                    locator = page.locator(selector).first
                    if locator.is_visible():
                        metadata[key] = locator.inner_text()
                return snapshot(listing, text, complete=bool(text.strip()), metadata=metadata)
        except Exception as exc:
            return snapshot(listing, "", complete=False,
                            reason=f"browser_detail_incomplete:{type(exc).__name__}")
