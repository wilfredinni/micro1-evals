"""Termination tests with scripted transport events, never model calls."""

import json
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

from pilot.adapter import Adapter, BudgetExhausted, InfrastructureError
from pilot.api import serve
from pilot.codex_runner import CLI_VERSION, run_codex
from pilot.evaluation import INTENDED_BODY


def tool_call(index=1):
    return {"id": index, "method": "item/tool/call", "params": {
        "threadId": "unit-test-thread", "turnId": "unit-test-turn", "namespace": None,
        "tool": "run_request", "arguments": {"request_id": "quote"}}}


class ScriptedClient:
    def __init__(self, events):
        self.events = iter(events)
        self.sequence = 0
        self.sent = []
        self.closed = False

    def send(self, message):
        self.sent.append(message)

    def receive(self, timeout):
        event = next(self.events)
        if event == "wait_until_deadline":
            time.sleep(timeout)
            raise TimeoutError("Test deadline")
        if isinstance(event, BaseException):
            raise event
        return event

    def close(self):
        self.closed = True


class CalibrationTests(unittest.TestCase):
    def run_case(self, events, expected, time_limit=30, cleanup_error=None):
        client = ScriptedClient(events)
        if cleanup_error:
            def fail_close():
                client.closed = True
                raise cleanup_error
            client.close = fail_close
        real_run = subprocess.run

        def version_or_run(args, **kwargs):
            if args == ["codex", "--version"]:
                return subprocess.CompletedProcess(args, 0, CLI_VERSION + "\n", "")
            return real_run(args, **kwargs)

        with tempfile.TemporaryDirectory() as directory, \
             patch("pilot.codex_runner.Client", return_value=client), \
             patch("pilot.codex_runner.preflight", return_value={"thread": {"id": "unit-test-thread"}}), \
             patch("pilot.codex_runner.subprocess.run", side_effect=version_or_run):
            output = Path(directory) / "case"
            result = run_codex("C", output, time_limit=time_limit)
            self.assertEqual(result["termination"]["status"], expected)
            saved = json.loads((output / "attempt-result.json").read_text())
            self.assertEqual(saved["score"], result)
            self.assertEqual(result["human_review"]["status"], "pending")
            self.assertIsNone(result["human_review"]["score"])
            records = [p for p in (output / "session/evidence").glob("*.json")
                       if p.name.endswith(tuple(f"-{i:03d}.json" for i in range(1, 11)))]
            self.assertGreaterEqual(len(records), 1)
            self.assertTrue((output / "session/tool-inputs.jsonl").exists())
            self.assertTrue((output / "session/controls.json").exists())
            self.assertEqual(len([m for m in client.sent if m.get("method") == "turn/start"]), 1)
            self.assertTrue(client.closed)
            return result, saved, len(records)

    def test_wall_time_budget_preserves_completed_evidence(self):
        result, saved, count = self.run_case([tool_call(), "wait_until_deadline"], "budget_exhausted", time_limit=2)
        self.assertEqual(result["termination"]["resource"], "wall_time")
        self.assertEqual(result["automatic"]["score"], 1)
        self.assertEqual(count, 1)
        self.assertGreaterEqual(saved["metadata"]["agent_duration_seconds"], 2)

    def test_http_budget_allows_ten_and_blocks_eleventh(self):
        result, _, count = self.run_case([tool_call(i) for i in range(1, 12)], "budget_exhausted")
        self.assertEqual(result["termination"]["resource"], "http_requests")
        self.assertEqual(count, 10)
        self.assertEqual(result["automatic"]["score"], 1)

    def test_manual_cancellation_is_not_infrastructure(self):
        result, _, _ = self.run_case([tool_call(), KeyboardInterrupt("Test manual cancellation")], "manual_cancelled")
        self.assertIsNone(result["automatic"]["score"])
        self.assertEqual(result["partial_automatic"]["score"], 1)
        self.assertNotIn("infrastructure_evidence", result)

    def test_demonstrated_transport_failure(self):
        result, _, _ = self.run_case([tool_call(), InfrastructureError("Test: process disconnected")], "infrastructure_error")
        self.assertIsNone(result["automatic"]["score"])
        self.assertIn("process disconnected", result["infrastructure_evidence"])

    def test_cleanup_failure_does_not_lose_manual_cancellation(self):
        result, saved, _ = self.run_case([tool_call(), KeyboardInterrupt()], "manual_cancelled",
                                        cleanup_error=OSError("Test cleanup failure"))
        self.assertIsNone(result["automatic"]["score"])
        self.assertIn("cleanup failure", saved["metadata"]["cleanup_error"])

    def test_unexplained_provider_cancellation_remains_unclassified(self):
        result, _, _ = self.run_case([tool_call(), {"method": "turn/completed", "params": {
            "turn": {"status": "interrupted", "error": None}}}], "interrupted_unclassified")
        self.assertIsNone(result["automatic"]["score"])
        self.assertNotIn("infrastructure_evidence", result)

    def test_announced_provider_retry_stops_and_is_recorded(self):
        result, saved, _ = self.run_case([tool_call(), {"method": "error", "params": {
            "willRetry": True, "error": {"message": "Test connection loss"}}}], "infrastructure_error")
        self.assertEqual(len(saved["metadata"]["provider_errors"]), 1)
        self.assertEqual(saved["metadata"]["coordinator_retries"], 0)

    def test_deadline_inside_noodle_preserves_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "noodle-test-stub"
            executable.write_text('#!/usr/bin/env python3\nimport sys,time\n'
                                  'if "--version" in sys.argv: print("0.10.2")\n'
                                  'else:\n print("partial test output",flush=True)\n time.sleep(30)\n')
            executable.chmod(0o755)
            adapter = Adapter("http://127.0.0.1:1", INTENDED_BODY, Path(directory) / "evidence", str(executable))
            adapter.deadline = time.monotonic() + 0.3
            with self.assertRaises(BudgetExhausted) as caught:
                adapter.run_request()
            self.assertEqual(caught.exception.resource, "wall_time")
            partial = json.loads(next(adapter.directory.glob("*.partial.json")).read_text())
            self.assertIn("partial test output", partial["stdout"])
            self.assertEqual(len(list(adapter.directory.glob("*.request.json"))), 1)

    def test_no_submission_is_model_outcome_not_infrastructure(self):
        result, _, _ = self.run_case([tool_call(), {"method": "turn/completed", "params": {
            "turn": {"status": "completed", "error": None}}}], "no_submission")
        self.assertEqual(result["automatic"]["score"], 1)

    def test_batch_keeps_failed_attempt_and_never_retries(self):
        from pilot.calibration import calibrate
        calls = []

        def run(variant, output, time_limit):
            calls.append(variant)
            output.mkdir()
            score = {"automatic": {"score": None, "max_score": 8},
                     "human_review": {"status": "pending", "score": None, "max_score": 2},
                     "termination": {"status": "infrastructure_error"}}
            (output / "attempt-result.json").write_text(json.dumps({"metadata": {
                "attempt_duration_seconds": 1}, "score": score}))
            return score

        with tempfile.TemporaryDirectory() as directory, patch("pilot.calibration.run_codex", side_effect=run):
            output = Path(directory) / "batch"
            self.assertEqual(calibrate(output, repetitions=2), 0)
            self.assertEqual(calls, list("ABCABC"))
            self.assertEqual(len(json.loads((output / "results.json").read_text())["attempts"]), 6)


class CompoundPlanTests(unittest.TestCase):
    def test_compound_pairs_keep_both_attempts_and_multiple_diagnoses(self):
        from pilot.calibration import calibrate
        for task in ("auth_cache", "idempotent_jobs", "live_pagination"):
            calls = []
            def run(variant, output, time_limit, task_name):
                self.assertEqual(task_name, task)
                calls.append(variant)
                output.mkdir()
                session = output / "session"
                session.mkdir()
                (session / "submission.json").write_text(json.dumps({"diagnosis": ["client_context", "cache_scope"] if variant == "A" else []}))
                score = {"automatic": {"score": 8, "max_score": 8},
                         "human_review": {"status": "pending", "score": None, "max_score": 2},
                         "termination": {"status": "completed"}}
                (output / "attempt-result.json").write_text(json.dumps({"metadata": {
                    "attempt_duration_seconds": 1}, "score": score}))
                return score
            with self.subTest(task=task), tempfile.TemporaryDirectory() as directory, patch("pilot.calibration.run_codex", side_effect=run):
                output = Path(directory) / "batch"
                self.assertEqual(calibrate(output, repetitions=1, task_name=task), 0)
                result = json.loads((output / "results.json").read_text())
                self.assertEqual(calls, ["A", "B"])
                self.assertEqual(result["not_started"], [])
                self.assertEqual(result["attempts"][0]["diagnosis"], ["client_context", "cache_scope"])
                self.assertEqual(result["attempts"][1]["diagnosis"], [])
                self.assertIn("Sin defectos observados", (output / "RESULTS.md").read_text())
                self.assertNotIn("Sin entrega", (output / "RESULTS.md").read_text())
                self.assertTrue(all(r["human_review"]["score"] is None for r in result["attempts"]))

    def test_undefined_compound_variant_fails_before_startup(self):
        for task in ("auth_cache", "idempotent_jobs", "live_pagination"):
            with self.subTest(task=task), tempfile.TemporaryDirectory() as directory, patch("pilot.codex_runner.Client") as client:
                output = Path(directory) / "attempt"
                for invalid in ("C", "AB", "", None):
                    with self.subTest(variant=invalid), self.assertRaisesRegex(ValueError, "Variant"):
                        run_codex(invalid, output, task_name=task)
                client.assert_not_called()
                self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
