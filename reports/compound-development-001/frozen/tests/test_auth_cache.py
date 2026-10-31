import ast
import copy
import inspect
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
import urllib.request

from pilot.adapter import InfrastructureError
from pilot.auth_cache import (AuthCacheSession, CACHE, ORIGIN, TOKENS, check_journal,
                              serve_auth_cache)
from pilot.auth_cache_evaluation import evaluate
from pilot.auth_cache_reference import reference_answer
from pilot.auth_cache_validation import validate_references
from pilot.codex_runner import start_parameters
from pilot.session import public_task


class AuthCacheTests(unittest.TestCase):
    def test_real_http_references_and_independent_causes(self):
        with tempfile.TemporaryDirectory() as directory:
            report = validate_references(Path(directory) / "validation")
            self.assertTrue(report["passed"], [c for c in report["checks"] if not c["passed"]])
            self.assertEqual(report["model_calls"], 0)
            self.assertEqual(len(report["public_solutions"]), 4)
            self.assertEqual({s["agent_http_calls"] for s in report["public_solutions"]}, {5, 8})
            self.assertTrue(all(s["under_provisional_120_seconds"] for s in report["public_solutions"]))
            self.assertEqual(report["observable_histories"]["A"], report["observable_histories"]["B"])

    def test_tool_boundary_immutable_history_assertions_and_budget(self):
        with tempfile.TemporaryDirectory() as directory, serve_auth_cache("A") as url:
            session = AuthCacheSession("A", url, Path(directory) / "session")
            history = session.dispatch("inspect_history", {})
            history[-1]["response"]["body"].clear()
            original = session.dispatch("inspect_request", {"request_id": "display"})
            original["request"]["headers"].clear()
            self.assertIn("document", session.dispatch("inspect_history", {})[-1]["response"]["body"])
            self.assertIn("Authorization", session.adapter.original["request"]["headers"])
            invalid = [{"request_id": []}, {"request_id": "cached", "credential": {}},
                       {"request_id": "cached", "credential": "admin"}, {"request_id": "cached", "mode": []},
                       {"request_id": "identity", "mode": "default"}, {"request_id": "origin", "ticks": 1},
                       {"request_id": "advance", "ticks": True}, {"request_id": "advance", "ticks": 11},
                       {"request_id": "publish", "content": {}}, {"request_id": "publish", "content": ""},
                       {"request_id": "cached", "content": "hidden write"}, {"request_id": "http://example.com"},
                       {"request_id": "cached", "headers": {}},
                       {"request_id": "cached", "assertions": [{"expression": "body.private", "operator": "equals", "value": 1}]}]
            for arguments in invalid:
                with self.subTest(arguments=arguments):
                    self.assertEqual(session.dispatch("run_request", arguments)["error"]["type"], "tool_input_error")
            self.assertEqual(session.adapter.attempts, 0)
            leaked = session.dispatch("run_request", {"request_id": "cached", "credential": "bob",
                "assertions": [{"expression": "status", "operator": "equals", "value": 403}]})
            self.assertEqual(leaked["response"]["status"], 200)
            self.assertIn("assertion", leaked["failure_categories"])
            for _ in range(9):
                record = session.dispatch("run_request", {"request_id": "origin", "credential": "anonymous"})
                self.assertEqual(record["response"]["status"], 401)
            self.assertEqual(session.dispatch("run_request", {"request_id": "clock"})["error"]["type"], "budget_exhausted")
            self.assertEqual(session.finish()["termination"]["resource"], "http_requests")
            self.assertTrue(session.controls["after"]["oracle_checked"])

    def test_equivalent_alias_modes_order_and_current_age(self):
        with tempfile.TemporaryDirectory() as directory:
            for variant in "AB":
                with self.subTest(variant=variant), serve_auth_cache(variant) as url:
                    session = AuthCacheSession(variant, url, Path(directory) / variant)
                    answer = reference_answer(session.dispatch, copy.deepcopy(session.task))
                    direct = session.dispatch("run_request", {"request_id": "origin", "credential": "incident"})
                    selected = 1 if variant == "A" else 0
                    answer["checks"][selected].update(evidence_id=direct["id"], credential="incident")
                    answer["evidence_ids"].append(direct["id"])
                    view = session.dispatch("run_request", {"request_id": "cached", "credential": "alice", "mode": "cache_only"})
                    answer["evidence_ids"].append(view["id"])
                    answer["final_read_id"] = view["id"]
                    answer["result"].update(credential="alice", user_id="ac-alice")
                    advance = session.dispatch("run_request", {"request_id": "advance", "ticks": 1})
                    answer["evidence_ids"].append(advance["id"])
                    answer["result"]["age_ticks"] = 3
                    answer["checks"].reverse()
                    answer["evidence_ids"].reverse()
                    self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
                    report = session.finish()
                    self.assertEqual(report["automatic"]["score"], 8, report)
                    self.assertIsNone(report["complete_success"])
                    self.assertEqual(report["human_review"]["status"], "pending")

    def test_denial_must_exercise_stored_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            for variant in "AB":
                with self.subTest(variant=variant), serve_auth_cache(variant) as url:
                    session = AuthCacheSession(variant, url, Path(directory) / variant)
                    answer = reference_answer(session.dispatch, session.task)
                    for mode, expected in (("revalidate", 5), ("default", 5), ("cache_only", 7)):
                        if mode == "default":
                            advance = session.dispatch("run_request", {"request_id": "advance", "ticks": 3})
                            answer["evidence_ids"].append(advance["id"])
                        observed = session.dispatch("run_request", {"request_id": "cached", "credential": "bob", "mode": mode})
                        answer["evidence_ids"].append(observed["id"])
                        answer["checks"][2] = {"evidence_id": observed["id"], "credential": "bob", "route": "cached",
                            "status": observed["response"]["status"], "document_returned": "document" in observed["response"]["body"]}
                        score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, answer)
                        self.assertEqual(score["automatic"]["score"], expected, score)
                    view = session.dispatch("run_request", {"request_id": "cached", "credential": "alice"})
                    answer["evidence_ids"].append(view["id"])
                    answer["final_read_id"] = view["id"]
                    answer["result"].update(credential="alice", user_id="ac-alice", version=2, age_ticks=0, latest=True)
                    self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
                    self.assertEqual(session.finish()["automatic"]["score"], 8)
                    self.assertEqual(session.adapter.attempts, 10)

    def test_http_errors_reset_and_control_detection(self):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def send(url, path, headers=None, body=None, method="GET"):
            req = urllib.request.Request(url + path, headers=headers or {}, data=body, method=method)
            try:
                response = opener.open(req, timeout=5)
            except urllib.error.HTTPError as exc:
                response = exc
            with response:
                return response.status, json.load(response)

        for variant in "AB":
            with serve_auth_cache(variant) as url:
                owner = {"Authorization": "Bearer " + TOKENS["alice"]}
                self.assertEqual(send(url, CACHE + "?mode=cache_only", owner)[0], 404)
                self.assertEqual(send(url, ORIGIN, owner)[1]["document"]["version"], 1)
                for header in ("invalid", "Basic " + TOKENS["alice"], "Bearer unknown"):
                    self.assertEqual(send(url, ORIGIN, {"Authorization": header})[0], 401)
                for credential in ("bob", "eve"):
                    self.assertEqual(send(url, ORIGIN, {"Authorization": "Bearer " + TOKENS[credential]})[0], 403)
                self.assertEqual(send(url, CACHE + "?mode=default&mode=cache_only", owner)[0], 400)
                json_headers = {**owner, "Content-Type": "application/json"}
                for body in (b'{"ticks":true}', b'{"ticks":11}', b'{"ticks":0}'):
                    self.assertEqual(send(url, "/clock/advance", json_headers, body, "POST")[0], 422)
                self.assertEqual(send(url, "/clock/advance", json_headers, b'{"ticks":1,"ticks":2}', "POST")[0], 400)
                self.assertEqual(send(url, ORIGIN, owner, b'{"content":"synthetic"}', "PUT")[0], 415)
                self.assertEqual(send(url, ORIGIN, json_headers, b'{"content":true}', "PUT")[0], 422)
        with tempfile.TemporaryDirectory() as directory, serve_auth_cache("A") as url:
            session = AuthCacheSession("A", url, Path(directory) / "session")
            altered = copy.deepcopy(session.adapter.records)
            altered[-1]["response"]["body"]["partition"]["user_id"] = "invented"
            with self.assertRaises(InfrastructureError):
                check_journal(altered, "A")
            response = send(url, ORIGIN, {"Authorization": "Bearer " + TOKENS["alice"], "Content-Type": "application/json"}, b'{"content":"SYNTHETIC unjournaled change"}', "PUT")
            self.assertEqual(response[0], 200)
            report = session.finish()
            self.assertEqual(report["status"], "infrastructure_error")
            self.assertIsNone(report["automatic"]["score"])

    def test_actual_foreign_ids_and_partial_scores(self):
        with tempfile.TemporaryDirectory() as directory, serve_auth_cache("A") as first_url, serve_auth_cache("B") as second_url:
            first = AuthCacheSession("A", first_url, Path(directory) / "first")
            second = AuthCacheSession("B", second_url, Path(directory) / "second")
            answer = reference_answer(first.dispatch, first.task)
            other = reference_answer(second.dispatch, second.task)
            foreign = {**answer, "evidence_ids": other["evidence_ids"]}
            report = evaluate("A", first.adapter.original, first.adapter.records + second.adapter.records, first.adapter.session_id, foreign)
            self.assertEqual(report["automatic"]["score"], 4)
            invalid = {**answer, "result": {**answer["result"], "version": True}}
            self.assertEqual(first.dispatch("submit_result", invalid)["error"]["type"], "tool_input_error")
            self.assertFalse(first.submitted)
            self.assertEqual(first.dispatch("submit_result", answer), {"accepted": True})
            first.termination = {"status": "manual_cancelled", "reason": "Saved partial answer"}
            report = first.finish()
            self.assertIsNone(report["automatic"]["score"])
            self.assertEqual(report["partial_automatic"]["score"], 8)
            second.finish()

    def test_public_only_reference_and_tool_surface(self):
        packet = public_task("auth_cache")
        params = start_parameters(str(Path(tempfile.gettempdir()) / "empty-agent"), packet)
        self.assertEqual(params["environments"], [])
        self.assertTrue(params["ephemeral"])
        self.assertEqual({t["name"] for t in params["dynamicTools"]}, {"inspect_history", "inspect_request", "run_request", "submit_result"})
        self.assertEqual(packet["budgets"]["http_requests"], 10)
        source = inspect.getsource(inspect.getmodule(reference_answer))
        self.assertFalse(any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(ast.parse(source))))
        self.assertEqual(list(inspect.signature(reference_answer).parameters), ["tool", "packet"])
        self.assertNotIn("variant", source)
        self.assertNotIn("variant", json.dumps(packet))
        self.assertEqual(packet["tools"][-1]["parameters"]["properties"]["diagnosis"]["type"], "array")


if __name__ == "__main__":
    unittest.main()
