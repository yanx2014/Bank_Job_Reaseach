"""Offline provider payload and authorized browser/connector contract fixtures."""

import json
import unittest

from ats_automation.search.adapters.base import DiscoveryResult
from ats_automation.search.discovery import adapter_for, discover_target, provider_for_url
from ats_automation.search.health import Response


class FixtureTransport:
    def __init__(self, payloads):
        self.payloads = payloads
        self.requests = []

    def get(self, url, *, allowed_hosts):
        self.requests.append(url)
        payload = self.payloads[url]
        body = payload if isinstance(payload, str) else json.dumps(payload)
        return Response(200, url, body, {}, (url,))


class ProviderTests(unittest.TestCase):
    def test_transient_provider_failures_are_reported_without_private_details(self):
        class Throttled:
            def get(self, url, *, allowed_hosts):
                return Response(429, url, "", {}, (url,))
        for provider, url in (
                ("greenhouse", "https://boards.greenhouse.io/example"),
                ("lever", "https://jobs.lever.co/example"),
                ("ashby", "https://jobs.ashbyhq.com/example"),
                ("company_site", "https://example.com/careers")):
            with self.subTest(provider=provider):
                result = adapter_for(provider, transport=Throttled()).discover({"url": url})
                self.assertFalse(result.complete)
                self.assertEqual(result.reason, "http_429")
        class TimeoutBrowser:
            def detail(self, provider, listing):
                return {"url": listing["canonical_url"], "text": "", "complete": False,
                        "reason": "browser_detail_incomplete:TimeoutError"}
        item = {"canonical_url": "https://www.linkedin.com/jobs/view/42"}
        detail = adapter_for("linkedin", browser=TimeoutBrowser()).detail(item)
        self.assertEqual(detail["reason"], "browser_detail_incomplete:TimeoutError")

    def test_greenhouse_list_and_detail(self):
        api = "https://boards-api.greenhouse.io/v1/boards/example/jobs"
        canonical = "https://boards.greenhouse.io/example/jobs/42"
        listing = {"id": 42, "title": "Engineer", "absolute_url": canonical,
                   "internal_job_id": 12, "updated_at": "2026-12-20"}
        provider = adapter_for("greenhouse", transport=FixtureTransport({
            api: {"jobs": [listing], "meta": {"total": 1}},
            api + "/42?pay_transparency=true": dict(listing, content="&lt;p&gt;Python and SQL&lt;/p&gt;",
                                                    first_published="2026-12-01",
                                                    pay_input_ranges=[{"min_cents": 12000000,
                                                    "max_cents": 14000000, "currency_type": "USD"}]),
        }))
        result = provider.discover({"url": "https://boards.greenhouse.io/example", "company": "Example"})
        self.assertTrue(result.complete)
        self.assertEqual(result.listings[0]["source_job_id"], "42")
        detail = provider.detail(result.listings[0])
        self.assertTrue(detail["complete"])
        self.assertEqual(detail["text"], "Python and SQL")
        self.assertEqual(detail["metadata"]["first_published"], "2026-12-01")

    def test_malformed_greenhouse_board_total_and_wrong_tenant(self):
        api = "https://boards-api.greenhouse.io/v1/boards/example/jobs"
        provider = adapter_for("greenhouse", transport=FixtureTransport(
            {api: {"jobs": [], "meta": {"total": 4}}}))
        self.assertFalse(provider.discover({"url": "https://boards.greenhouse.io/example"}).complete)
        self.assertFalse(provider.discover({"url": "https://boards.greenhouse.io/example",
                                            "tenant": "wrong"}).complete)

    def test_lever_pagination_and_description_sections(self):
        api = "https://api.lever.co/v0/postings/example?mode=json"
        a = {"id": "a", "text": "Engineer", "hostedUrl": "https://jobs.lever.co/example/a",
             "descriptionPlain": "Build software", "lists": [{"text": "Requirements", "content": "<li>Python</li>"}]}
        b = dict(a, id="b", hostedUrl="https://jobs.lever.co/example/b")
        transport = FixtureTransport({api + "&skip=0&limit=1": [a], api + "&skip=1&limit=1": [b],
                                      api + "&skip=2&limit=1": []})
        provider = adapter_for("lever", transport=transport)
        provider.page_size = 1
        result = provider.discover({"url": "https://jobs.lever.co/example", "company": "Example"})
        self.assertTrue(result.complete)
        self.assertEqual(result.pages, 3)
        self.assertEqual(len(result.listings), 2)
        self.assertIn("Python", provider.detail(result.listings[0])["text"])

    def test_lever_repeated_page_reports_incomplete(self):
        api = "https://api.lever.co/v0/postings/example?mode=json"
        a = {"id": "a", "text": "Engineer", "hostedUrl": "https://jobs.lever.co/example/a"}
        provider = adapter_for("lever", transport=FixtureTransport(
            {api + "&skip=0&limit=1": [a], api + "&skip=1&limit=1": [a]}))
        provider.page_size = 1
        self.assertFalse(provider.discover({"url": "https://jobs.lever.co/example"}).complete)

    def test_ashby_excludes_unlisted_and_preserves_compensation(self):
        api = "https://api.ashbyhq.com/posting-api/job-board/example?includeCompensation=true"
        a = {"jobUrl": "https://jobs.ashbyhq.com/example/123", "title": "Engineer",
             "descriptionPlain": "Python", "compensation": {"summary": "$130k"},
             "secondaryLocations": [{"location": "Paris"}], "isListed": True}
        result = discover_target({"url": "https://jobs.ashbyhq.com/example"},
                                 transport=FixtureTransport({api: {"jobs": [a, dict(a, isListed=False)]}}))
        self.assertTrue(result.complete)
        self.assertEqual(len(result.listings), 1)
        self.assertEqual(result.listings[0]["metadata"]["secondaryLocations"][0]["location"], "Paris")

    def test_company_json_ld_requires_full_expanded_verification(self):
        url = "https://careers.example.com/jobs/42"
        job = {"@type": "JobPosting", "title": "Engineer", "description": "<p>Python</p>",
               "url": url, "identifier": {"value": "42"}}
        html = '<script type="application/ld+json">' + json.dumps(job) + '</script>'
        adapter = adapter_for("company_site", transport=FixtureTransport({url: html}))
        result = adapter.discover({"url": url, "name": "Example"})
        self.assertFalse(result.complete)
        self.assertEqual(len(result.listings), 1)
        self.assertFalse(adapter.detail(result.listings[0])["complete"])

    def test_platform_without_authorized_session_is_incomplete(self):
        for provider in ("linkedin", "indeed", "workday", "gmail_alerts"):
            with self.subTest(provider=provider):
                self.assertFalse(adapter_for(provider).discover({}).complete)

    def test_linkedin_exact_boundary_discards_later_results(self):
        exact = {"canonical_url": "https://www.linkedin.com/jobs/view/42",
                 "title": "Engineer", "company": "Example", "source_job_id": "42",
                 "market": "US"}
        class Browser:
            def discover(self, provider, target):
                return DiscoveryResult([exact, {"broadened": True}, dict(exact, source_job_id="43")],
                                       False, "", 3)
            def detail(self, provider, listing):
                return {"url": listing["canonical_url"], "text": "Python required", "complete": True}
        adapter = adapter_for("linkedin", browser=Browser())
        result = adapter.discover({})
        self.assertTrue(result.complete)
        self.assertEqual(result.reason, "exact_result_boundary")
        self.assertEqual(len(result.listings), 1)
        self.assertTrue(adapter.detail(result.listings[0])["complete"])

    def test_gmail_contract_excludes_mail_body(self):
        class Connector:
            def discover_alerts(self, target):
                return DiscoveryResult([{"canonical_url": "https://careers.example.com/42",
                    "source_job_id": "42", "title": "Engineer", "company": "Example",
                    "alert_reference": "opaque-id", "mail_body": "private text"}], True, "", 1)
        result = adapter_for("gmail_alerts", connector=Connector()).discover({})
        self.assertTrue(result.complete)
        self.assertNotIn("mail_body", result.listings[0])

    def test_provider_host_matching(self):
        self.assertEqual(provider_for_url("https://jobs.lever.co/example"), "lever")
        self.assertEqual(provider_for_url("https://jobs.lever.co.example.org/example"), "company_site")

    def test_company_follows_same_origin_job_links(self):
        index = "https://careers.example.com/jobs"
        detail = index + "/42"
        job = {"@type": "JobPosting", "title": "Engineer", "description": "Python",
               "url": detail, "identifier": {"value": "42"}}
        transport = FixtureTransport({index: '<a href="/jobs/42">Engineer</a>',
            detail: '<script type="application/ld+json">' + json.dumps(job) + '</script>'})
        result = discover_target({"url": index}, transport=transport)
        self.assertEqual(len(result.listings), 1)
        self.assertFalse(result.complete)
        self.assertEqual(result.pages, 2)

    def test_real_playwright_port_fixture(self):
        """Use genuine Chromium with intercepted synthetic HTTPS responses."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright optional browser runtime unavailable")
        from ats_automation.search.adapters.playwright_port import ReadOnlyPlaywrightPort
        index = "https://careers.example.com/jobs"
        page2 = index + "?page=2"
        first = index + "/42"
        second = index + "/43"
        pages = {
            index: '<article class="card" data-id="42"><a href="/jobs/42">Engineer</a></article><a class="next" href="?page=2">Next</a>',
            page2: '<article class="card" data-id="43"><a href="/jobs/43">Developer</a></article><div class="end">End</div>',
            first: '<h1>Engineer</h1><div id="description">Python and SQL</div><div class="complete">Complete description</div>',
            second: '<h1>Developer</h1><div id="description">Python</div><div class="complete">Complete description</div>',
        }
        config = {"approved_hosts": ["careers.example.com"], "result_selector": ".card",
                  "title_selector": "a", "link_selector": "a", "id_attribute": "data-id",
                  "next_selector": ".next", "end_selector": ".end", "description_selector": "#description",
                  "detail_complete_selector": ".complete", "detail_title_selector": "h1"}
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(headless=True)
            except Exception as exc:
                # CI's browser job explicitly installs Chromium; source-only CI can
                # report this test skipped rather than represent it as a live pass.
                self.skipTest(f"Chromium not installed: {type(exc).__name__}")
            context = browser.new_context(service_workers="block")
            try:
                def route_handler(route):
                    route.fulfill(status=200 if route.request.url in pages else 404,
                        content_type="text/html", body=pages.get(route.request.url, "Missing"))
                port = ReadOnlyPlaywrightPort({"company_site": config},
                    context_factory=lambda: context, fetcher=route_handler)
                adapter = adapter_for("company_site", browser=port)
                result = adapter.discover({"url": index, "company": "Example"})
                self.assertTrue(result.complete, result.reason)
                self.assertEqual(result.pages, 2)
                self.assertEqual(len(result.listings), 2)
                detail = adapter.detail(result.listings[0])
                self.assertTrue(detail["complete"], detail.get("reason"))
                self.assertEqual(detail["text"], "Python and SQL")
                # The same terminal marker does not establish a planned search
                # until actual native filter controls match on every page.
                plan = {"keywords":"Engineer", "location":"United States",
                        "native_filters":{"job_type":"full_time"}}
                planned = {"url":index,"company":"Example","query_plan":plan}
                self.assertFalse(adapter.discover(planned).complete)
                controls = '<input id="q" value="Engineer"><span id="country">United States</span><button id="type" aria-pressed="true">Full-time</button>'
                for url in (index, page2):
                    pages[url] = controls + pages[url]
                config["scope_observation_selectors"] = {
                    "keywords":{"selector":"#q","read":"input_value"},
                    "location":{"selector":"#country"},
                    "job_type":{"selector":"#type","read":"aria-pressed","values":{"true":"full_time"}},
                }
                verified = adapter.discover(planned)
                self.assertTrue(verified.complete, verified.reason)
                pages[page2] = pages[page2].replace("United States", "United Kingdom")
                self.assertFalse(adapter.discover(planned).complete)
                self.assertEqual(len(context.pages), 0)
            finally:
                context.close()
                browser.close()
