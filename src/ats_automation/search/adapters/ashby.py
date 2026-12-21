"""Public employer-specific Ashby job board feed."""

from urllib.parse import quote, urlsplit

from .base import access_failure, AdapterBase, DiscoveryResult, listing_record, plain_text, snapshot, tenant_token
from ..health import https_host


class AshbyAdapter(AdapterBase):
    provider = "ashby"
    hosts = {"jobs.ashbyhq.com"}

    def discover(self, target):
        listings = []
        try:
            tenant = tenant_token(target, self.hosts)
            data = self.json("https://api.ashbyhq.com/posting-api/job-board/" +
                             quote(tenant) + "?includeCompensation=true")
            jobs = data["jobs"]
            if not isinstance(jobs, list):
                raise ValueError("invalid_jobs")
            for item in jobs:
                if item.get("isListed") is False:
                    continue
                url = item["jobUrl"]
                path = urlsplit(url).path.strip("/").split("/")
                if https_host(url) not in self.hosts or len(path) != 2 or path[0] != tenant:
                    raise ValueError("job_tenant_mismatch")
                metadata = {key: item.get(key) for key in ("location", "secondaryLocations",
                    "workplaceType", "isRemote", "employmentType", "publishedAt",
                    "compensation", "address")}
                metadata["active"] = True
                text = item.get("descriptionPlain") or plain_text(item.get("descriptionHtml") or "")
                listings.append(listing_record(self.provider, target, source_id=path[1], url=url,
                    title=item["title"], tenant=tenant, updated="", metadata=metadata, text=text))
            return DiscoveryResult(listings, True, "", 1)
        except (ValueError, KeyError, TypeError, OSError) as error:
            return DiscoveryResult(listings, False, access_failure(error, "ashby_transport_or_schema_failure"), 0)

    def detail(self, listing):
        text = listing.get("text")
        if isinstance(text, str) and text.strip() and listing.get("source") == self.provider:
            return snapshot(listing, text, complete=True)
        return super().detail(listing)
