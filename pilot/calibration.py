"""Sequential, fixed-protocol calibration. Every planned attempt has its own directory."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .adapter import write_json
from .codex_runner import EFFORT, MODEL, run_codex
from .session import ROOT, task_variants, public_task


def source_hashes():
    paths = [*sorted((ROOT / "public").glob("*.json")), *sorted((ROOT / "pilot").glob("*.py")),
             *sorted((ROOT / "rubrics").glob("*.json"))]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def calibrate(output, repetitions=5, time_limit=120, task_name="discount"):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    frozen = source_hashes()
    prefix = {"discount": "", "idempotency": "IDEM-", "concurrency": "CON-", "pagination": "PAGE-", "authorization": "AUTH-", "async_jobs": "ASYNC-", "cache_freshness": "CACHE-", "auth_cache": "AC-", "idempotent_jobs": "IJ-", "live_pagination": "LP-", "resume_regression": "RR-"}[task_name]
    plan = [{"id": f"{prefix}{variant}-{repetition:02d}", "variant": variant, "repetition": repetition}
            for repetition in range(1, repetitions + 1) for variant in task_variants(task_name)]
    capability = ({"capability": "regression_design", "rubric_file": "rubrics/resume_regression.json",
                   "evaluation_phase": "after_agent_turn",
                   "protocol_version": public_task(task_name).get("protocol_version"),
                   "spec_version": public_task(task_name)["spec_version"],
                   "http_budget_scope": "agent exploration; clean regression replays counted separately"}
                  if task_name == "resume_regression" else {})
    write_json(output / "manifest.json", {"created_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": MODEL, "effort": EFFORT, "task_name": task_name, "development_only": True, "time_limit_seconds": time_limit,
        "time_limit_status": "provisional_calibration", "http_request_limit": 10,
        "source_sha256": frozen, "order": plan, "coordinator_retries": 0,
        "original_attempts_included": False, "human_review": "pending", **capability})
    completed = []
    stop_reason = None
    for item in plan:
        if source_hashes() != frozen:
            stop_reason = "Source changed during batch; remaining attempts not started"
            break
        options = {"task_name": task_name} if task_name != "discount" else {}
        result = run_codex(item["variant"], output / item["id"], time_limit=time_limit, **options)
        saved = json.loads((output / item["id"] / "attempt-result.json").read_text())
        metadata = saved["metadata"]
        submission_path = output / item["id"] / "session" / "submission.json"
        submission = json.loads(submission_path.read_text()) if submission_path.exists() else None
        row = {**item, "diagnosis": submission.get("diagnosis") if submission else None,
               "automatic": result["automatic"], "human_review": result["human_review"],
               "duration_seconds": metadata.get("agent_duration_seconds"),
               "attempt_duration_seconds": metadata["attempt_duration_seconds"],
               "http_calls": 0, "setup_http_calls": 0, "termination": result["termination"],
               "provider_errors": metadata.get("provider_errors", [])}
        if capability:
            row["capability"] = capability["capability"]
            row["regression_evaluation"] = result.get("regression_evaluation")
            row["delivery_status"] = "accepted" if submission else "not_accepted"
            row["semantic_evaluation_status"] = "evaluated" if (result.get("regression_evaluation") or {}).get("replays") else "not_evaluated"
            row["budget_exhausted"] = result["termination"]["status"] == "budget_exhausted"
            row["protocol_version"] = capability["protocol_version"]
        session_meta = output / item["id"] / "session" / "metadata.json"
        if session_meta.exists():
            session_metadata = json.loads(session_meta.read_text())
            row["http_calls"] = session_metadata["http_calls"]
            row["setup_http_calls"] = session_metadata.get("setup_http_calls", 0)
        completed.append(row)
        with (output / "progress.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(json.dumps(row, ensure_ascii=False), flush=True)
        if row["termination"]["status"] == "manual_cancelled":
            stop_reason = "Manual cancellation; remaining attempts not started"
            break
    write_json(output / "results.json", {"attempts": completed, "not_started": plan[len(completed):],
                                          "stop_reason": stop_reason})
    lines = ["# Calibración gpt-6-astra / xhigh", "",
             f"Caso de desarrollo: {task_name}; {len(task_variants(task_name))} variantes pertenecen al mismo caso.", "",
             f"Límite provisional: {time_limit:g} s; presupuesto: 10 HTTP; {repetitions} repeticiones planificadas por variante.",
             "Los tres intentos originales quedan fuera de esta tanda. Revisión humana pendiente en todos los nuevos intentos.", "",
             "| Intento | Diagnóstico | Automática /8 | Duración agente (s) | HTTP | Terminación |",
             "|---|---|---:|---:|---:|---|"]
    for row in completed:
        duration = "—" if row["duration_seconds"] is None else f"{row['duration_seconds']:.3f}"
        score = "—" if row["automatic"]["score"] is None else str(row["automatic"]["score"])
        diagnosis = row["diagnosis"]
        if isinstance(diagnosis, list):
            diagnosis = ", ".join(diagnosis) if diagnosis else "Sin defectos observados"
        elif diagnosis is None:
            diagnosis = "Sin entrega"
        lines.append(f"| [{row['id']}]({row['id']}/attempt-result.json) | {diagnosis} | {score} | {duration} | {row['http_calls']} | {row['termination']['status']} |")
    lines += ["", "Duración medida desde turn/start hasta terminación; excluye preparación y controles posteriores.",
              "Los directorios conservan entradas, conversación y evidencia parcial; no hay reintentos del coordinador.",
              "Los costos monetarios no están reportados por la CLI. No se infiere un costo cero.",
              "El límite de esta tanda no fija el presupuesto de futuras tareas."]
    if task_name == "idempotency":
        lines += ["", "HTTP cuenta peticiones del agente. Cada intento incluye además dos HTTP iniciales del incidente, registrados por separado.",
                  "El timeout del historial es una pérdida de entrega simulada; no es una exclusión por infraestructura."]
    if task_name == "concurrency":
        lines += ["", "HTTP cuenta las peticiones del agente. El historial inicial usa 7 HTTP en A y 6 en B/C, contabilizados aparte.",
                  "Los 412 son resultados puntuables del ejercicio, no exclusiones por infraestructura."]
    if task_name == "pagination":
        lines += ["", "HTTP cuenta las peticiones del agente; el recorrido original usa tres HTTP adicionales por intento.",
                  "Omisiones, duplicados y respuestas 400 del ejercicio se puntúan; no se excluyen como infraestructura."]
    if task_name == "resume_regression":
        lines += ["", f"Protocolo: {capability['protocol_version']}", "",
                  "| Intento | Entrega | Evaluación semántica | Presupuesto agotado |",
                  "|---|---|---|---|"]
        for row in completed:
            lines.append(f"| {row['id']} | {row['delivery_status']} | {row['semantic_evaluation_status']} | {row['budget_exhausted']} |")
        lines += ["", "Capacidad regression_design; rúbrica propia, sin sumar estas notas a api_diagnosis.",
                  "HTTP y duración del agente describen solo exploración. Los replays limpios de la regresión",
                  "se ejecutan después del turno y se conservan por separado en cada sesión."]
    if stop_reason:
        lines += ["", stop_reason]
    (output / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if len(completed) == len(plan) else 1
