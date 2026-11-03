"""Boundary, identity and public evidence tests for the composed export incident."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from pilot.adapter import ToolError
from pilot.idempotent_jobs import DATASET, INITIAL, KEY, PREFIX, JobsStore, IdempotentJobsSession, serve_idempotent_jobs
from pilot.idempotent_jobs_evaluation import evaluate, validate_submission
from pilot.idempotent_jobs_reference import solve
from pilot.session import public_task


class StoreTests(unittest.TestCase):
    def test_key_body_identity_and_effect_uniqueness(self):
        for defective in (False, True):
            store = JobsStore(defective)
            status, original = store.post(PREFIX + "/exports", INITIAL, KEY)
            self.assertEqual(status, 202)
            self.assertEqual(store.post(PREFIX + "/exports", dict(reversed(list(INITIAL.items()))), KEY), (202, original))
            self.assertEqual(len(store.jobs), 1)
            conflict = {**INITIAL, "intent_id": "other-intent"}
            self.assertEqual(store.post(PREFIX + "/exports", conflict, KEY)[0], 409)
            for tick in (1, 2):
                store.post(PREFIX + "/clock", {"steps": 1})
                self.assertEqual(store.get(PREFIX + "/jobs/export-job-1/result")[0], 202)
                self.assertEqual(store.effects, [])
            store.post(PREFIX + "/clock", {"steps": 1})
            result_status, result = store.get(PREFIX + "/jobs/export-job-1/result")
            self.assertEqual(result_status, 200)
            self.assertEqual(result["artifact"], DATASET)
            self.assertEqual(len(result["effect_ids"]), 2 if defective else 1)
            self.assertEqual(store.post(PREFIX + "/exports", INITIAL, KEY)[1]["job_id"], original["job_id"])
            store.post(PREFIX + "/clock", {"steps": 1})
            self.assertEqual(len(store.effects), 2 if defective else 1)

    def test_different_key_does_not_itself_violate_api(self):
        store = JobsStore(False)
        for key in (KEY, "other-key"):
            self.assertEqual(store.post(PREFIX + "/exports", INITIAL, key)[0], 202)
        for _ in range(3):
            store.post(PREFIX + "/clock", {"steps": 1})
        audit = store.get(PREFIX + "/operations/" + INITIAL["intent_id"])[1]
        self.assertEqual(len(audit["operations"]), 2)
        self.assertEqual(len(audit["effects"]), 2)
        self.assertTrue(all(len(j["result"]["effect_ids"]) == 1 for j in audit["operations"]))

    def test_invalid_inputs_do_not_mutate(self):
        store = JobsStore(False)
        for steps in (True, False, 0, -1, 2, 1.0, "1"):
            self.assertEqual(store.post(PREFIX + "/clock", {"steps": steps})[0], 422)
        self.assertEqual(store.tick, 0)
        for body in ({}, {**INITIAL, "extra": True}, {**INITIAL, "intent_id": True}, {**INITIAL, "dataset_id": True}):
            self.assertEqual(store.post(PREFIX + "/exports", body, KEY)[0], 422)
        for key in (None, True, "", "../x", "x" * 65):
            self.assertEqual(store.post(PREFIX + "/exports", INITIAL, key)[0], 422)
        self.assertEqual(store.jobs, {})
        self.assertEqual(store.effects, [])

    def test_public_contract_has_two_independent_codes(self):
        packet = public_task("idempotent_jobs")
        submit = next(t for t in packet["tools"] if t["name"] == "submit_result")["parameters"]
        self.assertEqual(submit["properties"]["diagnosis"]["type"], "array")
        self.assertEqual(packet["budgets"]["http_requests"], 10)
        self.assertEqual(packet["contract"]["intent"]["expected_artifact"], DATASET)


class LiveTests(unittest.TestCase):
    def test_public_reference_both_cases_real_http(self):
        with tempfile.TemporaryDirectory() as temp:
            for variant in "AB":
                with self.subTest(variant=variant), serve_idempotent_jobs(variant) as url:
                    session = IdempotentJobsSession(variant, url, Path(temp) / variant)
                    self.assertIsNone(session.infrastructure_error)
                    answer = solve(session.dispatch, copy.deepcopy(session.task))
                    validate_submission(answer)
                    lost = session.adapter.history[0]
                    self.assertIsNone(lost["response"])
                    self.assertFalse({"noodle_exit_code", "failure_categories", "http_time_ms", "duration_seconds"} & lost.keys())
                    raw = json.loads((session.adapter.directory / (lost["id"] + ".raw.json")).read_text())
                    self.assertEqual(json.loads(raw["stdout"])["data"]["result"]["response"]["status"], 202)
                    self.assertEqual(session.adapter.attempts, 4)
                    self.assertEqual(session.adapter.setup_attempts, 4)
                    self.assertEqual(set(answer["diagnosis"]), {"request_error", "server_error"} if variant == "A" else set())
                    self.assertEqual(len(answer["outcome"]["effect_ids"]), 3 if variant == "A" else 1)
                    for field, value in (("tick", True), ("complete", 1), ("effect_ids", [False])):
                        bad = copy.deepcopy(answer)
                        bad["outcome"][field] = value
                        with self.assertRaises(ToolError):
                            validate_submission(bad)
                    foreign_records = copy.deepcopy(session.adapter.records)
                    for record in foreign_records:
                        record["session_id"] = "foreign-session"
                    self.assertEqual(evaluate(variant, session.adapter.original, foreign_records,
                        session.adapter.session_id, answer)["automatic"]["score"], 0)
                    self.assertEqual(session.dispatch("submit_result", answer), {"accepted": True})
                    report = session.finish()
                    self.assertEqual(report["automatic"]["score"], 8)
                    self.assertIsNone(report["complete_success"])
                    self.assertEqual(session.controls["after"]["effect_count"], 3 if variant == "A" else 1)

    def test_allowlist_and_budget(self):
        with tempfile.TemporaryDirectory() as temp, serve_idempotent_jobs("B") as url:
            session = IdempotentJobsSession("B", url, Path(temp) / "session")
            for args in ({"request_id": "job", "job_id": "../../secrets"},
                         {"request_id": "clock", "key_override": "x"},
                         {"request_id": "start", "key_override": True},
                         {"request_id": []}):
                self.assertEqual(session.dispatch("run_request", args)["error"]["type"], "tool_input_error")
            self.assertEqual(session.adapter.attempts, 0)
            for _ in range(10):
                self.assertEqual(session.dispatch("run_request", {"request_id": "clock"})["response"]["status"], 200)
            self.assertEqual(session.dispatch("run_request", {"request_id": "clock"})["error"]["type"], "budget_exhausted")
            session.finish()


if __name__ == "__main__":
    unittest.main()
