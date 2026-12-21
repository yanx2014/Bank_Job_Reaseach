"""Read-only Workday sitemap fallback fixtures and fail-closed boundaries."""

import unittest

from ats_automation.search.discovery import adapter_for
from ats_automation.search.health import Response
from ats_automation.search.adapters.base import DiscoveryResult


HOST = "https://example.wd5.myworkdayjobs.com"
TARGET = {"url": HOST + "/en-US/External", "company": "Example", "market": "US"}
ROBOTS = HOST + "/robots.txt"
MAP = HOST + "/External/siteMap.xml"
CHILD = HOST + "/External/submap.xml"
JOB = HOST + "/External/job/US/Engineer_100"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"


def robots(*maps, directives="User-agent: *\nAllow: /\n"):
    return directives + "\n" + "\n".join("Sitemap: " + item for item in maps)


def xml(tag, child, *urls):
    return f'<{tag} xmlns="{NS}">' + "".join(
        f"<{child}><loc>{url}</loc></{child}>" for url in urls) + f"</{tag}>"


class Transport:
    def __init__(self, fixtures):
        self.fixtures = fixtures
        self.requests = []

    def get(self, url, *, allowed_hosts):
        self.requests.append(url)
        body = self.fixtures[url]
        if isinstance(body, Response):
            return body
        return Response(200, url, body,
                        {"content-type": "text/plain" if url == ROBOTS else "application/xml"}, (url,))


class WorkdaySitemapTests(unittest.TestCase):
    def test_exact_site_robots_and_candidate_url_remain_partial(self):
        transport = Transport({ROBOTS: robots(MAP, HOST + "/Other/siteMap.xml"),
                               MAP: xml("urlset", "url", JOB, JOB,
                                        HOST + "/Other/job/US/Other", "https://outside.example.com/External/job/1")})
        adapter = adapter_for("workday", transport=transport)
        result = adapter.discover(TARGET)
        self.assertEqual(transport.requests, [ROBOTS, MAP])
        self.assertFalse(result.complete)
        self.assertEqual(result.reason, "workday_sitemap_native_coverage_unverified")
        self.assertEqual(result.pages, 1)
        self.assertEqual(len(result.listings), 1)
        self.assertEqual(result.listings[0]["canonical_url"], JOB)
        self.assertTrue(result.listings[0]["metadata"]["title_unverified"])
        self.assertFalse(adapter.detail(result.listings[0])["complete"])

    def test_same_site_sitemap_index_is_bounded_and_deduplicated(self):
        transport = Transport({ROBOTS: robots(MAP), MAP: xml("sitemapindex", "sitemap", CHILD, MAP,
                               "https://outside.example.com/External/leak.xml", HOST + "/Other/submap.xml"),
                               CHILD: xml("urlset", "url", JOB)})
        adapter = adapter_for("workday", transport=transport)
        adapter.max_sitemaps = 1
        result = adapter.discover(TARGET)
        self.assertFalse(result.complete)
        self.assertEqual(transport.requests, [ROBOTS, MAP])
        adapter.max_sitemaps = 3
        result = adapter.discover(TARGET)
        self.assertEqual(result.pages, 2)
        self.assertEqual(len(result.listings), 1)
        self.assertEqual(transport.requests[-3:], [ROBOTS, MAP, CHILD])

    def test_robots_disallows_sitemap_or_job(self):
        for directive, count in (("Disallow: /External/siteMap.xml", 0), ("Disallow: /External/job/", 0)):
            transport = Transport({ROBOTS: robots(MAP, directives="User-agent: *\n" + directive),
                                   MAP: xml("urlset", "url", JOB)})
            result = adapter_for("workday", transport=transport).discover(TARGET)
            self.assertFalse(result.complete)
            self.assertEqual(len(result.listings), count)
            self.assertNotIn(JOB, transport.requests)

    def test_no_unadvertised_map_or_unverified_robots(self):
        for payload in (robots(HOST + "/Other/siteMap.xml"),
                        Response(200, ROBOTS, "<html>Access denied</html>", {"content-type": "text/html"})):
            transport = Transport({ROBOTS: payload})
            result = adapter_for("workday", transport=transport).discover(TARGET)
            self.assertFalse(result.complete)
            self.assertEqual(transport.requests, [ROBOTS])

    def test_reject_ambiguous_decoded_paths_before_fetch_or_listing(self):
        unsafe = ("/External/%2f..%2fOther", "/External/%5c..%5cOther",
                  "/External/%252e%252e/Other", "/External/%2e%2e/Other",
                  "/External/./Other", "/External/job/../Other", "/External/job/%00")
        maps = [HOST + path + "/siteMap.xml" for path in unsafe]
        jobs = [HOST + "/External/job/" + path.removeprefix("/External/") + "/Engineer_100"
                for path in unsafe]
        good = HOST + "/External/job/US/Engineer%20II_101"
        transport = Transport({ROBOTS: robots(MAP, *maps),
                               MAP: xml("urlset", "url", good, *jobs)})
        result = adapter_for("workday", transport=transport).discover(TARGET)
        self.assertEqual(transport.requests, [ROBOTS, MAP])
        self.assertFalse(result.complete)
        self.assertEqual([row["canonical_url"] for row in result.listings], [good])

    def test_robots_throttling_preserves_retry_classification(self):
        transport = Transport({ROBOTS: Response(429, ROBOTS, "", {})})
        result = adapter_for("workday", transport=transport).discover(TARGET)
        self.assertFalse(result.complete)
        self.assertEqual(result.reason, "http_429")
        self.assertEqual(transport.requests, [ROBOTS])

    def test_reject_xml_entities_redirect_and_wrong_host(self):
        for payload in ('<!DOCTYPE urlset [<!ENTITY x "test">]><urlset/>',
                        Response(200, HOST + "/Other/siteMap.xml", xml("urlset", "url", JOB), {}, (MAP,))):
            transport = Transport({ROBOTS: robots(MAP), MAP: payload})
            result = adapter_for("workday", transport=transport).discover(TARGET)
            self.assertFalse(result.complete)
            self.assertEqual(result.listings, [])
        transport = Transport({})
        result = adapter_for("workday", transport=transport).discover({"url": "https://outside.example.com/External"})
        self.assertFalse(result.complete)
        self.assertEqual(transport.requests, [])

    def test_approved_browser_remains_preferred(self):
        class Browser:
            def discover(self, provider, target):
                return DiscoveryResult([], True, "verified_terminal", 1)
        transport = Transport({})
        result = adapter_for("workday", transport=transport, browser=Browser()).discover(TARGET)
        self.assertTrue(result.complete)
        self.assertEqual(transport.requests, [])


if __name__ == "__main__":
    unittest.main()
