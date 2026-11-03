"""Public selector rules verified through real HTTP and Noodle, without models."""
import copy
from pathlib import Path
import tempfile
import unittest

from pilot.adapter import write_json
from pilot.resume_regression import ResumeRegressionAdapter, _serve_case
from pilot.resume_regression_plan import run_plan


class SelectorSemanticsTests(unittest.TestCase):
    def test_null_missing_paths_and_captures(self):
        parent = Path('reports/resume-regression-confirmation-001/selector-validation')
        parent.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=parent))
        operators = [{'op': 'equals', 'expected': None}, {'op': 'not_equals', 'expected': None},
                     {'op': 'gt', 'expected': 0}, {'op': 'count_equals', 'expected': 0},
                     {'op': 'set_equals', 'expected': {'ref': 'inventory_ids'}},
                     {'op': 'unique'}, {'op': 'nonempty'}]
        cases = [
            ('null_leaf', {'method': 'POST', 'path': '/quota', 'body': {'successful_pages': None}}, 'body.successful_pages'),
            ('missing_leaf', {'method': 'GET', 'path': '/source/manifest'}, 'body.state'),
            ('null_parent', {'method': 'POST', 'path': '/imports', 'body': {}}, 'body.error.code'),
            ('missing_parent', {'method': 'GET', 'path': '/source/manifest'}, 'body.error.code'),
        ]
        plan = {'version': 1, 'steps': [
            {'id': 'inventory', 'request': {'method': 'GET', 'path': '/source/manifest'},
             'capture': {'inventory_ids': 'body.ids'}, 'assertions': []},
            *[{'id': name, 'request': request, 'capture': {},
               'assertions': [dict(op, actual=expression) for op in operators]}
              for name, request, expression in cases]]}
        with _serve_case('fixed') as (url, state):
            replay = run_plan(plan, url, output / 'plan')
            self.assertEqual(replay['status'], 'assertion_failed')
            self.assertEqual(replay['http_calls'], 5)
            for index, row in enumerate(replay['results'][1:]):
                expected = [True, False, False, False, False, False, False] if index == 0 else [False] * 7
                self.assertEqual([r['passed'] for r in row['tests']['results']], expected)
            adapter = ResumeRegressionAdapter(url, {}, output / 'exploration')
            exploration = []
            for index, (name, request, expression) in enumerate(cases):
                with self.subTest(case=name):
                    result = adapter.run_request(**request, assertions=[{'expression': expression, 'operator': 'equals', 'value': None}])
                    exploration.append(result)
                    self.assertEqual(result['assertions']['results'][0]['passed'], index == 0)
                    capture_plan = {'version': 1, 'steps': [dict(id='capture_field', request=copy.deepcopy(request),
                                                                 capture={'observed': expression}, assertions=[])]}
                    captured = run_plan(capture_plan, url, output / ('capture-' + name))
                    self.assertEqual(captured['status'], 'passed' if index == 0 else 'invalid_execution')
                    observation = captured['results'][0]['captures']['results'][0]
                    self.assertEqual(observation['success'], index == 0)
                    if index == 0:
                        self.assertIsNone(observation['value'])
            write_json(output / 'exploration.json', exploration)


if __name__ == '__main__':
    unittest.main()
