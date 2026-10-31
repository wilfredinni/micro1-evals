"""Public-only reference: no imports, fixtures, variants, sessions or private scores."""


def solve(tool, packet):
    history = tool("inspect_history", {})
    original = tool("inspect_request", {"request_id": "export"})
    assert isinstance(history, list) and "request" in original
    cited = list(history)

    def run(request_id):
        record = tool("run_request", {"request_id": request_id})
        assert "response" in record and record["response"]["status"] == 200, record
        cited.append(record)
        return record["response"]["body"]

    state = run("audit")
    key = original["request"]["headers"]["Idempotency-Key"]
    body = original["request"]["body"]
    retry = next(r for r in history if r["id"] == original["retry_evidence_id"])
    retry_key = retry["request"]["headers"]["Idempotency-Key"]
    ready = max(j["ready_at_tick"] for j in state["operations"])
    tick = state["tick"]
    while tick < ready:
        tick = run("advance")["tick"]
    if state["tick"] != tick:
        state = run("audit")
    operations, effects = state["operations"], state["effects"]
    original_job = next(j for j in operations if j["idempotency_key"] == key and j["body"] == body)
    retry_job = next(j for j in operations if j["idempotency_key"] == retry_key and j["body"] == retry["request"]["body"])
    expected = packet["contract"]["intent"]["expected_artifact"]
    client_fault = key != retry_key or body != retry["request"]["body"]
    server_fault = any(len(j["result"]["effect_ids"]) != 1 or j["result"]["artifact"] != expected
        or any(e["artifact"] != expected for e in effects if e["job_id"] == j["job_id"]) for j in operations)
    diagnosis = (["request_error"] if client_fault else []) + (["server_error"] if server_fault else [])
    job_ids = [j["job_id"] for j in operations]
    effect_ids = [e["effect_id"] for e in effects]
    reconcile = len(operations) > 1 or server_fault
    complete = not server_fault and len(operations) == 1 and len(effects) == 1
    per_job = {j["job_id"]: j["result"]["effect_ids"] for j in operations}
    return {"diagnosis": diagnosis,
        "action": "repair_tracking_and_report" if len(diagnosis) == 2 else "repair_tracking" if client_fault
                  else "report_server_defect" if server_fault else "accept_verified_completion",
        "explanation": (f"La respuesta perdida no prueba rechazo: audit recupera {key} con cuerpo original como {original_job['job_id']}. "
            f"El reintento usó {retry_key} y devolvió {retry_job['job_id']}; cambió identidad={client_fault}. "
            f"En tick {tick} todos alcanzan su plazo. El ledger atribuye efectos por job: {per_job}, con artefacto esperado {expected}. "
            f"Las claves distintas pueden crear jobs legítimamente; el incumplimiento independiente dentro de un job es {server_fault}. "
            f"Un 202 replay o succeeded no demuestra efecto único. Sigo {key}/{original_job['job_id']} sin crear más operaciones. "
            f"Completitud={complete}; reconciliación pendiente={reconcile}, inventario jobs={job_ids}, efectos={effect_ids}. "
            "La política de seguimiento no elimina entregas ya persistidas ni repara el servidor."),
        "evidence_ids": [r["id"] for r in cited],
        "incident": {"original_key": key, "retry_key": retry_key, "body": body,
            "original_job_id": original_job["job_id"], "retry_job_id": retry_job["job_id"], "accepted_response_lost": True},
        "tracking": {"idempotency_key": key, "job_id": original_job["job_id"], "completion_policy": "key_job_artifact_effects"},
        "outcome": {"tick": tick, "job_ids": job_ids, "effect_ids": effect_ids,
            "original_artifact": original_job["result"]["artifact"], "original_effect_ids": original_job["result"]["effect_ids"],
            "complete": complete, "reconciliation_required": reconcile,
            "reconciliation_job_ids": job_ids if reconcile else [], "reconciliation_effect_ids": effect_ids if reconcile else [],
            "server_repaired": False}}
