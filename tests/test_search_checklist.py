from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from ats_automation.search.checklist import qualify
from test_search_e2e import ROOT, TODAY, TEXT, facts, listing


class SearchChecklistTests(unittest.TestCase):
    def qualify(self, record, text=TEXT, metadata=None, history=lambda *_: (0, False, False)):
        return qualify(ROOT, listing(), {"url": listing()["canonical_url"], "complete": True,
                                         "text": text, "metadata": metadata or {}},
                       record, history=history)["outcome"]

    def test_valid_and_fabricated_values(self):
        self.assertEqual(self.qualify(facts()), "ELIGIBLE_QUEUED")
        for record in (facts(salary_base_annual_max=140000), facts(required_skills=["Python", "Docker"]),
                       facts(role_family="Applied AI Engineer"), facts(city="Paris"), facts(active=False),
                       facts(mandatory_experience_years=None), facts(sponsorship_available="not_stated")):
            with self.subTest(record=record):
                self.assertEqual(self.qualify(record), "NEEDS_REVIEW")

    def test_undisclosed_salary_and_sponsorship(self):
        record = facts(salary_disclosure="not_disclosed", salary_base_annual_max=None,
                       salary_currency="", sponsorship_available="not_stated")
        text = TEXT.replace("Annual base salary USD 120000.", "Competitive salary.").replace(
            "Visa sponsorship available.", "")
        self.assertEqual(self.qualify(record, text), "ELIGIBLE_QUEUED")
        self.assertEqual(self.qualify(record, text + " Visa sponsorship is unavailable."), "NEEDS_REVIEW")
        record["sponsorship_available"] = "not_available"
        record["evidence"]["sponsorship_available"] = "Visa sponsorship is unavailable"
        self.assertEqual(self.qualify(record, text + " Visa sponsorship is unavailable."), "REFUSED")

    def test_salary_boundary_and_false_compensation(self):
        record = facts(salary_base_annual_max=119999)
        record["evidence"]["salary_base_annual_max"] = "Annual base salary USD 119999"
        self.assertEqual(self.qualify(record, TEXT.replace("120000","119999")), "REFUSED")
        record = facts()
        record["evidence"]["salary_base_annual_max"] = "Annual base salary USD 120000 including bonus"
        self.assertEqual(self.qualify(record, TEXT.replace("120000.", "120000 including bonus.")),
                         "NEEDS_REVIEW")

    def test_missing_history_and_quota(self):
        self.assertEqual(self.qualify(facts(), history=lambda *_: (0, False, True)), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(facts(), history=lambda *_: (2, False, False)), "REFUSED")
        self.assertEqual(self.qualify(facts(), history=lambda *_: (1, False, False)), "ELIGIBLE_QUEUED")
        self.assertEqual(self.qualify(facts(), history=lambda *_: (0, True, False)), "REFUSED")

    def test_authoritative_metadata_mismatch(self):
        self.assertEqual(self.qualify(facts(), metadata={"active": False}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(facts(), metadata={"publication_date":"2020-01-01"}), "NEEDS_REVIEW")

    def test_experience_preferred_and_minimum(self):
        record = facts(mandatory_experience_years=None, verified_relevant_experience_years=None)
        text = TEXT.replace("0 years minimum.", "3 years preferred.")
        self.assertEqual(self.qualify(record, text), "ELIGIBLE_QUEUED")
        self.assertEqual(self.qualify(record, text.replace("preferred", "required")), "NEEDS_REVIEW")

    def test_headcount_evidence_and_candidate_requirement(self):
        record = facts(employer_global_employee_count=100000)
        record["evidence"]["employer_global_employee_count"] = "Annual base salary USD 120000"
        self.assertEqual(self.qualify(record), "NEEDS_REVIEW")
        record = facts(indispensable_requirements=[dict(name="security clearance", mandatory=True,
                                                       candidate_meets=True)])
        record["evidence"]["indispensable_requirements"] = "security clearance"
        self.assertEqual(self.qualify(record, TEXT + " Requires security clearance."), "NEEDS_REVIEW")


if __name__ == "__main__":
    unittest.main()
