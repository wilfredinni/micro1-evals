import json
from pathlib import Path
import unittest
import urllib.error
import urllib.request
import uuid

from pilot.adapter import write_json
from pilot.async_jobs import AsyncJobsSession, DATASET, serve_async_jobs
from pilot.async_jobs_evaluation import evaluate
from pilot.async_jobs_validation import reference_answer, validate_references
from pilot.codex_runner import start_parameters
from pilot.session import public_task

ROOT = Path(__file__).resolve().parent.parent


class AsyncJobsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'reports' / 'build-async-jobs-001' / ('tests-' + uuid.uuid4().hex[:12])
        cls.output.mkdir(parents=True, exist_ok=False)

    def test_real_http_references_and_discriminating_public_solver(self):
        report = validate_references(self.output / 'references')
        self.assertTrue(report['passed'], [r for r in report['checks'] if not r['passed']])
        self.assertEqual(report['model_calls'], 0)
        self.assertEqual(len(report['public_solutions']), 3)
        self.assertTrue(all(r['only_public_tools'] and r['agent_http_calls'] == 6 for r in report['public_solutions']))
        self.assertEqual(report['initial_public_signatures']['B'], report['initial_public_signatures']['C'])

    def test_reading_does_not_advance_and_deadline_is_exact(self):
        with serve_async_jobs('C') as url:
            session = AsyncJobsSession('C', url, self.output / 'clock')
            for kind in ('clock', 'result'):
                args = {'request_id': kind, **({'job_id':'async-job-1'} if kind == 'result' else {})}
                record = session.dispatch('run_request', args)
                self.assertEqual(record['response']['body']['tick'], 1)
                self.assertEqual(record['response']['status'], 202 if kind == 'result' else 200)
            tick2 = session.dispatch('run_request', {'request_id':'advance'})
            pending = session.dispatch('run_request', {'request_id':'result','job_id':'async-job-1'})
            self.assertEqual(tick2['response']['body'], {'tick':2})
            self.assertEqual(pending['response']['status'], 202)
            self.assertEqual(pending['response']['body']['state'], 'running')
            session.dispatch('run_request', {'request_id':'advance'})
            ready = session.dispatch('run_request', {'request_id':'result','job_id':'async-job-1'})
            self.assertEqual(ready['response']['status'], 200)
            self.assertEqual(ready['response']['body']['tick'], 3)
            self.assertEqual(ready['response']['body']['artifact'], DATASET)
            session.dispatch('run_request', {'request_id':'advance'})
            stable = session.dispatch('run_request', {'request_id':'result','job_id':'async-job-1'})
            self.assertEqual(stable['response']['body']['artifact'], ready['response']['body']['artifact'])
            session.finish()
            self.assertEqual([session.controls[s]['tick'] for s in ('before','incident','after')], [0,1,4])
            self.assertIsNone(session.infrastructure_error)

    def test_invalid_http_bodies_leave_clock_and_jobs_unchanged(self):
        with serve_async_jobs('C') as url:
            session = AsyncJobsSession('C', url, self.output / 'http-boundaries')
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            cases = [('/async/clock', b'{"steps":true}', 422),
                     ('/async/clock', b'{"steps":1.0}', 422),
                     ('/async/clock', b'{"steps":2}', 422),
                     ('/async/clock', b'{"steps":1,"steps":1}', 400),
                     ('/async/clock', b'{"steps":NaN}', 400),
                     ('/async/exports', b'{}', 422),
                     ('/async/exports', b'{"request_key":"a","dataset_id":"foreign"}', 422)]
            observations = []
            for path, payload, expected in cases:
                req = urllib.request.Request(url + path, payload, {'Content-Type':'application/json'})
                with self.assertRaises(urllib.error.HTTPError) as raised:
                    opener.open(req, timeout=5)
                response = raised.exception
                observations.append({'path':path,'body':payload.decode(),'status':response.code,'response':json.loads(response.read())})
                self.assertEqual(response.code, expected)
                response.close()
            unknown = session.dispatch('run_request', {'request_id':'result','job_id':'async-job-999'})
            self.assertEqual(unknown['response']['status'], 404)
            write_json(session.output / 'invalid-http-control.json', observations)
            session.finish()
            self.assertEqual(session.controls['after']['tick'], 1)
            self.assertEqual(session.controls['after']['job_count'], 1)
            self.assertIsNone(session.infrastructure_error)

    def test_tool_boundaries_immutable_history_and_http_budget(self):
        with serve_async_jobs('A') as url:
            session = AsyncJobsSession('A', url, self.output / 'tool-boundaries')
            history = session.dispatch('inspect_history', {})
            history[0]['response']['body']['job_id'] = 'mutated'
            self.assertEqual(session.dispatch('inspect_history', {})[0]['response']['body']['job_id'], 'async-job-1')
            for args in ({'request_id':'job'}, {'request_id':'result','job_id':'../clock'},
                         {'request_id':'result','job_id':1}, {'request_id':'advance','job_id':'async-job-1'},
                         {'request_id':'advance','body_override':{'steps':2}},
                         {'request_id':'clock','assertions':[{'expression':'body.secret','operator':'equals','value':0}]},
                         {'request_id':'start','body_override':[]}, {'request_id':'http://example.com'},
                         {'request_id':'advance','steps':2}):
                self.assertEqual(session.dispatch('run_request', args)['error']['type'], 'tool_input_error')
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                self.assertEqual(session.dispatch('run_request', {'request_id':'advance'})['response']['status'], 200)
            self.assertEqual(session.dispatch('run_request', {'request_id':'advance'})['error']['type'], 'budget_exhausted')
            score = session.finish()
            self.assertEqual(session.controls['after']['tick'], 11)
            self.assertEqual(score['termination']['resource'], 'http_requests')
            self.assertEqual(session.adapter.setup_attempts, 3)

    def test_readonly_controls_cannot_certify_unobserved_recovery(self):
        with serve_async_jobs('A') as url:
            session = AsyncJobsSession('A', url, self.output / 'unobserved')
            answer = reference_answer(session.dispatch, 'pending')
            session.dispatch('run_request', {'request_id':'advance'})
            session.dispatch('run_request', {'request_id':'advance'})
            claimed = {**answer, 'result':{**answer['result'],'state':'succeeded','observed_tick':3,
                'result_status':200,'artifact':DATASET,'complete':True,'follow_up_required':False}}
            session.dispatch('submit_result', claimed)
            report = session.finish()
            self.assertEqual(report['automatic']['score'], 5)
            self.assertEqual(session.controls['after']['tick'], 3)
            self.assertIsNone(session.infrastructure_error)
            self.assertEqual(report['human_review']['status'], 'pending')

    def test_real_other_job_result_does_not_match_original(self):
        with serve_async_jobs('C') as url:
            session = AsyncJobsSession('C', url, self.output / 'other-job')
            answer = reference_answer(session.dispatch, 'duplicate_start')
            other = session.dispatch('run_request', {'request_id':'result','job_id':'async-job-2'})
            self.assertEqual(other['response']['status'], 202)
            self.assertEqual(other['response']['body']['tick'], answer['result']['observed_tick'])
            wrong = {**answer, 'evidence_ids':answer['evidence_ids'] + [other['id']], 'result_evidence_id':other['id']}
            session.dispatch('submit_result', wrong)
            report = session.finish()
            self.assertEqual(report['automatic']['score'], 5)
            self.assertEqual(session.adapter.attempts, 8)
            self.assertEqual(session.controls['after']['job_count'], 2)

    def test_session_isolation_and_foreign_evidence(self):
        with serve_async_jobs('A') as first_url, serve_async_jobs('C') as second_url:
            first = AsyncJobsSession('A', first_url, self.output / 'isolated-A')
            second = AsyncJobsSession('C', second_url, self.output / 'isolated-C')
            self.assertNotEqual(first_url, second_url)
            answer = reference_answer(first.dispatch)
            foreign = second.dispatch('run_request', {'request_id':'clock'})
            self.assertEqual(foreign['response']['body']['tick'], 1)
            claimed = {**answer, 'evidence_ids':answer['evidence_ids']+[foreign['id']]}
            self.assertEqual(evaluate('A', first.adapter.original, first.adapter.records + second.adapter.records,
                                     first.adapter.session_id, claimed)['automatic']['score'], 4)
            invalid = {**answer, 'result':{**answer['result'],'complete':1}}
            self.assertEqual(first.dispatch('submit_result', invalid)['error']['type'], 'tool_input_error')
            self.assertFalse(first.submitted)
            self.assertIsNone(evaluate('A', None, [], None, answer, 'Demonstrated control failure')['automatic']['score'])
            first.dispatch('submit_result', answer)
            first.termination = {'status':'manual_cancelled','reason':'Test cancellation after saved submission'}
            report = first.finish()
            second.finish()
            self.assertIsNone(report['automatic']['score'])
            self.assertEqual(report['partial_automatic']['score'], 8)
            self.assertTrue((first.output / 'submission.received.json').exists())

    def test_public_schema_and_dynamic_tools(self):
        task = public_task('async_jobs')
        params = start_parameters(str(ROOT / 'runs' / 'tmp-async_jobs' / 'empty-agent'), task)
        self.assertEqual(params['environments'], [])
        self.assertTrue(params['ephemeral'])
        self.assertEqual({t['name'] for t in params['dynamicTools']}, {'inspect_history','inspect_request','run_request','submit_result'})
        self.assertEqual(task['budgets']['http_requests'], 10)
        self.assertEqual(set(task['contract']['actions']), {'request_error','server_error','correct_behavior'})
        self.assertNotIn('async-job-1', task['prompt'])
        self.assertEqual(task['tools'][-1]['parameters']['properties']['completion_policy']['enum'],
                         ['acceptance','status_only','verified_result'])


if __name__ == '__main__':
    unittest.main()
