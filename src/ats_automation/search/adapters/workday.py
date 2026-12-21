"""Discover Workday candidate URLs through an approved browser or advertised sitemap."""

import re
from urllib.parse import unquote, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

from .base import AdapterBase, DiscoveryResult, access_failure, listing_record
from ..health import SafeHTTPS, SourceAccessError, blocked_page, get_response, https_host


SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
USER_AGENT = "AIApplicationReadOnly"


def _site_url(url, host, path_prefix):
    try:
        parts = urlsplit(url)
        decoded_path = unquote(parts.path)
        # Reject encoded separators, nested escapes and ambiguous dot segments
        # before the server can normalize the advertised path to a different site.
        return (https_host(url) == host and not parts.query and not parts.fragment
                and parts.path.startswith(path_prefix)
                and not re.search(r"%2f|%5c|%25", parts.path, re.I)
                and "\\" not in decoded_path
                and not any(segment in {".", ".."} for segment in decoded_path.split("/"))
                and not any(ord(char) < 32 or ord(char) == 127 for char in decoded_path))
    except ValueError:
        return False


class WorkdayAdapter(AdapterBase):
    provider = "workday"
    max_sitemaps = 20
    max_urls = 1000

    def discover(self, target):
        if self.browser is not None:
            return super().discover(target)

        # URL discovery alone cannot verify the native search filters, result count,
        # current posting activity, or full descriptions.
        listings = []
        pages = 0
        try:
            url = str(target.get("url") or target.get("career_url") or "")
            host = https_host(url)
            parts = [part for part in urlsplit(url).path.split("/") if part]
            if not host.endswith(".myworkdayjobs.com") or not parts:
                raise SourceAccessError("unverified_workday_board")
            if re.fullmatch(r"[a-z]{2}-[A-Z]{2}", parts[0]):
                parts = parts[1:]
            if len(parts) != 1 or not re.fullmatch(r"[A-Za-z0-9_-]+", parts[0]):
                raise SourceAccessError("unverified_workday_board")
            site = parts[0]
            transport = self.transport or SafeHTTPS(max_redirects=0)
            robots_url = f"https://{host}/robots.txt"
            robots = get_response(transport, robots_url)
            if robots.status != 200:
                raise SourceAccessError(f"http_{robots.status}")
            if (robots.url != robots_url or blocked_page(robots.body)
                    or not robots.headers.get("content-type", "").lower().startswith("text/plain")):
                raise SourceAccessError("workday_robots_unverified")
            rules = RobotFileParser()
            rules.parse(robots.body.splitlines())
            # Only maps advertised by this precise host's robots document may seed
            # discovery. Any indexed child map must stay within the same site path.
            def site_map(candidate):
                return (_site_url(candidate, host, f"/{site}/")
                        and urlsplit(candidate).path.lower().endswith(".xml"))

            pending = list(dict.fromkeys(candidate for candidate in (rules.site_maps() or [])
                                        if site_map(candidate)))
            if not pending:
                raise SourceAccessError("workday_sitemap_not_advertised")
            visited = set()
            seen = set()
            while pending and pages < self.max_sitemaps and len(listings) < self.max_urls:
                candidate = pending.pop(0)
                if candidate in visited:
                    continue
                visited.add(candidate)
                if not rules.can_fetch(USER_AGENT, candidate):
                    raise SourceAccessError("workday_sitemap_disallowed")
                response = get_response(transport, candidate)
                if response.status != 200:
                    raise SourceAccessError(f"http_{response.status}")
                if (response.url != candidate or re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", response.body, re.I)):
                    raise SourceAccessError("workday_sitemap_unverified")
                xml = ElementTree.fromstring(response.body)
                pages += 1
                if xml.tag == SITEMAP_NS + "sitemapindex":
                    for entry in xml.findall(SITEMAP_NS + "sitemap"):
                        location = entry.findtext(SITEMAP_NS + "loc", "").strip()
                        if site_map(location) and location not in visited and location not in pending:
                            pending.append(location)
                    continue
                if xml.tag != SITEMAP_NS + "urlset":
                    raise SourceAccessError("workday_sitemap_unverified")
                for entry in xml.findall(SITEMAP_NS + "url"):
                    job_url = entry.findtext(SITEMAP_NS + "loc", "").strip()
                    if (not _site_url(job_url, host, f"/{site}/job/") or job_url in seen
                            or not rules.can_fetch(USER_AGENT, job_url)):
                        continue
                    slug = unquote(urlsplit(job_url).path.rsplit("/", 1)[-1])
                    if not slug:
                        continue
                    # Preserve the URL identity and raw slug, without claiming verified
                    # posting metadata or a requisition parsed from an ambiguous slug.
                    listings.append(listing_record(self.provider, target, source_id="", url=job_url,
                        title=slug, tenant=f"{host}/{site}",
                        metadata={"discovery": "advertised_sitemap", "title_unverified": True}))
                    seen.add(job_url)
                    if len(listings) >= self.max_urls:
                        break
            return DiscoveryResult(listings, False, "workday_sitemap_native_coverage_unverified", pages)
        except (ValueError, KeyError, TypeError, OSError, ElementTree.ParseError) as error:
            return DiscoveryResult(listings, False,
                                   access_failure(error, "workday_sitemap_unavailable"), pages)
