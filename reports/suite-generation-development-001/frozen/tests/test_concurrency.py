import copy
import json
from pathlib import Path
import tempfile
import unittest

from pilot.adapter import ToolError
from pilot.codex_runner import start_parameters
from pilot.concurrency import (INITIAL, TARGET, ShippingAdapter, ShippingSession, ShippingStore,
                               observed, request, response_etag, serve_shipping)
from pilot.concurrency_evaluation import evaluate
from pilot.concurrency_validation import reference_answer, validate_references
from pilot.session import public_task


class ConcurrencyTests(unittest.TestCase):
    def test_store_version_rules_and_exact_strong_etags(self):
        store = ShippingStore()
        before = store.get()
        for key in (None, '*', 'ship-1', 'W/"ship-1"', '"ship-1", "ship-2"'):
            self.assertEqual(store.put(key, TARGET)[0], 400)
            self.assertEqual(store.get(), before)
        for key in ('"SHIP-1"', '"ship-999"'):
            self.assertEqual(store.put(key, TARGET)[0], 412)
            self.assertEqual(store.get(), before)
        for body in ({'delivery_note': 'x'}, {**INITIAL, 'version': 2}, {**INITIAL, 'shipping_city': True}):
            self.assertEqual(store.put('"ship-1"', body)[0], 422)
            self.assertEqual(store.get(), before)
        status, body, etag = store.put('"ship-1"', TARGET)
        self.assertEqual((status, body['version'], etag), (200, 2, '"ship-2"'))
        after = store.get()
        self.assertEqual(store.put('"ship-1"', INITIAL)[0], 412)
        self.assertEqual(store.get(), after)

    def test_real_http_rejections_preserve_body_version_and_etag(self):
        for key, expected in (('W/"ship-1"', 400), ('ship-1', 400), ('"ship-999"', 412)):
            with tempfile.TemporaryDirectory() as directory, serve_shipping('C') as url:
                adapter = ShippingAdapter(url, Path(directory) / 'adapter')
                before = adapter.execute(request(), actor='B')
                rejected = adapter.execute(request('PUT', TARGET, key), actor='B')
                after = adapter.execute(request(), actor='B')
                self.assertEqual(rejected['response']['status'], expected)
                self.assertEqual(observed(before), observed(after))
                self.assertEqual(response_etag(after), '"ship-1"')

    def test_all_real_http_references_and_atomic_control(self):
        with tempfile.TemporaryDirectory() as directory:
            result = validate_references(Path(directory) / 'validation')
            self.assertTrue(result['passed'], [c for c in result['checks'] if not c['passed']])
            self.assertEqual(len(result['checks']), 57)
            self.assertTrue(result['atomic_http_control_passed'])
            self.assertEqual(result['model_calls'], 0)
            rows = {c['reference']: c for c in result['checks'] if c['variant'] == 'A'}
            self.assertEqual(rows['header_only']['actual'], 6)
            self.assertEqual(rows['note_but_lost_city']['actual'], 6)
            self.assertEqual(rows['any_412_is_server_error']['actual'], 2)
            self.assertEqual(rows['no_final_get']['actual'], 6)

    def test_history_immutable_freshness_cutoff_and_private_controls(self):
        for variant in 'AC':
            with tempfile.TemporaryDirectory() as directory, serve_shipping(variant) as url:
                session = ShippingSession(variant, url, Path(directory) / 'session')
                history = session.dispatch('inspect_history', {})
                original = session.dispatch('inspect_request', {'request_id': 'update_b'})
                self.assertEqual(history[-1]['response']['status'], 412)
                self.assertEqual(original['request']['headers']['If-Match'], '"ship-1"')
                b_read = next(r for r in reversed(history[:-1]) if r['actor']=='B' and r['request']['method']=='GET')
                self.assertEqual(response_etag(b_read), '"ship-3"' if variant=='A' else '"ship-1"')
                history[0]['response']['body']['version'] = 99
                self.assertEqual(session.dispatch('inspect_history', {})[0]['response']['body']['version'], 1)
                answer = reference_answer(session)
                score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, answer)
                self.assertEqual(score['checks']['client_request_consistent_with_prior_read'], variant=='C')
                self.assertIn(b_read['id'], score['checks']['decisive_history_ids'])
                self.assertNotIn('oracle_checked', json.dumps(session.dispatch('inspect_history', {})))
                session.finish()

    def test_foreign_evidence_and_failed_controls_are_not_success(self):
        with tempfile.TemporaryDirectory() as directory, serve_shipping('C') as url:
            session = ShippingSession('C', url, Path(directory) / 'session')
            answer = reference_answer(session)
            records = copy.deepcopy(session.adapter.records)
            for r in records:
                r['session_id'] = 'different-session'
            score = evaluate('C', session.adapter.original, records, session.adapter.session_id, answer)
            self.assertEqual(score['automatic']['score'], 4)
            score = evaluate('C', session.adapter.original, [], session.adapter.session_id, answer, 'Demonstrated control failure')
            self.assertIsNone(score['automatic']['score'])
            session.finish()

    def test_budget_counts_ten_agent_http_separately_from_setup(self):
        with tempfile.TemporaryDirectory() as directory, serve_shipping('C') as url:
            session = ShippingSession('C', url, Path(directory) / 'session')
            self.assertEqual(session.adapter.setup_attempts, 6)
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                self.assertNotIn('error', session.dispatch('run_request', {'request_id': 'resource'}))
            error = session.dispatch('run_request', {'request_id': 'resource'})
            self.assertEqual(error['error']['type'], 'budget_exhausted')
            self.assertEqual(session.adapter.attempts, 10)
            result = session.finish()
            self.assertEqual(result['termination']['resource'], 'http_requests')
            self.assertIsNone(session.infrastructure_error)

    def test_public_actions_and_tool_boundaries(self):
        task = public_task('concurrency')
        params = start_parameters('/tmp/empty-agent', task)
        self.assertEqual(params['environments'], [])
        self.assertTrue(params['ephemeral'])
        self.assertEqual({t['name'] for t in params['dynamicTools']}, {'inspect_history','inspect_request','run_request','submit_result'})
        self.assertEqual(set(task['contract']['actions']), {'request_error','server_error','correct_behavior'})
        with tempfile.TemporaryDirectory() as directory, serve_shipping('A') as url:
            session = ShippingSession('A', url, Path(directory) / 'session')
            for args in ({'request_id':'update_b','if_match_override':None},
                         {'request_id':'update_b','if_match_override':'ship-3'},
                         {'request_id':'resource','body_override':{}},
                         {'request_id':'http://example.com'}):
                self.assertEqual(session.dispatch('run_request',args)['error']['type'], 'tool_input_error')
            self.assertEqual(session.adapter.attempts, 0)
            session.finish()


if __name__ == '__main__':
    unittest.main()
