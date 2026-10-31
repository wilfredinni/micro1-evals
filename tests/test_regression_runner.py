"""Check the bounded regression-design batch without any model invocation."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pilot.calibration import calibrate
from pilot.codex_runner import run_codex
from pilot.session import task_variants


class RegressionPlanTests(unittest.TestCase):
    def test_three_fresh_attempts_and_separate_evaluation_accounting(self):
        calls = []
        def run(variant, output, time_limit, task_name):
            calls.append((variant, output.name, time_limit, task_name))
            output.mkdir()
            session = output / 'session'
            session.mkdir()
            (session / 'submission.json').write_text(json.dumps(None if output.name.endswith('02') else {'diagnosis': 'resume_contract_violation'}))
            (session / 'metadata.json').write_text(json.dumps({'http_calls': 7, 'setup_http_calls': 0}))
            rejected = output.name.endswith('02')
            report = {'automatic': {'score': 0 if rejected else 8, 'max_score': 8},
                      'human_review': {'status': 'pending', 'score': None, 'max_score': 2},
                      'termination': {'status': 'budget_exhausted' if rejected else 'completed'},
                      'regression_evaluation': {'http_calls': 0 if rejected else 42, 'phase': 'after_agent_turn', 'replays': {} if rejected else {'base-fixed': {'status': 'passed'}}}}
            (output / 'attempt-result.json').write_text(json.dumps({'metadata': {
                'agent_duration_seconds': 60, 'attempt_duration_seconds': 70}, 'score': report}))
            return report
        with tempfile.TemporaryDirectory() as directory, patch('pilot.calibration.run_codex', side_effect=run):
            output = Path(directory) / 'batch'
            self.assertEqual(calibrate(output, repetitions=3, time_limit=240, task_name='resume_regression'), 0)
            self.assertEqual(calls, [('A', f'RR-A-{n:02d}', 240, 'resume_regression') for n in range(1, 4)])
            manifest = json.loads((output / 'manifest.json').read_text())
            self.assertEqual(manifest['capability'], 'regression_design')
            self.assertEqual(manifest['coordinator_retries'], 0)
            rows = json.loads((output / 'results.json').read_text())['attempts']
            for row in rows:
                self.assertEqual(row['http_calls'], 7)
                self.assertEqual(row['duration_seconds'], 60)
                rejected = row['id'].endswith('02')
                self.assertEqual(row['regression_evaluation']['http_calls'], 0 if rejected else 42)
                self.assertEqual(row['delivery_status'], 'not_accepted' if rejected else 'accepted')
                self.assertEqual(row['semantic_evaluation_status'], 'not_evaluated' if rejected else 'evaluated')
                self.assertEqual(row['budget_exhausted'], rejected)
                self.assertEqual(row['protocol_version'], 'resume-regression-protocol-3')
                self.assertEqual(row['human_review']['status'], 'pending')

    def test_fixed_implementation_is_not_an_agent_session_variant(self):
        self.assertEqual(task_variants('resume_regression'), ('A',))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'never-created'
            with patch('pilot.codex_runner.Client', side_effect=AssertionError('must not launch')):
                for variant in ('B', 'C', '', 'AB', None, [], {}):
                    with self.subTest(variant=variant), self.assertRaises(ValueError):
                        run_codex(variant, output, task_name='resume_regression')
            self.assertFalse(output.exists())

class RegressionReviewTests(unittest.TestCase):
    def test_replays_and_specific_rubric_are_separate_from_exploration(self):
        from pilot.review import prepare_review
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory); batch = base / 'batch'; session = batch / 'RR-A-01/session'
            session.mkdir(parents=True)
            (batch / 'results.json').write_text(json.dumps({'attempts': [{'id': 'RR-A-01', 'termination': {'status': 'completed'}}]}))
            packet = {'task': {'capability': 'regression_design', 'contract': {'resume': 'public'},
                              'human_rubric': {'contract_application': 'exactly once <required>', 'evidence_based_attribution': 'scope of regression'}},
                      'submission': {'explanation': 'original explanation', 'regression': {'version': 1}},
                      'original_request': {}, 'evidence': [], 'missing_evidence_ids': []}
            original = json.dumps(packet)
            (session / 'human-review.json').write_text(original)
            evaluation = {'http_calls': 42, 'replays': [{'status': 'semantic_failure', 'implementation': 'defective'}]}
            (session / 'regression-evaluation.json').write_text(json.dumps(evaluation))
            rejected = {'tool': 'submit_result', 'arguments': {'explanation': 'rejected original'}, 'result': {'error': {'type': 'tool_input_error'}}}
            (session / 'transcript.jsonl').write_text(json.dumps(rejected)+'\n')
            prepare_review(batch, base / 'review')
            saved = json.loads((base / 'review/review-pending.json').read_text())['attempts'][0]
            self.assertEqual(saved['evidence'], [])
            self.assertEqual(saved['post_agent_evaluation'], evaluation)
            self.assertEqual(saved['rejected_submissions'], [rejected])
            self.assertIsNone(saved['criteria']['contract_application']['score'])
            self.assertEqual((session / 'human-review.json').read_text(), original)
            page = (base / 'review/index.html').read_text()
            self.assertIn('exactly once &lt;required&gt;', page)
            self.assertIn('scope of regression', page)
            self.assertIn('Ejecuciones posteriores del evaluador', page)


if __name__ == '__main__':
    unittest.main()
