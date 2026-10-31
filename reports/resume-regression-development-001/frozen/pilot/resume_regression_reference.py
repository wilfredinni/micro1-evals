"""Reference solvers consume only a public tool callable and public packet."""

from collections import Counter


def _step(name, method, path, capture=None, assertions=None, **arguments):
    return {"id": name, "request": {"method": method, "path": path, **arguments},
            "capture": capture or {}, "assertions": assertions or []}


def _plan(alternative=False):
    manifest = _step("inventory", "GET", "/source/manifest", {"expected": "body.ids"})
    quota = _step("limit", "POST", "/quota", body={"successful_pages": 2 if alternative else 1})
    create = _step("create", "POST", "/imports", {"job": "body.id"}, body={})
    pause = _step("pause", "POST", "/imports/{job_id}/run", assertions=[
        {"op": "equals", "actual": "body.state", "expected": "paused"},
        {"op": "nonempty", "actual": "body.ids"}], job_id={"ref": "job"}, body={})
    grant = _step("restore", "POST", "/quota", body={"successful_pages": None})
    finish = _step("resume", "POST", "/imports/{job_id}/run", job_id={"ref": "job"}, body={})
    properties = [{"op": "equals", "actual": "body.state", "expected": "completed"},
                  {"op": "set_equals", "actual": "body.ids", "expected": {"ref": "expected"}},
                  {"op": "count_equals", "actual": "body.ids", "expected": {"ref": "expected"}} if alternative
                  else {"op": "unique", "actual": "body.ids"}]
    if alternative:
        inspect = _step("inspect", "GET", "/imports/{job_id}", assertions=properties, job_id={"ref": "job"})
        steps = [create, quota, pause, manifest, grant, finish, inspect]
    else:
        finish["assertions"] = properties
        steps = [manifest, quota, create, pause, grant, finish]
    return {"version": 1, "steps": steps}


def solve(tool, public_packet):
    return _solve(tool, public_packet, False)


def solve_alternative(tool, public_packet):
    return _solve(tool, public_packet, True)


def _solve(tool, packet, alternative):
    assert packet["spec_version"] == "resume-regression-dev-1"
    observed = []

    def call(method, path, **arguments):
        record = tool("run_request", {"method": method, "path": path, **arguments})
        assert record["response"]["status"] in (200, 201), record
        observed.append(record)
        return record["response"]["body"]

    manifest = call("GET", "/source/manifest")
    normal = call("POST", "/imports", body={})
    complete = call("POST", "/imports/{job_id}/run", job_id=normal["id"], body={})
    assert complete["state"] == "completed" and complete["ids"] == manifest["ids"]
    call("POST", "/quota", body={"successful_pages": 2 if alternative else 1})
    started = call("POST", "/imports", body={})
    paused = call("POST", "/imports/{job_id}/run", job_id=started["id"], body={})
    assert paused["state"] == "paused" and 0 < len(paused["ids"]) < len(manifest["ids"])
    call("POST", "/quota", body={"successful_pages": None})
    final = call("POST", "/imports/{job_id}/run", job_id=started["id"], body={})
    counts = Counter(final["ids"])
    missing = sorted(set(manifest["ids"]) - set(final["ids"]))
    duplicate = sorted(key for key, count in counts.items() if count > 1)
    incident = {"job_id": final["id"], "expected_ids": manifest["ids"], "actual_ids": final["ids"],
                "missing_ids": missing, "duplicate_ids": duplicate}
    explanation = (f"La importación normal acabó con {len(complete['ids'])} IDs del manifiesto. "
                   f"El trabajo {final['id']} avanzó {len(paused['ids'])} IDs y quedó paused tras429 de cuota. "
                   f"Restauré cuota y reanudé el mismo trabajo: estado {final['state']}, error {final['error']}, "
                   f"faltantes {missing}, duplicados {duplicate}. La telemetría muestra un Link con cursor tras cada página200 "
                   "y en la reanudación una solicitud distinta con page numérico que la fuente rechaza. El fallo pertenece "
                   "a conservar/aplicar la continuidad del importador, no a la429 esperada ni al cliente que dio cuota. "
                   "El plan vuelve a crear estos precondiciones en limpio, captura manifiesto y job dinámicamente, pausa tras "
                   "progreso y luego exige el conjunto completo y multiplicidad1. No trata count/status aislados como garantía, "
                   "no rellena IDs faltantes ni afirma haber reparado el servicio con la exploración.")
    return {"diagnosis": "resume_contract_violation" if missing or duplicate or final["state"] != "completed" else "correct_behavior",
            "evidence_ids": [record["id"] for record in observed], "explanation": explanation,
            "incident": incident, "regression": _plan(alternative)}
