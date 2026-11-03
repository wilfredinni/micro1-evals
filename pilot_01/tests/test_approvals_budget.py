"""Fixed B720 plan and observable timing, without model calls."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pilot import approvals_budget as budget
from pilot.adapter import write_json


class ApprovalsBudgetTests(unittest.TestCase):
    def test_only_two_public_time_fields_change(self):
        original = budget.read(budget.BASELINE / 'frozen/B-task.json')
        updated = budget.task_input()
        self.assertEqual(updated['budgets']['wall_time_limit_seconds'], 720)
        self.assertEqual(updated['budgets']['provisional_candidate_seconds'], 720)
        restored = copy.deepcopy(updated)
        for key in ('wall_time_limit_seconds', 'provisional_candidate_seconds'):
            restored['budgets'][key] = 360
        self.assertEqual(restored, original)

    def test_historical_timeout_after_accepted_delivery_keeps_receipt_and_unknown_causes(self):
        times = budget.timing(budget.BASELINE / 'P3-B')
        self.assertTrue(times['accepted_within_budget'])
        self.assertAlmostEqual(times['acceptance_request_seconds'], 358.29546, places=2)
        self.assertEqual(len(times['format_rejections']), 2)
        self.assertGreater(times['turn_seconds'], 360)
        self.assertAlmostEqual(times['local_tool_handling_seconds'] + times['outside_local_tool_handling_seconds'], times['turn_seconds'])
        self.assertLess(times['reported_http_seconds'], times['noodle_process_seconds'])
        self.assertLess(times['noodle_process_seconds'], times['local_tool_handling_seconds'])
        self.assertIsNone(times['reasoning_seconds'])
        self.assertIsNone(times['provider_network_seconds'])

    def test_no_collection_is_not_delivery_or_measured_reasoning(self):
        times = budget.timing(budget.BASELINE / 'P1-B')
        self.assertFalse(times['accepted'])
        self.assertFalse(times['accepted_within_budget'])
        self.assertIsNone(times['acceptance_response_seconds'])
        self.assertGreater(times['after_last_http_response_seconds'], 260)
        self.assertEqual(len(times['calls']), 24)

    def test_exactly_five_failures_kept_without_replacements_or_resume(self):
        calls = []
        def fake_run(variant, directory, **options):
            calls.append(directory.name)
            self.assertEqual(options['time_limit'], 720)
            self.assertEqual(options['task_override'], budget.task_input())
            directory.mkdir()
            result = {'termination': {'status': 'infrastructure_error', 'reason': 'scripted'}}
            write_json(directory / 'attempt-result.json', {'metadata': {'wall_time_limit_seconds': 720}, 'score': result})
            return result
        with tempfile.TemporaryDirectory() as temp, patch.object(budget, 'verify', return_value={'protocol_version': 'test'}), \
             patch.object(budget, 'run_codex', side_effect=fake_run):
            root = Path(temp);(root/'frozen').mkdir()
            write_json(root/'frozen/task.json', budget.task_input())
            write_json(root/'freeze.json', {})
            self.assertEqual(budget.run(root), 0)
            self.assertEqual(calls, budget.ORDER)
            rows = budget.read(root/'results.json')['attempts']
            self.assertEqual(len(rows), 5)
            self.assertTrue(all(r['metrics'] is None and not r['delivery_within_budget'] for r in rows))
            self.assertTrue(all(r['human_review']['reviewer'] is None and r['human_review']['approved'] is None for r in rows))
            with self.assertRaises(FileExistsError):
                budget.run(root)
            self.assertEqual(len(calls), 5)

    def test_freeze_rejects_changed_sources_before_model_start(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'frozen').mkdir()
            write_json(root/'frozen/protocol.json', {'order': budget.ORDER, 'budgets': {'wall_time_limit_seconds':720},
                'source_sha256': {'expected':'hash'}})
            write_json(root/'freeze.json', {'status':'frozen','files':{'frozen/protocol.json':budget.digest(root/'frozen/protocol.json')}})
            with patch.object(budget,'frozen_hashes',return_value={'changed':'hash'}), patch.object(budget,'run_codex') as model:
                with self.assertRaisesRegex(ValueError,'Sources changed'):
                    budget.run(root)
                model.assert_not_called()


if __name__ == '__main__':
    unittest.main()
