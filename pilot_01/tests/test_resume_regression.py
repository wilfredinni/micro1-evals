"""HTTP-backed regression DSL trust boundaries and independent correctness checks."""

from contextlib import contextmanager
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from pilot.adapter import ToolError
from pilot.resume_regression import _serve_case, make_request, http_json
from pilot.resume_regression_evaluation import analyze_replay, validate_submission
from pilot.resume_regression_plan import run_plan, validate_plan
from pilot.resume_regression_reference import _plan


@contextmanager
def preserved_directory():
    root = Path("reports/build-resume-regression-001/test-artifacts")
    root.mkdir(parents=True, exist_ok=True)
    yield tempfile.mkdtemp(prefix="run-", dir=root)


class PlanValidationTests(unittest.TestCase):
    def test_unknown_fields_code_and_forward_references_rejected(self):
        mutations = [lambda p: p["steps"][0].update(tests="arbitrary code"),
                     lambda p: p["steps"][0]["request"].update(path="http://outside.invalid/"),
                     lambda p: p["steps"][-1]["request"].update(job_id="job-" + "a" * 32),
                     lambda p: p["steps"][-1]["assertions"][1].update(expected={"ref": "not_captured"}),
                     lambda p: p["steps"][-1]["assertions"][1].update(expected=["hardcoded"]),
                     lambda p: p["steps"][1]["request"]["body"].update(successful_pages=True),
                     lambda p: p["steps"][0]["capture"].update(__proto__="body.ids"),
                     lambda p: p["steps"][2]["capture"].update(expected="body.id")]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                plan = _plan()
                mutation(plan)
                with self.assertRaises(ToolError):
                    validate_plan(plan)

    def test_equivalent_set_and_count_plan_is_valid(self):
        validate_plan(_plan(True))

    def test_route_and_json_boundaries(self):
        for method, path, body in [("GET", "//outside.invalid", None), ("POST", "/quota", {"successful_pages": True}),
                                   ("POST", "/imports", {"execute": True}), ("GET", "/source/manifest", {})]:
            with self.subTest(path=path):
                with self.assertRaises(ToolError):
                    make_request(method, path, body)
        plan = _plan()
        plan["steps"][-1]["assertions"][0]["expected"] = float("nan")
        with self.assertRaises(ToolError):
            validate_plan(plan)

    def test_public_packet_does_not_contain_private_source_or_oracle(self):
        packet = Path("public/resume_regression.json").read_text()
        for secret in ("gitlab", "548950", "AIContext", "row-k7", "obj-u3", "_serve_case", "REPLAY_CASES"):
            self.assertNotIn(secret, packet)
        task = json.loads(packet)
        self.assertEqual([tool["name"] for tool in task["tools"]], ["run_request", "submit_result"])


class RealReplayTests(unittest.TestCase):
    def output(self, temp, name):
        return Path(temp) / name

    def test_property_checks_distinguish_versions_and_mutants(self):
        with preserved_directory() as temp:
            cases = [("buggy", "base", None, "assertion_failed"), ("fixed", "base", None, "passed"),
                     ("buggy", "remapped", None, "assertion_failed"), ("fixed", "remapped", None, "passed"),
                     ("fixed", "base", "wrong_set", "assertion_failed"), ("fixed", "base", "duplicate", "assertion_failed"),
                     ("fixed", "base", "missing_duplicate", "assertion_failed")]
            for index, (implementation, dataset, mutation, expected) in enumerate(cases):
                with self.subTest(implementation=implementation, dataset=dataset, mutation=mutation):
                    with _serve_case(implementation, dataset, mutation) as (url, state):
                        replay = run_plan(_plan(), url, self.output(temp, str(index)))
                        analysis = analyze_replay(replay, state)
                        self.assertEqual(replay["status"], expected)
                        self.assertTrue(analysis["progress_interruption_resume"])
                        self.assertEqual(replay["http_calls"], 6)
                        self.assertEqual(len(state["agent_http"]), 6)
                        self.assertTrue(state["upstream_http"])
                        if implementation == "buggy":
                            self.assertTrue(analysis["membership_failures"])
                        if mutation == "duplicate":
                            self.assertFalse(analysis["membership_failures"])
                            self.assertTrue(analysis["multiplicity_failures"])

    def test_missing_capture_is_invalid_plan_execution_not_infrastructure(self):
        plan = {"version": 1, "steps": [
            {"id": "quota", "request": {"method": "POST", "path": "/quota", "body": {"successful_pages": 0}}, "capture": {}, "assertions": []},
            {"id": "read", "request": {"method": "GET", "path": "/source/records"}, "capture": {"cursor": "body.next_cursor"}, "assertions": []},
            {"id": "next", "request": {"method": "GET", "path": "/source/records", "cursor": {"ref": "cursor"}}, "capture": {}, "assertions": []}]}
        with preserved_directory() as temp:
            with _serve_case() as (url, state):
                replay = run_plan(plan, url, self.output(temp, "missing-capture"))
                self.assertEqual(replay["status"], "invalid_execution")
                self.assertEqual(replay["http_calls"], 2)
                self.assertEqual(len(state["agent_http"]), 2)
                self.assertEqual(len(replay["results"]), 3)
                self.assertEqual(replay["results"][1]["status"], 429)

    def test_imported_count_is_an_equivalent_multiplicity_check(self):
        plan = _plan()
        plan["steps"][0]["capture"]["expected_count"] = "body.total_count"
        plan["steps"][-1]["assertions"][-1] = {"op": "equals", "actual": "body.imported_count", "expected": {"ref": "expected_count"}}
        with preserved_directory() as temp:
            for name, mutation in (("fixed", None), ("duplicate", "duplicate")):
                with _serve_case("fixed", "base", mutation) as (url, state):
                    replay = run_plan(plan, url, self.output(temp, name))
                    analysis = analyze_replay(replay, state)
                    self.assertEqual(replay["status"], "passed" if mutation is None else "assertion_failed")
                    self.assertEqual(bool(analysis["multiplicity_failures"]), mutation is not None)

    def test_infrastructure_after_completed_case_preserves_partial_results(self):
        from pilot import resume_regression_evaluation as evaluation
        original = evaluation._control
        calls = 0

        def fail_second_case(url, expected):
            nonlocal calls
            calls += 1
            if calls == 4:
                raise OSError("injected private control transport failure")
            return original(url, expected)

        with preserved_directory() as temp:
            output = self.output(temp, "interrupted-evaluation")
            with mock.patch.object(evaluation, "_control", side_effect=fail_second_case):
                report = evaluation.replay_regression(_plan(), output)
            self.assertEqual(report["status"], "infrastructure_error")
            self.assertEqual(list(report["replays"]), ["base-buggy", "base-fixed"])
            self.assertEqual(report["http_calls"], 12)
            self.assertEqual(report["replays"]["base-fixed"]["analysis"]["importer_upstream_http_calls"], 6)
            self.assertEqual(report["replays"]["base-buggy"]["status"], "assertion_failed")
            self.assertTrue((output / "base-fixed/infrastructure-failure.json").exists())
            self.assertTrue((output / "checkpoint-01.json").exists())
            self.assertTrue((output / "regression-evaluation.json").exists())

    def test_partial_noodle_failure_counts_server_observed_http(self):
        from pilot import resume_regression_evaluation as evaluation

        def partial_transport(plan, url, directory, noodle):
            Path(directory).mkdir()
            http_json(url, "GET", "/source/manifest")
            return {"status": "infrastructure_error", "reason": "injected partial Noodle failure", "http_calls": 0, "results": []}

        with preserved_directory() as temp:
            with mock.patch.object(evaluation, "run_plan", side_effect=partial_transport):
                report = evaluation.replay_regression(_plan(), self.output(temp, "partial-noodle"))
            self.assertEqual(report["status"], "infrastructure_error")
            self.assertEqual(report["http_calls"], 1)
            self.assertEqual(report["replays"]["base-buggy"]["analysis"]["agent_http_calls"], 1)

    def test_uninterrupted_versions_match_and_unknown_cursor_is_real_400(self):
        for implementation in ("buggy", "fixed"):
            with self.subTest(implementation=implementation):
                with _serve_case(implementation) as (url, state):
                    _, _, manifest = http_json(url, "GET", "/source/manifest")
                    _, _, job = http_json(url, "POST", "/imports", {})
                    _, _, complete = http_json(url, "POST", f'/imports/{job["id"]}/run', {})
                    self.assertEqual(complete["ids"], manifest["ids"])
                    self.assertEqual(complete["state"], "completed")
                    self.assertTrue(all("cursor=" in request["path"] for request in complete["requests"][1:]))
                    status, _, _ = http_json(url, "GET", "/source/records?limit=2&cursor=" + "0" * 32)
                    self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main()
