"""Public Lever postings API with exhaustion through skip/limit pagination."""

from urllib.parse import quote, urlsplit

from .base import access_failure, AdapterBase, DiscoveryResult, listing_record, plain_text, snapshot, tenant_token
from ..health import https_host


class LeverAdapter(AdapterBase):
    provider = "lever"
    hosts = {"jobs.lever.co", "jobs.eu.lever.co"}
    page_size = 100

    def discover(self, target):
        listings = []
        pages = 0
        seen = set()
        try:
            tenant = tenant_token(target, self.hosts)
            host = https_host(str(target.get("url") or target.get("career_url")))
            api = ("https://api.eu.lever.co" if host == "jobs.eu.lever.co" else "https://api.lever.co")
            api += "/v0/postings/" + quote(tenant)
            while True:
                data = self.json(f"{api}?mode=json&skip={pages * self.page_size}&limit={self.page_size}")
                pages += 1
                if not isinstance(data, list):
                    raise ValueError("invalid_jobs")
                for item in data:
                    identifier = str(item["id"])
                    if identifier in seen:
                        return DiscoveryResult(listings, False, "repeated_page_or_listing", pages)
                    seen.add(identifier)
                    url = item["hostedUrl"]
                    if https_host(url) != host or urlsplit(url).path.strip("/").split("/") != [tenant, identifier]:
                        raise ValueError("job_tenant_mismatch")
                    listings.append(self._listing(target, item, tenant, url, identifier))
                if len(data) < self.page_size:
                    return DiscoveryResult(listings, True, "", pages)
        except (ValueError, TypeError, KeyError, OSError) as error:
            return DiscoveryResult(listings, False, access_failure(error, "lever_transport_or_schema_failure"), pages)

    def _listing(self, target, item, tenant, url, identifier):
        sections = [item.get("descriptionPlain") or plain_text(item.get("description", ""))]
        for section in item.get("lists") or []:
            sections.append(str(section.get("text") or "") + "\n" + plain_text(section.get("content") or ""))
        sections.append(item.get("additionalPlain") or plain_text(item.get("additional", "")))
        metadata = {key: item.get(key) for key in ("categories", "workplaceType", "createdAt",
                                                    "salaryRange", "salaryDescription")}
        metadata["active"] = True
        return listing_record(self.provider, target, source_id=identifier, url=url, title=item["text"],
            tenant=tenant, metadata=metadata, text="\n".join(s for s in sections if s))

    def detail(self, listing):
        # The public list API includes the posting description and requirement sections.
        text = listing.get("text")
        if isinstance(text, str) and text.strip() and listing.get("source") == self.provider:
            return snapshot(listing, text, complete=True)
        return super().detail(listing)
