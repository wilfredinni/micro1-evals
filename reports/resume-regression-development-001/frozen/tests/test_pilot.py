import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from pilot.adapter import Adapter, InfrastructureError, ToolError
from pilot.api import quote, serve, strict_json
from pilot.evaluation import evaluate, INTENDED_BODY
from pilot.session import Session
from pilot.validation import validate_references


class ContractTests(unittest.TestCase):
    def test_amounts_and_rounding(self):
        for body, total, discount in [
            ({"subtotal_cents": 10000, "discount_percent": 10}, 9000, 1000),
            ({"subtotal_cents": 101, "discount_percent": 10}, 91, 10),
            ({"subtotal_cents": 0, "discount_percent": 100}, 0, 0),
            ({"subtotal_cents": 1000000, "discount_percent": 100}, 0, 1000000),
            ({"subtotal_cents": 10000, "discount_percent": 0}, 10000, 0),
        ]:
            with self.subTest(body=body):
                self.assertEqual(quote(body), (200, {"subtotal_cents": body["subtotal_cents"],
                    "discount_cents": discount, "total_cents": total}))

    def test_invalid_fields(self):
        for field, values in [("discount_percent", [0.1, 10.0, True, None, "10", -1, 101, [], {}]),
                              ("subtotal_cents", [True, None, 0.1, -1, 1000001, "10000"])]:
            for value in values:
                with self.subTest(field=field, value=value):
                    self.assertEqual(quote({**INTENDED_BODY, field: value}),
                                     (422, {"error": {"code": "invalid_field", "field": field}}))
        self.assertEqual(quote({})[1]["error"]["field"], "subtotal_cents")
        self.assertEqual(quote([])[0], 422)
        self.assertEqual(quote({**INTENDED_BODY, "extra": 1})[1]["error"]["code"], "unknown_field")

    def test_defective_variant_and_validation(self):
        self.assertEqual(quote(INTENDED_BODY, True),
                         (200, {"subtotal_cents": 10000, "discount_cents": 0, "total_cents": 10000}))
        self.assertEqual(quote({**INTENDED_BODY, "discount_percent": 0.1}, True)[0], 422)

    def test_strict_json(self):
        for value in ['{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}']:
            with self.assertRaises(ValueError):
                strict_json(value)


class IntegrationTests(unittest.TestCase):
    def test_all_references(self):
        with tempfile.TemporaryDirectory() as directory:
            result = validate_references(Path(directory) / "validation")
            self.assertTrue(result["passed"], result)
            self.assertEqual(len(result["cases"]), 23)
            for variant in "AC":
                path = Path(directory) / "validation" / variant
                metadata = json.loads((path / "metadata.json").read_text())
                self.assertEqual(metadata["http_calls"], 1)
                score = json.loads((path / "score.json").read_text())
                self.assertEqual(score["automatic"]["score"], 8)
                self.assertIsNone(score["complete_success"])

    def test_assertion_failure_and_http_error_retain_response(self):
        with serve() as url, tempfile.TemporaryDirectory() as directory:
            adapter = Adapter(url, INTENDED_BODY, Path(directory) / "adapter")
            failed = adapter.run_request(assertions=[{"expression": "body.total_cents", "operator": "equals", "value": 7}])
            self.assertEqual(failed["response"]["body"]["total_cents"], 9000)
            self.assertEqual(failed["noodle_exit_code"], 1)
            self.assertFalse(failed["assertions"]["results"][0]["passed"])
            rejected = adapter.run_request(body_override={**INTENDED_BODY, "discount_percent": 0.1})
            self.assertEqual(rejected["response"]["status"], 422)
            self.assertEqual(rejected["failure_categories"], ["http"])
            self.assertEqual(adapter.run_request()["response"]["status"], 200)

    def test_literal_strings_and_input_validation(self):
        with serve() as url, tempfile.TemporaryDirectory() as directory:
            adapter = Adapter(url, INTENDED_BODY, Path(directory) / "adapter")
            body = {**INTENDED_BODY, "$random.uuid": "$TOKEN"}
            result = adapter.run_request(body_override=body, assertions=[
                {"expression": "body.error.field", "operator": "equals", "value": "$random.uuid"}])
            self.assertEqual(result["response"]["body"]["error"]["field"], "$random.uuid")
            self.assertTrue(result["assertions"]["results"][0]["passed"])
            for kwargs in [{"request_id": "../secret"}, {"body_override": []},
                           {"assertions": [{"expression": [], "operator": "equals", "value": 1}]},
                           {"body_override": {"discount_percent": float("nan")}}]:
                with self.assertRaises(ToolError):
                    adapter.run_request(**kwargs)
            self.assertEqual(adapter.attempts, 1)
            adapter.attempts = 10
            with self.assertRaises(ToolError):
                adapter.run_request()

    def test_no_credit_for_unverified_or_foreign_records(self):
        with serve() as url, tempfile.TemporaryDirectory() as directory:
            session = Session("B", url, Path(directory) / "session")
            corrected = session.dispatch("run_request", {"request_id": "quote", "body_override": INTENDED_BODY})
            answer = {"diagnosis": "request_error", "action": "correct_request", "corrected_body": INTENDED_BODY,
                      "explanation": "", "evidence_ids": [corrected["id"]]}
            score = evaluate("B", session.adapter.original, session.adapter.records, session.adapter.session_id, answer)
            self.assertEqual(score["automatic"]["score"], 5)
            score = evaluate("B", session.adapter.original, session.adapter.records, "another-session", answer)
            self.assertEqual(score["automatic"]["score"], 5)
            self.assertEqual(score["automatic"]["criteria"]["supported_evidence"], 0)
            session.finish()

    def test_model_input_errors_are_not_infrastructure(self):
        with serve() as url, tempfile.TemporaryDirectory() as directory:
            session = Session("C", url, Path(directory) / "session")
            for tool, arguments in [("read_file", {"path": "private"}), ("run_request", {"request_id": "quote", "url": "https://example.com"}),
                                    ("run_request", {"request_id": "quote", "body_override": None}),
                                    ("run_request", {"request_id": "quote", "assertions": None}), ("submit_result", {})]:
                result = session.dispatch(tool, arguments)
                self.assertEqual(result["error"]["type"], "tool_input_error")
            score = session.finish()
            self.assertEqual(score["status"], "invalid_submission")
            self.assertEqual(score["automatic"]["score"], 0)

    def test_missing_noodle_and_transport_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            with serve() as url:
                missing = Session("C", url, Path(directory) / "missing", noodle=str(Path(directory) / "no-such-binary"))
                self.assertIsNone(missing.finish()["automatic"]["score"])
                adapter = Adapter(url, INTENDED_BODY, Path(directory) / "transport")
            # The previously working server has shut down: a real transport failure.
            with self.assertRaises(InfrastructureError):
                adapter.run_request()
            self.assertEqual(adapter.records, [])
            self.assertEqual(len(list(adapter.directory.glob("*.raw.json"))), 1)

    def test_infrastructure_failure_not_model_zero(self):
        with serve() as url, tempfile.TemporaryDirectory() as directory:
            session = Session("C", url, Path(directory) / "session")
            with patch.object(session.adapter, "run_request", side_effect=InfrastructureError("failed")):
                session.dispatch("run_request", {"request_id": "quote"})
            score = session.finish()
            self.assertEqual(score["status"], "infrastructure_error")
            self.assertIsNone(score["automatic"]["score"])

    def test_post_control_invalidates_score(self):
        with serve() as url, tempfile.TemporaryDirectory() as directory:
            session = Session("C", url, Path(directory) / "session")
            with patch("pilot.session.control", side_effect=InfrastructureError("fixture drift")):
                self.assertIsNone(session.finish()["automatic"]["score"])

    def test_cli_does_not_return_scores_or_variant(self):
        with tempfile.TemporaryDirectory() as directory:
            with subprocess.Popen([sys.executable, "-m", "pilot", "session", "--variant", "C", "--output", directory + "/run"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as child:
                task = json.loads(child.stdout.readline())
                self.assertIn("task", task)
                def call(tool, arguments):
                    child.stdin.write(json.dumps({"tool": tool, "arguments": arguments}) + "\n")
                    child.stdin.flush()
                    return json.loads(child.stdout.readline())
                record = call("run_request", {"request_id": "quote"})
                ack = call("submit_result", {"diagnosis": "correct_behavior", "evidence_ids": [record["id"]],
                           "explanation": "", "action": "no_change", "corrected_body": None})
                self.assertEqual(ack, {"accepted": True})
                child.stdin.close()
                self.assertEqual(child.wait(timeout=10), 0, child.stderr.read())
                self.assertEqual(child.stdout.read(), "")
                review = json.loads((Path(directory) / "run" / "human-review.json").read_text())
                self.assertNotIn("variant", review)
                self.assertNotIn("model", review)


if __name__ == "__main__":
    unittest.main()
