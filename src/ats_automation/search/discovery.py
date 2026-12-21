"""Provider routing and explicit coverage results for asynchronous callers."""

from urllib.parse import urlsplit

from .adapters.base import DiscoveryResult, SearchAdapter
from .adapters.ashby import AshbyAdapter
from .adapters.company_site import CompanySiteAdapter
from .adapters.gmail_alerts import GmailAlertsAdapter
from .adapters.greenhouse import GreenhouseAdapter
from .adapters.indeed import IndeedAdapter
from .adapters.lever import LeverAdapter
from .adapters.linkedin import LinkedInAdapter
from .adapters.workday import WorkdayAdapter


ADAPTERS = {"ashby": AshbyAdapter, "company_site": CompanySiteAdapter,
            "gmail_alerts": GmailAlertsAdapter, "greenhouse": GreenhouseAdapter,
            "indeed": IndeedAdapter, "lever": LeverAdapter, "linkedin": LinkedInAdapter,
            "workday": WorkdayAdapter, "successfactors": CompanySiteAdapter,
            "smartrecruiters": CompanySiteAdapter}


def provider_for_url(url: str) -> str:
    """Match only known exact provider domains; do not guess tenant identifiers."""
    host = urlsplit(url).hostname or ""
    if host in GreenhouseAdapter.hosts:
        return "greenhouse"
    if host in LeverAdapter.hosts:
        return "lever"
    if host in AshbyAdapter.hosts:
        return "ashby"
    if host.endswith(".myworkdayjobs.com"):
        return "workday"
    if host == "linkedin.com" or host.endswith(".linkedin.com"):
        return "linkedin"
    if any(host == suffix or host.endswith("." + suffix)
           for suffix in ("indeed.com", "indeed.co.uk", "indeed.fr")):
        return "indeed"
    return "company_site"


def adapter_for(provider: str, *, transport=None, browser=None, connector=None) -> SearchAdapter:
    """Select the named read-only adapter or fail clearly for unsupported sources."""
    cls = ADAPTERS.get(provider.strip().lower())
    if cls is None:
        raise ValueError("unsupported_search_provider")
    return cls(transport=transport, browser=browser, connector=connector)


def discover_target(target: dict, *, transport=None, browser=None, connector=None) -> DiscoveryResult:
    """Run one synchronous discovery call with explicit incomplete coverage."""
    url = str(target.get("url") or target.get("career_url") or "")
    provider = str(target.get("provider") or target.get("source") or provider_for_url(url))
    try:
        return adapter_for(provider, transport=transport, browser=browser,
                           connector=connector).discover(target)
    except ValueError:
        return DiscoveryResult(reason="unsupported_search_provider")
