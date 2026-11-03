"""New suite protocol boundaries; no model calls or historical rescoring."""
import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib
import json
from pathlib import Path
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator
from pilot.adapter import BudgetExhausted, ToolError
from pilot.codex_runner import INSTRUCTIONS, start_parameters
from pilot.session import public_task
from pilot.suite_core import FAMILIES, build_task, evaluate_suite, make_request, run_plan, validate_plan
from pilot.suite_session import SuiteAdapter


def output(prefix):
    parent = Path('reports/suite-generation-development-001/shared-tests')
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=parent))


class SuiteCoreTests(unittest.TestCase):
    def test_exact_public_schema_and_adapter_agree(self):
        for name in FAMILIES:
            task = public_task(name)
            plan = importlib.import_module('pilot.' + name + '_reference').reference_plan()
            validate_plan(task, plan)
            schema = task['tools'][0]['parameters']
            first = plan['steps'][0]['request']
            examples = [first, {**first, 'assertions': [{'expression': 'status', 'operator': 'equals', 'value': 200}]},
                        {**first, 'path': '/_health'}, {**first, 'extra': True},
                        {**first, 'assertions': ['status=200']}, {**first, 'assertions': [{'expression': 'status', 'operator': 'equals'}]}]
            for example in examples:
                schema_ok = Draft202012Validator(schema).is_valid(example)
                try:
                    make_request(task, example)
                    adapter_ok = True
                except ToolError as exc:
                    self.assertIn('run_request', str(exc))
                    adapter_ok = False
                self.assertEqual(schema_ok, adapter_ok, example)
            bad = copy.deepcopy(plan)
            bad['steps'][0]['assertions'] = ['status=200']
            with self.assertRaisesRegex(ToolError, 'collection.steps'):
                validate_plan(task, bad)
            bad = copy.deepcopy(plan)
            bad['steps'][0]['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': {'ref': 'future'}}]
            with self.assertRaisesRegex(ToolError, 'previous capture'):
                validate_plan(task, bad)
        self.assertEqual(start_parameters('/tmp')['baseInstructions'], INSTRUCTIONS)
        suite = start_parameters('/tmp', public_task(FAMILIES[0]))
        self.assertIn('colecciones de pruebas', suite['baseInstructions'])
        self.assertEqual([t['name'] for t in suite['dynamicTools']], ['run_request', 'submit_result'])

    def test_exploration_limit_rejects_without_http(self):
        task = public_task(FAMILIES[0])
        adapter = SuiteAdapter(task, 'http://127.0.0.1:1', {}, output('budget-') / 'evidence')
        adapter.attempts = 24
        with self.assertRaises(BudgetExhausted):
            adapter.run_request(method='GET', path='/catalog/{scope}', params={'scope': 'main'})
        self.assertEqual(adapter.attempts, 24)
        self.assertEqual(adapter.records, [])

    def test_partial_budget_and_invalid_execution_are_not_missed_defects(self):
        task = public_task(FAMILIES[0])
        plan = importlib.import_module('pilot.' + FAMILIES[0] + '_reference').reference_plan()
        for status in ('replay_budget_exhausted', 'invalid_execution', 'infrastructure_error', 'evaluator_error'):
            shared = {}
            @contextmanager
            def serve(*args):
                shared['state'] = {'http': []}
                yield 'mock', shared['state']
            def replay(task, plan, url, folder):
                folder.mkdir()
                shared['state']['http'].append({'partial': True})
                if status == 'evaluator_error':
                    raise KeyError('internal test error')
                return {'status': status, 'http_calls': 0 if status == 'replay_budget_exhausted' else 1, 'results': []}
            module = SimpleNamespace(CASES=[('correct', 'correct', 'base'), ('mutant', 'defect', 'base')], serve_case=serve)
            folder = output('termination-') / 'evaluation'
            with patch('pilot.suite_core.family', return_value=module), patch('pilot.suite_core.health', return_value={'passed': True}), patch('pilot.suite_core.run_plan', side_effect=replay):
                result = evaluate_suite(FAMILIES[0], plan, folder, task)
            self.assertEqual(result['defects_missed'], [])
            self.assertEqual(result['defects_not_evaluated'], ['defect'])
            self.assertIsNone(result['implementations']['mutant']['detected'])
            self.assertFalse(result['full_success'])
            if status == 'replay_budget_exhausted':
                self.assertEqual(result['http_calls'], 2)
                self.assertEqual(result['infrastructure_cases'], [])
                self.assertEqual(result['replay_budget_exhausted_cases'], ['correct', 'mutant'])
                self.assertTrue((folder / 'mutant/http.json').exists())
            if status == 'evaluator_error':
                self.assertEqual(result['evaluator_error_cases'], ['correct', 'mutant'])
                self.assertEqual(result['infrastructure_cases'], [])

    def test_json_uniqueness_and_typed_set_equality_via_real_noodle_http(self):
        class Handler(BaseHTTPRequestHandler):
            counter = 0
            def log_message(self, *args):
                pass
            def do_GET(self):
                values = [1, '1', False, None]
                if Handler.counter:
                    values.reverse()
                Handler.counter += 1
                body = json.dumps({'ids': values, 'requests': [{'a': 1, 'b': 2}, {'b': 2, 'a': 1}], 'text': '.sort()) new Set(a).size'}).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        task = build_task({'spec_version': 'test', 'capability': 'suite_generation', 'contract': {},
                           'routes': [{'method': 'GET', 'path': '/probe', 'allowed_statuses': [200]}],
                           'expressions': ['status', 'body.ids', 'body.requests', 'body.text']})
        plan = {'version': 1, 'steps': [
            {'id': 'first', 'request': {'method': 'GET', 'path': '/probe'}, 'capture': {'ids': 'body.ids'}, 'assertions': []},
            {'id': 'second', 'request': {'method': 'GET', 'path': '/probe'}, 'capture': {}, 'assertions': [
                {'op': 'set_equals', 'actual': 'body.ids', 'expected': {'ref': 'ids'}},
                {'op': 'unique', 'actual': 'body.ids'}, {'op': 'unique', 'actual': 'body.requests'}, {'op': 'equals', 'actual': 'body.text', 'expected': '.sort()) new Set(a).size'}]}]}
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            result = run_plan(task, plan, f'http://127.0.0.1:{server.server_port}', output('json-semantics-') / 'replay')
        finally:
            server.shutdown(); server.server_close(); thread.join()
        self.assertEqual(result['status'], 'assertion_failed')
        tests = result['results'][1]['tests']['results']
        self.assertEqual([(t['name'], t['passed']) for t in tests], [('second:0', True), ('second:1', True), ('second:2', False), ('second:3', True)])


if __name__ == '__main__':
    unittest.main()

class SuiteBatchTests(unittest.TestCase):
    def test_nine_fixed_sessions_preserve_failed_attempt_and_pending_reviews(self):
        from pilot.suite_session import suite_batch, unevaluated
        from pilot.suite_report import render
        calls = []
        def run(variant, folder, time_limit, task_name):
            calls.append((variant, folder.name, time_limit, task_name))
            folder.mkdir()
            session = folder / 'session'; session.mkdir()
            (session / 'metadata.json').write_text(json.dumps({'http_calls': 3}))
            report = {'termination': {'status': 'budget_exhausted' if len(calls) == 2 else 'no_submission'},
                      'metrics': unevaluated('Synthetic test without model')}
            (folder / 'attempt-result.json').write_text(json.dumps({'metadata': {'agent_duration_seconds': 5, 'attempt_duration_seconds': 6}, 'score': report}))
            return report
        folder = output('batch-')
        with patch('pilot.codex_runner.run_codex', side_effect=run):
            self.assertEqual(suite_batch(folder / 'attempts'), 0)
        expected = [("A", f'{prefix}-{n:02}', 360, family) for n in range(1, 4)
                    for prefix, family in zip(('SG-P', 'SG-J', 'SG-AC'), FAMILIES)]
        self.assertEqual(calls, expected)
        rows = json.loads((folder / 'attempts/results.json').read_text())['attempts']
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[1]['termination']['status'], 'budget_exhausted')
        self.assertTrue(all(r['human_review'] == {'status': 'pending', 'score': None} for r in rows))
        summary = render(folder / 'attempts', folder / 'review')
        self.assertEqual(summary['human_approvals_added'], 0)
        self.assertEqual(summary['human_reviews_pending'], 9)
        self.assertEqual(summary['full_success'], 0)
        self.assertTrue((folder / 'review/SG-AC-03.md').exists())
        text = (folder / 'review/RESULTS.md').read_text()
        self.assertIn('— / — / 3', text)
        self.assertNotIn('| 0/2 |', text)
