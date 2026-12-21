"""Public official-site JSON-LD extraction, conservative coverage."""

from html.parser import HTMLParser
import json
from urllib.parse import urljoin

from .base import access_failure, AdapterBase, DiscoveryResult, listing_record, plain_text, snapshot
from ..health import SourceAccessError, blocked_page, get_response, https_host


class _StructuredMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.documents = []
        self.current = None
        self.links = []
        self.next_links = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "script" and values.get("type") == "application/ld+json":
            self.current = []
        if tag == "a" and values.get("href"):
            self.links.append(values["href"])
        if tag in {"a", "link"} and values.get("href") and "next" in values.get("rel", "").split():
            self.next_links.append(values["href"])

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.current is not None:
            try:
                self.documents.append(json.loads("".join(self.current)))
            except ValueError:
                pass
            self.current = None


def _postings(value):
    if isinstance(value, list):
        for part in value:
            yield from _postings(part)
    if isinstance(value, dict):
        kind = value.get("@type", [])
        if kind == "JobPosting" or isinstance(kind, list) and "JobPosting" in kind:
            yield value
        for item in value.get("@graph", []):
            yield from _postings(item)


class CompanySiteAdapter(AdapterBase):
    provider = "company_site"

    def _page(self, url):
        response = get_response(self.transport, url)
        if response.status != 200 or blocked_page(response.body):
            raise SourceAccessError(f"http_{response.status}" if response.status != 200 else "inaccessible_page")
        parser = _StructuredMarkup()
        parser.feed(response.body)
        return parser, response

    def discover(self, target):
        if self.browser is not None:
            return super().discover(target)
        listings = []
        try:
            url = str(target.get("url") or target.get("career_url"))
            origin = https_host(url)
            visited: set[str] = set()
            pending = [url]
            found: set[str] = set()
            # Unknown sites are not crawled without limits. Reaching this protective
            # bound is partial coverage, never proof of exhausted results.
            while pending and len(visited) < 100:
                current = pending.pop(0)
                if current in visited:
                    continue
                visited.add(current)
                parser, response = self._page(current)
                for item in _postings(parser.documents):
                    link = urljoin(response.url, item.get("url") or response.url)
                    if https_host(link) != origin or link in found:
                        continue
                    organization = item.get("hiringOrganization") or {}
                    identity = item.get("identifier") or {}
                    if isinstance(identity, dict):
                        identity = identity.get("value", "")
                    record = listing_record(self.provider, target, source_id=identity, url=link,
                        title=item["title"], text=plain_text(item.get("description") or ""),
                        metadata={"datePosted": item.get("datePosted"), "validThrough": item.get("validThrough"),
                            "jobLocation": item.get("jobLocation"), "employmentType": item.get("employmentType"),
                            "hiringOrganization": organization, "baseSalary": item.get("baseSalary")})
                    listings.append(record)
                    found.add(link)
                for href in parser.next_links + parser.links:
                    candidate = urljoin(response.url, href).split("#", 1)[0]
                    # Restrict heuristic exploration to same-company career/job
                    # links. Do not fetch an arbitrary external ATS from markup.
                    if candidate in visited or candidate in pending:
                        continue
                    try:
                        same_origin = https_host(candidate) == origin
                    except ValueError:
                        continue
                    if same_origin and (href in parser.next_links or any(
                            segment in candidate.lower() for segment in ("/career", "/job", "/vacanc", "/position", "/emploi"))):
                        pending.append(candidate)
            reason = "generic_site_page_budget" if pending else "generic_site_exhaustion_unverified"
            return DiscoveryResult(listings, False, reason, len(visited))
        except (ValueError, TypeError, KeyError, OSError) as error:
            return DiscoveryResult(listings, False, access_failure(error, "company_access_or_schema_failure"), 0)

    def detail(self, listing):
        if self.browser is not None:
            return super().detail(listing)
        try:
            url = listing["canonical_url"]
            parser, response = self._page(url)
            matching = [item for item in _postings(parser.documents)
                        if urljoin(response.url, item.get("url") or response.url) == url]
            if len(matching) == 1:
                item = matching[0]
                text = plain_text(item.get("description") or "")
                return snapshot(listing, text, complete=False, metadata=item,
                                reason="full_expanded_description_unverified")
        except (ValueError, TypeError, KeyError, OSError) as error:
            return snapshot(listing, "", complete=False, reason=access_failure(error, "company_detail_unverified"))
        return snapshot(listing, "", complete=False, reason="company_detail_unverified")
