import copy
import json
from pathlib import Path
import tempfile
import unittest

from pilot.adapter import ToolError
from pilot.codex_runner import start_parameters
from pilot.idempotency import BODY, FIRST_KEY, OrderStore, OrdersSession, evaluate, serve_orders
from pilot.idempotency_validation import reference_answer, validate_references
from pilot.session import public_task


class IdempotencyTests(unittest.TestCase):
    def test_contract_key_body_and_conflict(self):
        store = OrderStore()
        status, first = store.create("key", BODY)
        self.assertEqual(status, 201)
        status, repeat = store.create("key", dict(reversed(list(BODY.items()))))
        self.assertEqual(status, 200)
        self.assertEqual(repeat["order"], first["order"])
        self.assertTrue(repeat["replayed"])
        self.assertEqual(store.create("key", {**BODY, "quantity": 2})[0], 409)
        self.assertEqual(store.snapshot()["count"], 1)
        self.assertEqual(store.create("different", BODY)[0], 201)
        self.assertEqual(store.snapshot()["count"], 2)
        for body in ({**BODY, "quantity": True}, {**BODY, "quantity": 1.0}, {**BODY, "extra": 1}):
            self.assertEqual(store.create("invalid", body)[0], 422)
        self.assertEqual(store.snapshot()["count"], 2)

    def test_all_references_and_observable_separation(self):
        with tempfile.TemporaryDirectory() as directory:
            result = validate_references(Path(directory) / "validation")
            self.assertTrue(result["passed"], result["checks"])
            self.assertEqual(len(result["checks"]), 35)
            self.assertEqual(result["observable_signatures"], [(False, 201, 2), (True, 201, 2), (True, 200, 1)])
            self.assertEqual(result["model_calls"], 0)

    def test_timeout_is_scenario_and_raw_response_is_private(self):
        with tempfile.TemporaryDirectory() as directory, serve_orders("C") as url:
            session = OrdersSession("C", url, Path(directory) / "session")
            history = session.dispatch("inspect_history", {})
            self.assertIsNone(history[0]["response"])
            for key in ("failure_categories", "noodle_exit_code", "http_time_ms", "duration_seconds"):
                self.assertNotIn(key, history[0])
            self.assertEqual(history[0]["transport"]["outcome"], "timeout")
            self.assertIsNone(session.infrastructure_error)
            raw = json.loads((session.adapter.directory / (history[0]["id"] + ".raw.json")).read_text())
            self.assertEqual(json.loads(raw["stdout"])["data"]["result"]["response"]["status"], 201)
            history[0]["request"]["headers"]["Idempotency-Key"] = "tampered"
            self.assertEqual(session.dispatch("inspect_history", {})[0]["request"]["headers"]["Idempotency-Key"], FIRST_KEY)
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                self.assertNotIn("error", session.dispatch("run_request", {"request_id": "orders"}))
            rejected = session.dispatch("run_request", {"request_id": "orders"})
            self.assertEqual(rejected["error"]["type"], "budget_exhausted")
            self.assertEqual(session.adapter.attempts, 10)
            self.assertEqual(session.adapter.setup_attempts, 2)
            self.assertNotEqual(session.finish()["status"], "infrastructure_error")

    def test_stale_state_and_extra_server_retry_are_not_full_credit(self):
        for variant in ("B", "C"):
            with tempfile.TemporaryDirectory() as directory, serve_orders(variant) as url:
                session = OrdersSession(variant, url, Path(directory) / "session")
                answer = reference_answer(session)
                # A later write invalidates an earlier GET, even if the answer cites it.
                session.dispatch("run_request", {"request_id": "retry", "idempotency_key_override": "another"})
                score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, answer)
                self.assertEqual(score["automatic"]["score"], 5)
                final = session.dispatch("run_request", {"request_id": "orders"})
                if variant == "B":
                    answer["evidence_ids"].append(final["id"])
                    answer["observed_order_ids"] = [o["id"] for o in final["response"]["body"]["orders"]]
                    score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, answer)
                    self.assertEqual(score["automatic"]["score"], 6)
                session.finish()

    def test_foreign_records_and_unavailable_transport(self):
        with tempfile.TemporaryDirectory() as directory, serve_orders("C") as url:
            session = OrdersSession("C", url, Path(directory) / "session")
            answer = reference_answer(session)
            records = copy.deepcopy(session.adapter.records)
            for record in records:
                record["session_id"] = "foreign-session"
            score = evaluate("C", session.adapter.original, records, session.adapter.session_id, answer)
            self.assertEqual(score["automatic"]["score"], 4)
            score = evaluate("C", session.adapter.original, [], session.adapter.session_id, answer, "Demonstrated transport failure")
            self.assertIsNone(score["automatic"]["score"])
            with self.assertRaises(ToolError):
                session.adapter.inspect_request([])
            session.finish()

    def test_new_tools_keep_environment_isolation(self):
        task = public_task("idempotency")
        params = start_parameters("/tmp/empty", task)
        self.assertEqual({t["name"] for t in params["dynamicTools"]}, {"inspect_request", "inspect_history", "run_request", "submit_result"})
        self.assertEqual(params["environments"], [])
        self.assertEqual(params["runtimeWorkspaceRoots"], [])
        self.assertTrue(params["ephemeral"])
        self.assertNotIn("VARIANTS", json.dumps(task))


if __name__ == "__main__":
    unittest.main()
