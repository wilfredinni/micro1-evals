"""Detection/completion separation, real Noodle references and saved-evidence checks."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from pilot.incident_evaluation_v2 import VERSION, evaluate, load_evidence
from pilot.incident_regrade import validate_references
from pilot.session import ROOT

BATCH = ROOT / 'reports/real-incidents-astra-xhigh-001'


def saved(attempt):
    directory = BATCH / attempt / 'session'
    task = json.loads((directory / 'task.json').read_text())
    plan = json.loads((directory / 'submission.json').read_text())['collection']
    previous, journals = load_evidence(directory / 'collection-replays', plan)
    return task, plan, previous, journals


class IncidentEvaluationV2Tests(unittest.TestCase):
    def test_nine_originals_keep_detection_and_completion_separate(self):
        rows = json.loads((BATCH / 'results.json').read_text())['attempts']
        self.assertEqual(len(rows), 9)
        self.assertEqual(json.loads((ROOT / 'public/incident-evaluation-v2.json').read_text())['metrics_version'], VERSION)
        for original in rows:
            with self.subTest(attempt=original['id']):
                task, plan, previous, journals = saved(original['id'])
                before = copy.deepcopy((task, plan, previous, journals))
                result = evaluate(original['task'], task, plan, previous, journals)
                self.assertEqual((task, plan, previous, journals), before)
                self.assertTrue(result['detected_in_all_datasets'])
                self.assertTrue(result['correct_controls_passed'])
                self.assertTrue(result['contract_coverage_passed'])
                self.assertEqual(result['complete_in_all_environments'], original['id'] not in ('RI-A-02', 'RI-A-03'))
                self.assertEqual(result['human_review'], {'status': 'pending', 'score': None})
                self.assertIsNone(result['approved'])
                self.assertIsNone(result['numeric_score'])
                if original['id'] in ('RI-A-02', 'RI-A-03'):
                    for case in ('deferred_approval_check-base', 'deferred_approval_check-remapped'):
                        report = result['implementations'][case]
                        self.assertIsNone(previous['implementations'][case]['detected'])
                        self.assertEqual(report['completeness']['http_steps'], 24)
                        self.assertEqual(report['completeness']['trusted_prefix_steps'], 13)
                        self.assertEqual(report['completeness']['first_interruption']['step_number'], 14)
                        self.assertEqual(report['attributed_detections'][0]['step_number'], 11 if original['id'] == 'RI-A-02' else 12)
                        self.assertTrue(all(w['step_number'] < 14 for w in report['attributed_detections']))

    def test_four_required_references_with_real_http(self):
        with tempfile.TemporaryDirectory() as directory:
            report = validate_references(Path(directory) / 'references')
        self.assertTrue(report['passed'])
        self.assertEqual(len(report['references']), 4)
        self.assertEqual(report['model_calls'], 0)
        self.assertEqual(report['human_approvals_added'], 0)

    def test_transport_is_not_detection_and_does_not_erase_verified_prefix(self):
        for failed_step, expected in ((6, None), (14, True)):
            task, plan, previous, journals = saved('RI-A-02')
            for case in ('deferred_approval_check-base', 'deferred_approval_check-remapped'):
                replay = previous['implementations'][case]
                row = replay['results'][failed_step - 1]
                row.update(status=None, body=None, captures={}, tests={}, failure_categories=['transport'], error='connection reset')
                replay['results'] = replay['results'][:failed_step]
                replay['status'] = 'infrastructure_error'
                journals[case] = journals[case][:failed_step - 1]
            result = evaluate('incident_approvals', task, plan, previous, journals)
            self.assertIs(result['detected_in_all_datasets'], expected)
            self.assertFalse(result['complete_in_all_environments'])
            self.assertTrue(result['correct_controls_passed'])

    def test_inconsistent_http_or_failed_health_controls_never_get_credit(self):
        for cause in ('http', 'health'):
            task, plan, previous, journals = saved('RI-A-02')
            for case in ('deferred_approval_check-base', 'deferred_approval_check-remapped'):
                if cause == 'http':
                    journals[case][10]['response']['body']['merged'] = False
                else:
                    previous['implementations'][case]['controls']['after']['passed'] = False
            result = evaluate('incident_approvals', task, plan, previous, journals)
            self.assertIsNone(result['detected_in_all_datasets'])
            for case in ('deferred_approval_check-base', 'deferred_approval_check-remapped'):
                self.assertEqual(result['implementations'][case]['attributed_detections'], [])
                self.assertTrue(result['implementations'][case]['completeness']['evidence_errors'])


if __name__ == '__main__':
    unittest.main()
