"""Bounded paired experiment checks; all model transports are mocked."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from pilot import approvals_experiment as experiment
from pilot.adapter import write_json
from pilot.codex_runner import CLI_VERSION, run_codex
from pilot.incident_evaluation_v2 import evaluate, load_evidence


class ApprovalsExperimentTests(unittest.TestCase):
    def test_only_initial_recipe_changes_and_historical_input_is_exact(self):
        tasks = experiment.conditions()
        historical = experiment.read(experiment.ORIGINAL / 'session/task.json')
        self.assertEqual(tasks['A'], historical)
        restored = copy.deepcopy(tasks['B'])
        restored['contract']['regression_requirements'] = restored['contract']['regression_requirements'].replace(
            experiment.INVARIANT, experiment.RECIPE, 1)
        self.assertEqual(restored, historical)
        self.assertEqual(tasks['A']['tools'], tasks['B']['tools'])
        self.assertEqual(tasks['A']['budgets'], tasks['B']['budgets'])

    def test_randomized_order_has_exactly_three_independent_pairs(self):
        for seed in range(20):
            order = experiment.randomized_order(seed)
            self.assertEqual(order, experiment.randomized_order(seed))
            self.assertEqual(len({row['id'] for row in order}), 6)
            for pair in range(1, 4):
                self.assertEqual({r['condition'] for r in order if r['pair'] == pair}, {'A', 'B'})
                self.assertEqual([r['pair'] for r in order[(pair - 1) * 2:pair * 2]], [pair, pair])
        self.assertNotEqual(experiment.randomized_order(1), experiment.randomized_order(2))

    def test_legacy_recipe_coverage_is_not_a_detection_or_legitimate_gate(self):
        session = experiment.ORIGINAL / 'session'
        plan = experiment.read(session / 'submission.json')['collection']
        previous, journals = load_evidence(session / 'collection-replays', plan)
        for row in previous['implementations'].values():
            if row.get('contract_coverage'):
                row['contract_coverage']['checks']['stale_approval_before_processing_state_checked'] = False
                row['contract_coverage']['passed'] = False
        metrics = evaluate(experiment.TASK, experiment.conditions()['B'], plan, previous, journals)
        self.assertTrue(metrics['detected_in_all_datasets'])
        self.assertTrue(metrics['correct_controls_passed'])
        self.assertTrue(experiment.legitimate_control(metrics))
        self.assertFalse(metrics['contract_coverage_passed'])

    def test_runner_uses_an_independent_copy_of_the_frozen_condition(self):
        task = experiment.conditions()['B']
        original = copy.deepcopy(task)
        client = Mock()
        version = subprocess.CompletedProcess([], 0, CLI_VERSION + '\n', '')
        with tempfile.TemporaryDirectory() as folder, patch('pilot.codex_runner.Client', return_value=client), \
             patch('pilot.codex_runner.subprocess.run', return_value=version), \
             patch('pilot.codex_runner.preflight', return_value={}) as preflight:
            result = run_codex('A', Path(folder) / 'attempt', preflight_only=True, time_limit=10,
                               task_name=experiment.TASK, task_override=task)
        passed = preflight.call_args.args[2]
        self.assertIsNot(passed, task)
        self.assertEqual(passed['contract'], task['contract'])
        self.assertEqual(passed['budgets']['wall_time_limit_seconds'], 10)
        self.assertEqual(task, original)
        self.assertFalse(result['generation_started'])
        client.close.assert_called_once()

    def test_six_failed_sessions_are_retained_without_retries_and_freeze_is_enforced(self):
        def validation(output, tasks):
            output.mkdir()
            write_json(output / 'validation.json', {'passed': True, 'model_calls': 0})

        calls = []

        def fake_run(variant, output, **kwargs):
            calls.append((output.name, kwargs['task_override']))
            output.mkdir()
            score = {'termination': {'status': 'no_submission'}}
            write_json(output / 'attempt-result.json', {'metadata': {}, 'score': score})
            return score

        version = subprocess.CompletedProcess([], 0, CLI_VERSION + '\n', '')
        sources = {'pilot/approvals_experiment.py': experiment.digest(Path(experiment.__file__))}
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(experiment, 'validate_references', side_effect=validation), \
             patch.object(experiment, 'frozen_hashes', return_value=sources), \
             patch.object(experiment.subprocess, 'run', return_value=version), \
             patch.object(experiment, 'run_codex', side_effect=fake_run):
            output = Path(folder) / 'experiment'
            experiment.prepare(output)
            protocol = experiment.verify_freeze(output)
            self.assertEqual(experiment.run(output), 0)
            self.assertEqual([c[0] for c in calls], [r['id'] for r in protocol['order']])
            tasks = experiment.conditions()
            for (identity, task), row in zip(calls, protocol['order']):
                self.assertEqual(task, tasks[row['condition']])
            results = experiment.read(output / 'results.json')
            self.assertEqual(len(results['attempts']), 6)
            self.assertEqual(results['not_started'], [])
            self.assertTrue(all(r['human_review']['status'] == 'pending' for r in results['attempts']))
            with self.assertRaises(FileExistsError):
                experiment.run(output)
            self.assertEqual(len(calls), 6)
            (output / 'frozen/B-task.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'Frozen artifacts changed'):
                experiment.run(output)
            self.assertEqual(len(calls), 6)


if __name__ == '__main__':
    unittest.main()
