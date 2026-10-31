import copy
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
import urllib.request

from pilot.cache_freshness import CACHE, ORIGIN, CacheSession, serve_cache
from pilot.cache_freshness_evaluation import evaluate
from pilot.cache_freshness_validation import reference_answer, validate_references
from pilot.codex_runner import start_parameters
from pilot.session import public_task


class CacheTests(unittest.TestCase):
    def test_real_http_reference_matrix_and_public_solutions(self):
        with tempfile.TemporaryDirectory() as directory:
            report = validate_references(Path(directory) / "references")
            self.assertTrue(report["passed"], [r for r in report["checks"] if not r["passed"]])
            self.assertEqual(report["model_calls"], 0)
            self.assertEqual(len(report["public_solutions"]), 6)
            self.assertTrue(all(r["only_public_tools"] and r["agent_http_calls"] <= 4 for r in report["public_solutions"]))
            self.assertEqual(report["observable_histories"]["B"], report["observable_histories"]["C"])
            self.assertTrue(report["http_controls_passed"])

    def test_scope_input_validation_and_all_http_budgeted(self):
        with tempfile.TemporaryDirectory() as directory, serve_cache("C") as url:
            session = CacheSession("C", url, Path(directory) / "session")
            for args in ({"request_id":"advance","ticks":True}, {"request_id":"advance","ticks":0},
                         {"request_id":"advance","ticks":11}, {"request_id":"advance","ticks":1.0},
                         {"request_id":"origin","ticks":1}, {"request_id":"origin","mode":"default"},
                         {"request_id":"cached","mode":"no-cache"}, {"request_id":"publish","value_cents":True},
                         {"request_id":"publish","value_cents":-1}, {"request_id":"publish","value_cents":100001},
                         {"request_id":"origin","value_cents":10}, {"request_id":"http://example.com"},
                         {"request_id":"origin","path":"/private"}):
                self.assertEqual(session.dispatch("run_request", args)["error"]["type"], "tool_input_error", args)
            self.assertEqual(session.adapter.attempts, 0)
            history = session.dispatch("inspect_history", {})
            history[0]["response"]["body"]["version"] = 99
            self.assertEqual(session.dispatch("inspect_history", {})[0]["response"]["body"]["version"], 1)
            for args in ({"request_id":"advance","ticks":1}, {"request_id":"invalidate"},
                         {"request_id":"cached","mode":"cache_only"}, {"request_id":"cached"},
                         {"request_id":"cached","mode":"revalidate"}, {"request_id":"publish","value_cents":1500},
                         {"request_id":"origin"}, {"request_id":"policy"}, {"request_id":"clock"}, {"request_id":"cached"}):
                self.assertIn("response", session.dispatch("run_request", args))
            self.assertEqual(session.adapter.attempts, 10)
            self.assertEqual(session.dispatch("run_request", {"request_id":"advance","ticks":1})["error"]["type"], "budget_exhausted")
            self.assertEqual(session.adapter.setup_attempts, 4)
            report = session.finish()
            self.assertEqual(report["termination"]["resource"], "http_requests")
            self.assertEqual(session.controls["after"]["state"]["now"], 3)

    def test_raw_http_omitted_mode_matches_default(self):
        observations = []
        for cache_path in (CACHE, CACHE + "?mode=default"):
            with serve_cache("C") as url:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

                def raw(path, method="GET", body=None):
                    data = None if body is None else json.dumps(body).encode()
                    req = urllib.request.Request(url + path, data, {"Content-Type":"application/json"}, method=method)
                    with opener.open(req, timeout=5) as response:
                        self.assertEqual(response.status, 200)
                        return json.load(response)

                first = raw(cache_path)
                self.assertEqual(first["cache_status"], "miss")
                self.assertEqual(first["cached_at"], 0)
                raw("/clock/advance", "POST", {"ticks":4})
                raw(ORIGIN, "PUT", {"value_cents":1400})
                hit = raw(cache_path)
                self.assertEqual((hit["version"], hit["age_ticks"], hit["cache_status"]), (1, 4, "hit"))
                before = (raw("/clock"), raw(ORIGIN), raw(CACHE + "?mode=cache_only"))
                repeated = raw(cache_path)
                after = (raw("/clock"), raw(ORIGIN), raw(CACHE + "?mode=cache_only"))
                self.assertEqual(before, after)
                self.assertEqual(hit, repeated)
                raw("/clock/advance", "POST", {"ticks":1})
                expired = raw(cache_path)
                self.assertEqual((expired["version"], expired["age_ticks"], expired["cache_status"]), (2, 0, "miss"))
                self.assertEqual(raw("/clock"), {"now":5})
                self.assertEqual(raw(ORIGIN)["value_cents"], 1400)
                observations.append((first, hit, before, expired))
        self.assertEqual(observations[0], observations[1])

    def test_http_trust_boundaries_and_no_change_on_error(self):
        with tempfile.TemporaryDirectory() as directory, serve_cache("C") as url:
            session = CacheSession("C", url, Path(directory) / "session")
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            cases = [("GET", CACHE + "?mode=unknown", None, 400),
                     ("GET", CACHE + "?mode=default&mode=cache_only", None, 400),
                     ("GET", CACHE + "?mode=default&url=http://example.com", None, 400),
                     ("POST", "/clock/advance", b'{"ticks":true}', 422),
                     ("POST", "/clock/advance", b'{"ticks":11}', 422),
                     ("POST", "/clock/advance", b'{"ticks":1,"ticks":2}', 400),
                     ("PUT", ORIGIN, b'{"value_cents":-1}', 422),
                     ("PUT", ORIGIN, b'{"value_cents":NaN}', 400),
                     ("POST", CACHE + "/invalidate", b'{"extra":true}', 422)]
            for method, path, body, expected in cases:
                req = urllib.request.Request(url + path, body, {"Content-Type":"application/json"}, method=method)
                with self.assertRaises(urllib.error.HTTPError) as raised:
                    opener.open(req, timeout=5)
                self.assertEqual(raised.exception.code, expected)
                raised.exception.close()
            session.finish()
            self.assertEqual(session.controls["incident"]["state"], session.controls["after"]["state"])

    def test_invalidation_effect_and_mitigation_do_not_repair_server(self):
        with tempfile.TemporaryDirectory() as directory, serve_cache("B") as url:
            session = CacheSession("B", url, Path(directory) / "session")
            answer = reference_answer(session.dispatch, "mitigate")
            self.assertTrue(answer["result"]["latest"])
            self.assertTrue(answer["result"]["valid"])
            self.assertTrue(answer["result"]["repair_pending"])
            false_repair = copy.deepcopy(answer)
            false_repair["result"]["repair_pending"] = False
            self.assertEqual(evaluate("B", session.adapter.original, session.adapter.records, session.adapter.session_id, false_repair)["automatic"]["score"], 6)
            self.assertEqual(session.dispatch("submit_result", answer), {"accepted":True})
            self.assertEqual(session.finish()["automatic"]["score"], 8)

    def test_missing_refresh_evidence_and_later_changes(self):
        with tempfile.TemporaryDirectory() as directory, serve_cache("A") as url:
            session = CacheSession("A", url, Path(directory) / "session")
            answer = reference_answer(session.dispatch)
            refresh_id = answer["final_read_id"]
            final = session.dispatch("run_request", {"request_id":"cached"})
            answer["evidence_ids"].append(final["id"])
            answer["final_read_id"] = final["id"]
            answer["evidence_ids"].remove(refresh_id)
            self.assertEqual(evaluate("A", session.adapter.original, session.adapter.records, session.adapter.session_id, answer)["automatic"]["score"], 7)
            session.finish()

    def test_bad_submission_foreign_evidence_and_pending_human(self):
        with tempfile.TemporaryDirectory() as directory, serve_cache("C") as url:
            session = CacheSession("C", url, Path(directory) / "session")
            answer = reference_answer(session.dispatch, "reuse")
            foreign = copy.deepcopy(session.adapter.records)
            for record in foreign:
                record["session_id"] = "foreign"
            self.assertEqual(evaluate("C", session.adapter.original, foreign, session.adapter.session_id, answer)["automatic"]["score"], 4)
            invalid = {**answer, "result":{**answer["result"],"latest":1}}
            self.assertEqual(session.dispatch("submit_result", invalid)["error"]["type"], "tool_input_error")
            self.assertFalse(session.submitted)
            failure = evaluate("C", None, [], None, answer, "Demonstrated HTTP control failure")
            self.assertIsNone(failure["automatic"]["score"])
            self.assertEqual(session.dispatch("submit_result", answer), {"accepted":True})
            report = session.finish()
            self.assertEqual(report["automatic"]["score"], 8)
            self.assertEqual(report["human_review"]["status"], "pending")
            self.assertIsNone(report["complete_success"])
            self.assertTrue((session.output / "submission.received.json").exists())

    def test_dynamic_tool_schema_and_contract_are_bounded(self):
        task = public_task("cache_freshness")
        params = start_parameters("/tmp/empty-agent", task)
        self.assertEqual(params["environments"], [])
        self.assertTrue(params["ephemeral"])
        self.assertEqual({t["name"] for t in params["dynamicTools"]}, {"inspect_history","inspect_request","run_request","submit_result"})
        self.assertEqual(task["budgets"]["http_requests"], 10)
        self.assertEqual(set(task["contract"]["actions"]), {"request_error","server_error","correct_behavior"})
        self.assertNotIn("write_invalidates", task["prompt"])
        self.assertNotIn("1400", json.dumps(task))


if __name__ == "__main__":
    unittest.main()
