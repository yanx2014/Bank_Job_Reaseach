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

    def test_disjoint_skill_evidence_must_validate_every_quote(self):
        text = TEXT.replace("Python and SQL.", "Python is required for delivery.\nUse SQL for data access.")
        record = facts()
        record["evidence"]["required_skills"] = ["Python is required for delivery.", "Use SQL for data access."]
        self.assertEqual(self.qualify(record, text), "ELIGIBLE_QUEUED")
        record["evidence"]["required_skills"].append("Invented unrelated endorsement")
        result = qualify(ROOT, listing(), {"url": listing()["canonical_url"], "complete": True,
                                          "text": text, "metadata": {}},
                         record, history=lambda *_: (0, False, False))
        self.assertEqual(result["outcome"], "NEEDS_REVIEW")
        self.assertEqual(result["analyst_validation"]["evidence_shapes"]["required_skills"]["count"], 3)
        self.assertNotIn("Invented unrelated endorsement", str(result))
        record["evidence"]["required_skills"] = ["Python is required for delivery."]
        self.assertEqual(self.qualify(record, text), "NEEDS_REVIEW")
        record["evidence"]["required_skills"] = "Python is required for delivery. … Use SQL for data access."
        self.assertEqual(self.qualify(record, text), "NEEDS_REVIEW")

    def test_provider_language_requires_matching_exact_code(self):
        text = TEXT.replace("English.", "")
        record = facts()
        record["evidence"]["posting_language"] = "en-US"
        self.assertEqual(self.qualify(record, text, {"language": "en-US"}), "ELIGIBLE_QUEUED")
        self.assertEqual(self.qualify(record, text, {"language": "fr"}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text, {"language": "en-US", "inLanguage": "fr"}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text, {"location_country": "US"}), "NEEDS_REVIEW")

    def test_empty_skill_evidence_preserves_uncertainty(self):
        record = facts(required_skills=[])
        record["evidence"]["required_skills"] = []
        # An empty analyst output is not proof that the posting has no skills.
        self.assertEqual(self.qualify(record), "NEEDS_REVIEW")
    def test_exact_provider_active_boolean_citation(self):
        text = TEXT.replace("Apply now.", "")
        record = facts()
        for citation in ("true", "active: true", '"active": true', "metadata.active = true",
                         "snapshot.metadata.active: true"):
            with self.subTest(citation=citation):
                record["evidence"]["active"] = citation
                self.assertEqual(self.qualify(record, text, {"active": True}), "ELIGIBLE_QUEUED")
        for citation in ("active: false", "unrelated: true", "active: true (assumed)"):
            record["evidence"]["active"] = citation
            self.assertEqual(self.qualify(record, text, {"active": True}), "NEEDS_REVIEW")
        record["evidence"]["active"] = "active: true"
        self.assertEqual(self.qualify(record, text, {"active": "true"}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text + " Position closed.", {"active": True}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text, {"active": False}), "NEEDS_REVIEW")

    def test_provider_labels_for_date_contract_language_and_workplace(self):
        text = TEXT.replace(f"Published {TODAY}.", "").replace("full-time", "").replace("English.", "")
        record = facts()
        metadata = {"first_published": TODAY + "T08:30:17-05:00", "employmentType": "FullTime",
                    "language": "en", "workplaceType": "OnSite"}
        record["evidence"].update(posting_date="metadata.first_published = " + metadata["first_published"],
                                  contract_type='"employmentType": "FullTime"',
                                  posting_language='"language": "en"', work_arrangement="workplaceType: OnSite")
        self.assertEqual(self.qualify(record, text, metadata), "ELIGIBLE_QUEUED")
        mismatched = dict(metadata, first_published="2020-01-01T08:30:17-05:00")
        self.assertEqual(self.qualify(record, text, mismatched), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text, dict(metadata, employmentType="PartTime")), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text, dict(metadata, language="fr")), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, text, dict(metadata, workplaceType="Remote")), "NEEDS_REVIEW")
        metadata["publishedAt"] = metadata.pop("first_published")
        record["evidence"]["posting_date"] = "publishedAt: " + metadata["publishedAt"]
        self.assertEqual(self.qualify(record, text, metadata), "ELIGIBLE_QUEUED")
        metadata["createdAt"] = metadata.pop("publishedAt")
        record["evidence"]["posting_date"] = "createdAt: " + metadata["createdAt"]
        self.assertEqual(self.qualify(record, text, metadata), "NEEDS_REVIEW")
    def test_nested_ashby_postal_address_citations(self):
        # Real provider responses include postalAddress within address, not flat fields.
        text = TEXT.replace("New York, NY, United States.", "").replace("On-site in United States.", "On-site.")
        record = facts(region="New York")
        record["evidence"].update(city="metadata.address.postalAddress.addressLocality: New York",
                                  region="metadata.address.postalAddress.addressRegion: New York",
                                  market="metadata.address.postalAddress.addressCountry: United States",
                                  work_country="metadata.address.postalAddress.addressCountry: United States",
                                  work_arrangement="On-site")
        metadata = {"address": {"postalAddress": {"addressLocality": "New York",
                                                 "addressRegion": "New York",
                                                 "addressCountry": "United States"}}}
        self.assertEqual(self.qualify(record, text, metadata), "ELIGIBLE_QUEUED")
        # Wrong values in authoritative fields must outweigh isolated text matches.
        self.assertEqual(self.qualify(record, TEXT, {**metadata, "location_city": "San Francisco"}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, TEXT, {**metadata, "location_country": "France"}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, TEXT, {**metadata, "location_region": "Ile-de-France"}), "NEEDS_REVIEW")
        forged = dict(record["evidence"], city="metadata.address.addressLocality: Paris")
        self.assertEqual(self.qualify(dict(record, evidence=forged), text, metadata), "NEEDS_REVIEW")
        # Remote work cannot derive authorization geography from a posting office.
        record["work_arrangement"] = "remote"
        record["evidence"]["work_arrangement"] = "Remote"
        self.assertEqual(self.qualify(record, text.replace("On-site", "Remote"), metadata), "NEEDS_REVIEW")

    def test_verified_headquarters_metadata_conflicts_and_no_location_inference(self):
        record = facts()
        self.assertEqual(self.qualify(record, metadata={"employer_headquarters_country": "FR"}), "NEEDS_REVIEW")
        self.assertEqual(self.qualify(record, metadata={"employer_headquarters_country": "US"}), "ELIGIBLE_QUEUED")
        record["evidence"]["employer_headquarters_country"] = "based in United States"
        text = TEXT.replace("US HQ", "based in United States")
        self.assertEqual(self.qualify(record, text), "NEEDS_REVIEW")
        record["evidence"]["employer_headquarters_country"] = "metadata.employer_headquarters_country: US"
        # This existing receipt field can only be emitted by the verified source
        # capture path; the hook must match its value, never listing target/location.
        self.assertEqual(self.qualify(record, text, {"employer_headquarters_country": "US"}), "ELIGIBLE_QUEUED")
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
