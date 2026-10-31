import copy
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import urllib.error
import urllib.request

from pilot.codex_runner import start_parameters
from pilot.pagination import CURSORS, DATA, PaginationSession, serve_pages
from pilot.pagination_evaluation import evaluate
from pilot.pagination_validation import reference_answer, validate_references
from pilot.session import public_task


class PaginationTests(unittest.TestCase):
    def test_real_http_references_and_public_budget_solutions(self):
        with tempfile.TemporaryDirectory() as directory:
            report = validate_references(Path(directory) / "references")
            self.assertTrue(report["passed"], [r for r in report["checks"] if not r["passed"]])
            self.assertEqual(report["model_calls"], 0)
            self.assertEqual(len(report["public_solutions"]), 6)
            self.assertTrue(all(r["only_public_tools"] and r["agent_http_calls"] <= 4 for r in report["public_solutions"]))
            self.assertEqual(len(report["observable_incidents"]), 3)

    def test_tied_boundaries_and_opaque_tokens_over_http(self):
        self.assertEqual(DATA[2]["created_at"], DATA[3]["created_at"])
        self.assertEqual(DATA[5]["created_at"], DATA[6]["created_at"])
        with tempfile.TemporaryDirectory() as directory, serve_pages("C") as url:
            session = PaginationSession("C", url, Path(directory) / "session")
            answer = reference_answer(session.dispatch)
            records = session.adapter.records
            pages = [r for r in records if r["id"] in answer["page_evidence_ids"]]
            tokens = [parse_qs(urlsplit(r["request"]["path"]).query).get("cursor", [None])[0] for r in pages]
            self.assertEqual(tokens, list(CURSORS))
            self.assertEqual(answer["result"]["ids"], [r["id"] for r in DATA])
            self.assertEqual(answer["result"]["duplicate_ids"], [])
            self.assertIn("%2B%2F%3D", pages[1]["request"]["path"])
            self.assertIn("%25%3A", pages[2]["request"]["path"])
            session.finish()

    def test_invalid_queries_real_400_and_stable_snapshot(self):
        with tempfile.TemporaryDirectory() as directory, serve_pages("C") as url:
            session = PaginationSession("C", url, Path(directory) / "session")
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for query in ("limit=30", "limit=3&cursor=unknown", "limit=3&cursor=", "limit=3&limit=3", "limit=3&after=timestamp"):
                with self.assertRaises(urllib.error.HTTPError) as exc:
                    opener.open(url + "/events?" + query, timeout=5)
                self.assertEqual(exc.exception.code, 400)
                exc.exception.close()
            score = session.finish()
            self.assertEqual(session.controls["before"], session.controls["after"])
            self.assertNotEqual(score["status"], "infrastructure_error")

    def test_tool_boundaries_history_immutable_and_http_budget(self):
        with tempfile.TemporaryDirectory() as directory, serve_pages("A") as url:
            session = PaginationSession("A", url, Path(directory) / "session")
            history = session.dispatch("inspect_history", {})
            history[0]["response"]["body"]["items"].clear()
            self.assertEqual(len(session.dispatch("inspect_history", {})[0]["response"]["body"]["items"]), 3)
            for args in ({"request_id":"page","cursor":1}, {"request_id":"page","cursor":{}},
                         {"request_id":"page","cursor":""}, {"request_id":"page","cursor":"bad\nvalue"},
                         {"request_id":"catalog","cursor":"x"}, {"request_id":"page","limit":30},
                         {"request_id":"http://example.com"}):
                self.assertEqual(session.dispatch("run_request", args)["error"]["type"], "tool_input_error")
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                self.assertEqual(session.dispatch("run_request", {"request_id":"catalog"})["response"]["status"], 200)
            self.assertEqual(session.dispatch("run_request", {"request_id":"catalog"})["error"]["type"], "budget_exhausted")
            self.assertEqual(session.adapter.setup_attempts, 3)
            self.assertEqual(session.finish()["termination"]["resource"], "http_requests")

    def test_foreign_evidence_partial_submission_and_infrastructure(self):
        with tempfile.TemporaryDirectory() as directory, serve_pages("B") as url:
            session = PaginationSession("B", url, Path(directory) / "session")
            answer = reference_answer(session.dispatch, "reuse")
            foreign = copy.deepcopy(session.adapter.records)
            for record in foreign:
                record["session_id"] = "foreign"
            score = evaluate("B", session.adapter.original, foreign, session.adapter.session_id, answer)
            self.assertEqual(score["automatic"]["score"], 4)
            invalid = {**answer, "result": {**answer["result"], "complete": 1}}
            self.assertEqual(session.dispatch("submit_result", invalid)["error"]["type"], "tool_input_error")
            self.assertFalse(session.submitted)
            score = evaluate("B", session.adapter.original, [], session.adapter.session_id, answer, "Demonstrated HTTP control failure")
            self.assertIsNone(score["automatic"]["score"])
            self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
            session.termination = {"status":"manual_cancelled", "reason":"Test cancellation after saved answer"}
            report = session.finish()
            self.assertIsNone(report["automatic"]["score"])
            self.assertEqual(report["partial_automatic"]["score"], 8)
            self.assertTrue((session.output / "submission.received.json").exists())

    def test_public_contract_and_isolated_tool_surface(self):
        task = public_task("pagination")
        params = start_parameters("/tmp/empty-agent", task)
        self.assertEqual(params["environments"], [])
        self.assertTrue(params["ephemeral"])
        self.assertEqual({t["name"] for t in params["dynamicTools"]}, {"inspect_history", "inspect_request", "run_request", "submit_result"})
        self.assertEqual(task["contract"]["page_endpoint"]["limit"], 3)
        self.assertEqual(set(task["contract"]["actions"]), {"request_error", "server_error", "correct_behavior"})
        self.assertNotIn("ev-", task["prompt"])


if __name__ == "__main__":
    unittest.main()
