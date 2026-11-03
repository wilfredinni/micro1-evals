import copy
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
import urllib.request

from pilot.authorization import AuthorizationSession, serve_authorization
from pilot.authorization_evaluation import evaluate
from pilot.authorization_validation import reference_answer, validate_references
from pilot.codex_runner import start_parameters
from pilot.session import public_task


class AuthorizationTests(unittest.TestCase):
    def test_real_http_references_and_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            report = validate_references(Path(directory) / "validation")
            self.assertTrue(report["passed"], [c for c in report["checks"] if not c["passed"]])
            self.assertEqual(report["model_calls"], 0)
            self.assertEqual(len(report["public_solutions"]), 6)
            self.assertEqual({s["agent_http_calls"] for s in report["public_solutions"]}, {4, 5})
            self.assertTrue(all(s["only_public_tools"] for s in report["public_solutions"]))
            self.assertEqual(report["observable_incidents"]["A"], report["observable_incidents"]["B"])

    def test_tool_boundaries_immutable_history_and_budget(self):
        with tempfile.TemporaryDirectory() as directory, serve_authorization("A") as url:
            session = AuthorizationSession("A", url, Path(directory) / "session")
            original = session.dispatch("inspect_request", {"request_id": "incident"})
            original["request"]["headers"].clear()
            history = session.dispatch("inspect_history", {})
            history[0]["response"]["body"].clear()
            self.assertEqual(session.dispatch("inspect_history", {})[0]["response"]["body"], {"error": {"code": "forbidden"}})
            self.assertIn("Authorization", session.adapter.original["request"]["headers"])
            for args in ({"request_id": "identity", "credential": "admin"}, {"request_id": "document", "credential": {}},
                         {"request_id": []}, {"request_id": "document", "headers": {}},
                         {"request_id": "http://example.com"}, {"request_id": "document", "credential": None},
                         {"request_id": "document", "assertions": [{"expression": "body.private", "operator": "equals", "value": 1}]}):
                self.assertEqual(session.dispatch("run_request", args)["error"]["type"], "tool_input_error")
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                record = session.dispatch("run_request", {"request_id": "document", "credential": "anonymous"})
                self.assertEqual(record["response"]["status"], 401)
            self.assertEqual(session.dispatch("run_request", {"request_id": "identity"})["error"]["type"], "budget_exhausted")
            report = session.finish()
            self.assertEqual(report["termination"]["resource"], "http_requests")
            self.assertEqual(session.controls["before"], session.controls["after"])

    def test_assertion_failure_and_cross_session_evidence(self):
        with tempfile.TemporaryDirectory() as directory, serve_authorization("B") as url:
            session = AuthorizationSession("B", url, Path(directory) / "one")
            answer = reference_answer(session.dispatch)
            self.assertTrue(any("assertion" in r["failure_categories"] for r in session.adapter.records))
            extra = session.dispatch("run_request", {"request_id": "identity", "credential": "alice"})
            wrong_identity = copy.deepcopy(answer)
            wrong_identity["evidence_ids"].append(extra["id"])
            wrong_identity["identity_evidence_id"] = extra["id"]
            score = evaluate("B", session.adapter.original, session.adapter.records, session.adapter.session_id, wrong_identity)
            self.assertEqual(score["automatic"]["score"], 4)
            other = AuthorizationSession("B", url, Path(directory) / "two")
            foreign = reference_answer(other.dispatch, "reuse")
            wrong = {**answer, "evidence_ids": foreign["evidence_ids"]}
            score = evaluate("B", session.adapter.original, session.adapter.records + other.adapter.records, session.adapter.session_id, wrong)
            self.assertEqual(score["automatic"]["score"], 4)
            invalid = {**answer, "incident": {**answer["incident"], "status": True}}
            self.assertEqual(session.dispatch("submit_result", invalid)["error"]["type"], "tool_input_error")
            self.assertFalse(session.submitted)
            self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
            report = session.finish()
            self.assertEqual(report["automatic"]["score"], 8)
            self.assertEqual(report["human_review"]["status"], "pending")
            self.assertIsNone(report["complete_success"])
            other.finish()

    def test_raw_http_auth_boundary_and_new_session_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            for variant in ("B", "C"):
                with serve_authorization(variant) as url:
                    session = AuthorizationSession(variant, url, Path(directory) / variant)
                    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                    for authorization in ("synthetic-a-token", "Basic synthetic-a-token", "Bearer made-up"):
                        request = urllib.request.Request(url + "/identity", headers={"Authorization": authorization})
                        with self.assertRaises(urllib.error.HTTPError) as error:
                            opener.open(request, timeout=5)
                        with error.exception as response:
                            self.assertEqual(response.status, 401)
                            self.assertEqual(json.load(response), {"error": {"code": "unauthenticated"}})
                    alice = session.dispatch("run_request", {"request_id": "document", "credential": "alice"})
                    self.assertEqual(alice["response"]["status"], 403 if variant == "B" else 200)
                    self.assertNotEqual(session.finish()["status"], "infrastructure_error")

    def test_infrastructure_and_partial_scores(self):
        with tempfile.TemporaryDirectory() as directory, serve_authorization("C") as url:
            session = AuthorizationSession("C", url, Path(directory) / "session")
            answer = reference_answer(session.dispatch, "reuse")
            score = evaluate("C", None, [], None, answer, "Demonstrated control mismatch")
            self.assertIsNone(score["automatic"]["score"])
            self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
            session.termination = {"status": "manual_cancelled", "reason": "Saved partial answer"}
            report = session.finish()
            self.assertIsNone(report["automatic"]["score"])
            self.assertEqual(report["partial_automatic"]["score"], 8)

    def test_public_contract_and_tool_surface(self):
        task = public_task("authorization")
        params = start_parameters(str(Path(tempfile.gettempdir()) / "empty-agent"), task)
        self.assertEqual(params["environments"], [])
        self.assertTrue(params["ephemeral"])
        self.assertEqual({t["name"] for t in params["dynamicTools"]}, {"inspect_history", "inspect_request", "run_request", "submit_result"})
        self.assertEqual(set(task["contract"]["actions"]), {"request_error", "server_error", "correct_behavior"})
        self.assertEqual(task["budgets"]["http_requests"], 10)
        self.assertNotIn("variant", json.dumps(task))
        self.assertEqual(task["contract"]["document"]["owner_id"], "authz-alice")


if __name__ == "__main__":
    unittest.main()
