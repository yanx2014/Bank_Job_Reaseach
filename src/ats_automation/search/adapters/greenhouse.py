"""Greenhouse Job Board API, official GET-only public listing endpoints."""

from urllib.parse import quote, urlsplit

from .base import access_failure, AdapterBase, DiscoveryResult, listing_record, plain_text, snapshot, tenant_token
from ..health import SourceAccessError, https_host


class GreenhouseAdapter(AdapterBase):
    provider = "greenhouse"
    hosts = {"boards.greenhouse.io", "job-boards.greenhouse.io", "job-boards.eu.greenhouse.io"}

    def discover(self, target):
        listings = []
        try:
            tenant = tenant_token(target, self.hosts)
            api = "https://boards-api.greenhouse.io/v1/boards/" + quote(tenant)
            # List only summary identities; fetching full descriptions for a busy board
            # can exceed the transport size limit. Fetch individual details on demand.
            payload = self.json(api + "/jobs")
            jobs = payload["jobs"]
            if not isinstance(jobs, list):
                raise ValueError("invalid_jobs")
            for item in jobs:
                if "internal_job_id" in item and item["internal_job_id"] is None:
                    continue
                identifier = str(item["id"])
                if not identifier.isdecimal():
                    raise ValueError("invalid_post_id")
                url = item["absolute_url"]
                if https_host(url) not in self.hosts:
                    raise SourceAccessError("unverified_custom_job_url")
                if urlsplit(url).path.split("/")[1:2] != [tenant]:
                    raise SourceAccessError("job_tenant_mismatch")
                listings.append(listing_record(self.provider, target, source_id=identifier, url=url,
                    title=item["title"], tenant=tenant, requisition=item.get("requisition_id"),
                    updated=item.get("updated_at"), metadata={"location": item.get("location"),
                    "language": item.get("language"), "active": True},
                    detail_url=api + "/jobs/" + identifier + "?pay_transparency=true"))
            total = payload.get("meta", {}).get("total")
            complete = isinstance(total, int) and total == len(jobs)
            return DiscoveryResult(listings, complete, "" if complete else "unverified_total", 1)
        except (ValueError, KeyError, TypeError, OSError) as error:
            return DiscoveryResult(listings, False, access_failure(error, "greenhouse_transport_or_schema_failure"), 0)

    def detail(self, listing):
        try:
            tenant = listing["provider_tenant"]
            identifier = listing["source_job_id"]
            if not str(identifier).isdecimal():
                raise ValueError("invalid_post_id")
            url = listing["canonical_url"]
            if https_host(url) not in self.hosts or urlsplit(url).path.split("/")[1:2] != [tenant]:
                raise ValueError("tenant_mismatch")
            payload = self.json("https://boards-api.greenhouse.io/v1/boards/" + quote(tenant, safe="")
                                + "/jobs/" + identifier + "?pay_transparency=true")
            if str(payload["id"]) != identifier or payload.get("absolute_url") != url:
                raise ValueError("detail_identity_mismatch")
            metadata = dict(listing.get("metadata") or {})
            metadata.update({key: payload.get(key) for key in ("first_published", "updated_at",
                "application_deadline", "location", "language", "pay_input_ranges")})
            return snapshot(listing, plain_text(payload["content"]), complete=True, metadata=metadata)
        except (ValueError, KeyError, TypeError, OSError) as error:
            return snapshot(listing, "", complete=False, reason=access_failure(error, "greenhouse_detail_failure"))
