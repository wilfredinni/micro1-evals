import copy
import json
from pathlib import Path
import tempfile
import unittest

from pilot.live_pagination import LivePaginationSession, serve_live_pagination
from pilot.live_pagination_evaluation import evaluate
from pilot.live_pagination_reference import solve_report
from pilot.live_pagination_validation import validate_references
from pilot.session import public_task


class LivePaginationTests(unittest.TestCase):
    def test_real_http_references(self):
        with tempfile.TemporaryDirectory() as directory:
            result = validate_references(Path(directory) / "validation")
            self.assertTrue(result["passed"], [c for c in result["checks"] if not c["passed"]])
            self.assertEqual(result["model_calls"], 0)
            self.assertEqual(len(result["public_solutions"]), 6)

    def test_tool_boundary_budget_and_nonmutating_reduction(self):
        with tempfile.TemporaryDirectory() as directory, serve_live_pagination("B") as url:
            session = LivePaginationSession("B", url, Path(directory) / "session")
            self.assertIsNone(session.infrastructure_error)
            first = session.adapter.history[0]["id"]
            before = copy.deepcopy(session.adapter.records)
            summary = session.dispatch("summarize_pages", {"evidence_ids": [first, first]})
            self.assertEqual(summary["row_count"], 6)
            self.assertEqual(summary["unique_count"], 3)
            self.assertEqual(session.adapter.records, before)
            self.assertEqual(session.adapter.attempts, 0)
            for tool, args in (
                ("summarize_pages", {"evidence_ids": ["foreign"]}),
                ("summarize_pages", {"evidence_ids": [session.adapter.history[1]["id"]]}),
                ("run_request", {"request_id": "https://example.com"}),
                ("run_request", {"request_id": "snapshot_page", "snapshot_id": "../private"}),
                ("run_request", {"request_id": "snapshot_page", "snapshot_id": "export-001", "cursor": ""}),
                ("run_request", {"request_id": "manifest", "snapshot_id": "export-001", "cursor": "x"}),
                ("run_request", {"request_id": "changes", "after_revision": True, "through_revision": 2}),
                ("run_request", {"request_id": "advance", "after_revision": 1}),
                ("run_request", {"request_id": "advance", "ticks": 1}),
            ):
                self.assertEqual(session.dispatch(tool, args)["error"]["type"], "tool_input_error")
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                response = session.dispatch("run_request", {"request_id": "advance"})
                self.assertEqual(response["response"]["body"]["change_count"], 0)
            self.assertEqual(session.adapter.attempts, 10)
            self.assertEqual(session.adapter.setup_attempts, 3)
            self.assertEqual(session.dispatch("run_request", {"request_id": "live_page"})["error"]["type"], "budget_exhausted")
            self.assertEqual(session.finish()["termination"]["resource"], "http_requests")

    def test_independent_client_and_server_codes_and_pending_report(self):
        with tempfile.TemporaryDirectory() as directory, serve_live_pagination("A") as url:
            session = LivePaginationSession("A", url, Path(directory) / "session")
            answer = solve_report(session.dispatch, session.task)
            repeated = session.dispatch("run_request", {"request_id": "snapshot_page", "snapshot_id": answer["incident"]["snapshot_id"]})
            original = copy.deepcopy(session.adapter.original)
            original["page_evidence_ids"].append(repeated["id"])
            original["exported_ids"] *= 2
            both = copy.deepcopy(answer)
            both["diagnosis"].append("client_cursor_misuse")
            both["evidence_ids"].append(repeated["id"])
            score = evaluate("A", original, session.adapter.records, session.adapter.session_id, both)
            self.assertEqual(score["automatic"]["score"], 8, score)
            self.assertFalse(both["result"]["complete"])
            self.assertTrue(both["result"]["repair_pending"])
            missing_cause = evaluate("A", original, session.adapter.records, session.adapter.session_id, answer)
            self.assertLess(missing_cause["automatic"]["score"], 8)
            invalid = {**answer, "result": {**answer["result"], "complete": 1}}
            self.assertEqual(session.dispatch("submit_result", invalid)["error"]["type"], "tool_input_error")
            self.assertFalse(session.submitted)
            self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
            session.termination = {"status": "manual_cancelled", "reason": "Controlled interruption"}
            report = session.finish()
            self.assertIsNone(report["automatic"]["score"])
            self.assertEqual(report["partial_automatic"]["score"], 8)
            self.assertIsNone(report["human_review"]["score"])
            infra = evaluate("A", original, [], session.adapter.session_id, both, "Demonstrated control failure")
            self.assertIsNone(infra["automatic"]["score"])

    def test_public_contract_and_server_isolation(self):
        task = public_task("live_pagination")
        self.assertEqual(task["budgets"]["http_requests"], 10)
        self.assertEqual({t["name"] for t in task["tools"]}, {"inspect_history", "inspect_request", "run_request", "summarize_pages", "submit_result"})
        self.assertNotIn("variant", json.dumps(task))
        with tempfile.TemporaryDirectory() as directory, serve_live_pagination("A") as left, serve_live_pagination("B") as right:
            self.assertNotEqual(left, right)
            a = LivePaginationSession("A", left, Path(directory) / "a")
            b = LivePaginationSession("B", right, Path(directory) / "b")
            self.assertEqual(a.adapter.history[0]["response"]["body"]["items"], b.adapter.history[0]["response"]["body"]["items"])
            self.assertEqual(a.adapter.history[1]["response"]["body"]["tick"], 1)
            self.assertEqual(b.adapter.history[1]["response"]["body"]["tick"], 1)
            a.finish()
            b.finish()


if __name__ == "__main__":
    unittest.main()
