from __future__ import annotations

import unittest

from ats_automation.idempotency import IdentityError, canonical_job_key


class IdempotencyTests(unittest.TestCase):
    def test_source_identifier_is_preferred(self) -> None:
        self.assertEqual(
            canonical_job_key("LinkedIn", "4413219401", "Ignored", "Ignored", "Ignored"),
            "linkedin:4413219401",
        )

    def test_fingerprint_matches_legacy_registry_format(self) -> None:
        self.assertEqual(
            canonical_job_key(
                "LinkedIn",
                "",
                "DV Trading",
                "Junior Trading Operations Analyst",
                "United Kingdom",
            ),
            "fingerprint:dv-trading|junior-trading-operations-analyst|united-kingdom",
        )

    def test_invalid_source_identifier_is_rejected(self) -> None:
        with self.assertRaises(IdentityError):
            canonical_job_key("LinkedIn", "bad/id", "A", "B", "C")


if __name__ == "__main__":
    unittest.main()

