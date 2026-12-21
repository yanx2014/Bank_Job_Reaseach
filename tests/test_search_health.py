"""Deterministic URL health security and transport tests."""
import unittest
from unittest.mock import patch

from ats_automation.search.health import (
    Response, SafeHTTPS, SourceAccessError, check_url, https_host
)


class FakeTransport:
    def __init__(self, response):
        self.response = response

    def get(self, url, *, allowed_hosts):
        return self.response


class HealthTests(unittest.TestCase):
    def test_exact_status_and_blocked_200(self):
        url = "https://careers.example.com/jobs"
        for code, body, usable in [(200, "Jobs", True), (200, "<title>Just a moment", False),
                                    (204, "", False), (404, "Missing", False)]:
            with self.subTest(code=code, body=body):
                result = check_url(url, transport=FakeTransport(Response(code, url, body, {})))
                self.assertEqual(result.status, code)
                self.assertEqual(result.usable, usable)

    def test_redirect_origin(self):
        url = "https://careers.example.com/jobs"
        dest = "https://jobs.other.example/board"
        transport = FakeTransport(Response(200, dest, "Jobs", {}, (url, dest)))
        self.assertFalse(check_url(url, transport=transport).usable)
        self.assertTrue(check_url(url, transport=transport,
                                  allowed_hosts={"careers.example.com", "jobs.other.example"}).usable)

    def test_private_and_non_https_rejected_without_transport(self):
        for url in ["http://example.com", "https://127.0.0.1/x", "https://localhost/",
                    "https://a:b@example.com", "https://example.com:444/"]:
            with self.subTest(url=url), self.assertRaises(SourceAccessError):
                https_host(url)

    def test_dns_private_resolution(self):
        with patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 443))]):
            with self.assertRaises(SourceAccessError):
                SafeHTTPS._address("public.example")

    def test_safe_transport_redirect_and_retry(self):
        url = "https://jobs.example.com/careers"
        next_url = "https://jobs.example.com/list"
        responses = [Response(429, url, "", {"retry-after": "0"}),
                     Response(302, url, "", {"location": "/list"}),
                     Response(200, next_url, "Jobs", {})]
        client = SafeHTTPS()
        with patch.object(client, "_get_once", side_effect=responses):
            result = client.get(url)
        self.assertEqual(result.status, 200)
        self.assertEqual(result.redirect_chain, (url, next_url))

    def test_redirect_loop_fails(self):
        url = "https://jobs.example.com/careers"
        client = SafeHTTPS()
        with patch.object(client, "_get_once", return_value=Response(302, url, "", {"location": "/careers"})):
            with self.assertRaisesRegex(SourceAccessError, "redirect_loop"):
                client.get(url)
