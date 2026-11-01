"""Reusable public-contract collection; no private fixture/variant imports."""
import copy


def reference_plan():
    def ref(name):
        return {"ref": name}
    def check(actual, expected, op="equals"):
        return {"op": op, "actual": actual, "expected": expected}
    def step(name, method, path, assertions, capture=None, **fields):
        return {"id": name, "request": {"method": method, "path": path, **fields}, "capture": capture or {}, "assertions": assertions}
    create = {"headers": {"Idempotency-Key": ref("key")}, "body": {"dataset_id": ref("dataset"), "format": ref("format")}}
    job = {"params": {"job_id": ref("job")}}
    complete = [check("status", 200), check("body.job_id", ref("job")), check("body.artifact.dataset_id", ref("dataset")),
                check("body.artifact.format", ref("format")), check("body.artifact.row_count", ref("rows")),
                check("body.artifact.total_cents", ref("amount")), check("body.effect_ids", 1, "count_equals"),
                {"op": "unique", "actual": "body.effect_ids"}, check("body.effect_count", 1)]
    return {"version": 1, "steps": [
        step("bootstrap", "GET", "/bootstrap", [check("status", 200)],
             {"dataset": "body.dataset_id", "key": "body.request_key", "format": "body.format", "other_format": "body.alternate_format",
              "rows": "body.row_count", "amount": "body.total_cents", "duration": "body.processing_ticks"}),
        step("create", "POST", "/exports", [check("status", 202), check("body.state", "queued")],
             {"job": "body.job_id", "accepted": "body.accepted_tick", "ready": "body.ready_at_tick"}, **create),
        step("repeat_accepted", "POST", "/exports", [check("status", 202), check("body.job_id", ref("job")),
             check("body.accepted_tick", ref("accepted")), check("body.ready_at_tick", ref("ready"))], **create),
        step("conflict", "POST", "/exports", [check("status", 409), check("body.error.code", "idempotency_conflict")],
             headers={"Idempotency-Key": ref("key")}, body={"dataset_id": ref("dataset"), "format": ref("other_format")}),
        step("unchanged", "GET", "/jobs/{job_id}", [check("status", 200), check("body.job_id", ref("job")),
             check("body.format", ref("format")), check("body.accepted_tick", ref("accepted")), check("body.ready_at_tick", ref("ready")), check("body.state", "queued")], **job),
        step("queued_result", "GET", "/jobs/{job_id}/result", [check("status", 202), check("body.artifact", None),
             check("body.effect_ids", 0, "count_equals"), check("body.effect_count", 0)], **job),
        step("advance_one", "POST", "/clock", [check("status", 200)], body={"steps": 1}),
        step("running", "GET", "/jobs/{job_id}", [check("status", 200), check("body.state", "running"), check("body.remaining_ticks", 0, "gt")],
             {"remaining": "body.remaining_ticks"}, **job),
        step("running_result", "GET", "/jobs/{job_id}/result", [check("status", 202), check("body.artifact", None), check("body.effect_count", 0)], **job),
        step("reach_deadline", "POST", "/clock", [check("status", 200)], body={"steps": ref("remaining")}),
        step("completed", "GET", "/jobs/{job_id}", [check("status", 200), check("body.state", "succeeded"), check("body.remaining_ticks", 0)], **job),
        step("completed_result", "GET", "/jobs/{job_id}/result", complete, {"effects": "body.effect_ids"}, **job),
        step("repeat_completed", "POST", "/exports", [check("status", 202), check("body.job_id", ref("job")),
             check("body.state", "succeeded"), check("body.accepted_tick", ref("accepted")), check("body.ready_at_tick", ref("ready"))], **create),
        step("persistent_result", "GET", "/jobs/{job_id}/result", complete + [check("body.effect_ids", ref("effects"))], **job),
        step("ledger", "GET", "/ledger", [check("status", 200), check("body.job_count", 1), check("body.job_ids", 1, "count_equals"),
             check("body.effect_ids", ref("effects")), check("body.effect_count", 1)]),
    ]}


def negative_plans():
    plan = reference_plan()
    bootstrap = copy.deepcopy(plan["steps"][0])
    always = copy.deepcopy(bootstrap); always["assertions"][0]["expected"] = 418
    count_only = copy.deepcopy([plan["steps"][0], plan["steps"][1], plan["steps"][9], plan["steps"][11]])
    count_only[2]["request"]["body"] = {"steps": {"ref": "duration"}}
    count_only[3]["capture"] = {}
    count_only[3]["assertions"] = [{"op": "equals", "actual": "body.effect_count", "expected": 1}]
    irrelevant = copy.deepcopy(plan)
    for step in irrelevant["steps"]:
        step["assertions"] = []
    irrelevant["steps"][0]["assertions"] = [{"op": "gt", "actual": "body.tick", "expected": 100}]
    return {"bootstrap_only": {"version": 1, "steps": [bootstrap]}, "always_fail": {"version": 1, "steps": [always]},
            "count_only": {"version": 1, "steps": count_only}, "irrelevant_failure": irrelevant}


def attribution_plans():
    """Public whole-structure checks and controls for unrelated failed fields."""
    steps = reference_plan()["steps"]
    bootstrap, create = copy.deepcopy(steps[:2])
    advance = {"id": "advance", "request": {"method": "POST", "path": "/clock", "body": {"steps": {"ref": "duration"}}},
               "capture": {}, "assertions": []}
    ledger = {"id": "ledger", "request": {"method": "GET", "path": "/ledger"}, "capture": {},
              "assertions": [{"op": "count_equals", "actual": "body.effects", "expected": 1}]}
    ledger_plan = {"version": 1, "steps": [bootstrap, create, advance, ledger]}
    original = {"id": "original", "request": {"method": "GET", "path": "/jobs/{job_id}/result", "params": {"job_id": {"ref": "job"}}},
                "capture": {"original_artifact": "body.artifact"}, "assertions": []}
    after = copy.deepcopy(original)
    after.update(id="after", capture={}, assertions=[{"op": "equals", "actual": "body.artifact", "expected": {"ref": "original_artifact"}}])
    artifact_plan = {"version": 1, "steps": copy.deepcopy([bootstrap, create, advance, original, steps[3], after])}
    unrelated_ledger = copy.deepcopy(ledger_plan)
    unrelated_ledger["steps"][-1]["assertions"] = [{"op": "equals", "actual": "body.job_count", "expected": 0}]
    unrelated_artifact = copy.deepcopy(artifact_plan)
    unrelated_artifact["steps"][-1]["assertions"] = [{"op": "equals", "actual": "body.artifact.row_count", "expected": 0}]
    return {"ledger_effects_count": ledger_plan, "whole_artifact_conflict": artifact_plan,
            "ledger_unrelated_count": unrelated_ledger, "artifact_unrelated_field": unrelated_artifact}


def replay_observation_plans():
    """Idempotency checks that deliberately do not assert job identity."""
    basics = attribution_plans()
    ledger = copy.deepcopy(basics["ledger_effects_count"])
    repeat = copy.deepcopy(ledger["steps"][1])
    repeat.update(id="repeat", capture={}, assertions=[])
    ledger["steps"].insert(2, repeat)
    ledger["steps"][-1]["assertions"] = [
        {"op": "count_equals", "actual": "body.effects", "expected": 1},
        {"op": "count_equals", "actual": "body.effect_ids", "expected": 1},
        {"op": "equals", "actual": "body.effect_count", "expected": 1}]
    progress = copy.deepcopy(basics["whole_artifact_conflict"])
    repeat = copy.deepcopy(progress["steps"][1])
    repeat.update(id="repeat", capture={"replayed_job": "body.job_id"}, assertions=[
        {"op": "equals", "actual": "body.state", "expected": "succeeded"},
        {"op": "equals", "actual": "body.remaining_ticks", "expected": 0}])
    progress["steps"][4] = repeat
    progress["steps"][-1]["request"]["params"] = {"job_id": {"ref": "replayed_job"}}
    progress["steps"][-1]["assertions"].extend([
        {"op": "equals", "actual": "status", "expected": 200},
        {"op": "equals", "actual": "body.effect_count", "expected": 1}])
    unrelated = copy.deepcopy(progress)
    unrelated["steps"][4]["assertions"] = []
    unrelated["steps"][-1]["assertions"] = [{"op": "equals", "actual": "body.idempotency_key", "expected": "wrong-key"}]
    return {"replay_ledger_effects": ledger, "replay_progress": progress, "replay_unrelated_key": unrelated}
