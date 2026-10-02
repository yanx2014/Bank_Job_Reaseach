import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from argparse import Namespace

spec = importlib.util.spec_from_file_location('registry', Path(__file__).parents[1] / 'job_registry.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class RegistryTests(unittest.TestCase):
    def row(self):
        row = {field: '' for field in r.LEGACY_FIELDS}
        row.update(record_id='test-1', canonical_key='linkedin:123', source='LinkedIn',
                   source_job_id='123', company='Test', title='Analyst', country='France',
                   internship_flag=False, skill_match_count=0, screening_status='eligible',
                   application_status='not_started', experience_gate='not_assessed',
                   language_gate='not_assessed', work_authorization='unknown',
                   sponsorship_required='unknown')
        return r.normalize_record(row)

    def test_cached_analysis_and_draft_resume(self):
        row = self.row()
        self.assertEqual(r.resume_action(row), 'SKIP_ALREADY_ANALYSED')
        row['application_status'] = 'form_in_progress'
        self.assertEqual(r.resume_action(row), 'RESUME_APPLICATION_NO_REANALYSIS')
        row['application_status'] = 'submitted'
        self.assertEqual(r.resume_action(row), 'BLOCK_ALREADY_SUBMITTED')

    def test_tracker_date_without_fabricated_timestamp(self):
        row = self.row()
        row.update(application_status='submitted', submitted_at_raw='il y a 5 h',
                   confirmation_evidence='LinkedIn: candidature déposée')
        self.assertEqual(r.normalize_record(row)['submitted_at_utc'], '')
        row['confirmation_evidence'] = ''
        with self.assertRaises(r.RegistryError):
            r.normalize_record(row)

    def test_upsert_idempotent_and_submitted_is_immutable(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with patch.object(r, 'CSV_PATH', base/'registry.csv'), patch.object(r, 'JSON_PATH', base/'registry.json'):
                r.write_csv([])
                row = self.row()
                src = base/'record.json'
                src.write_text(json.dumps(row))
                r.command_upsert(Namespace(record_json=str(src)))
                r.command_upsert(Namespace(record_json=str(src)))
                self.assertEqual(len(r.load_csv()), 1)
                row.update(application_status='submitted', submitted_at_utc='2026-10-02T12:00:00Z')
                src.write_text(json.dumps(row))
                r.command_upsert(Namespace(record_json=str(src)))
                row['application_status'] = 'not_started'
                src.write_text(json.dumps(row))
                with self.assertRaises(r.RegistryError):
                    r.command_upsert(Namespace(record_json=str(src)))
                self.assertEqual(r.load_csv(), r.load_json()['records'])

    def test_reanalysis_requires_a_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with patch.object(r, 'CSV_PATH', base/'registry.csv'), patch.object(r, 'JSON_PATH', base/'registry.json'):
                row = self.row()
                r.write_csv([row])
                row['screening_status'] = 'ineligible'
                src = base/'record.json'
                src.write_text(json.dumps(row))
                with self.assertRaises(r.RegistryError):
                    r.command_upsert(Namespace(record_json=str(src)))
                row['reanalysis_reason'] = 'User changed mandatory criteria'
                src.write_text(json.dumps(row))
                r.command_upsert(Namespace(record_json=str(src)))


if __name__ == '__main__':
    unittest.main()
