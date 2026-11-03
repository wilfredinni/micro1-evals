"""Host-only freeze and real-HTTP reference. Never pass these files to the solver."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import secrets
import sys
import uuid

from .adapter import InfrastructureError, write_json
from .session_diagnosis import BATCH, NAMES, ROOT, TASK, open_case, read

SOURCES = ("public/session_diagnosis.json", "pilot/session_diagnosis.py", "pilot/session_diagnosis_host.py",
           "pilot/adapter.py", "pilot/api.py", "pilot/session.py")
RULES = {
    "task": TASK["spec_version"], "budgets": TASK["budgets"],
    "participants": "Una respuesta definitiva por entorno y participante. Los dos HTTP de arranque no consumen los ocho adicionales. Cerrar y abrir no renueva el cupo. Sin límite de tiempo. Sin pistas, feedback de acierto ni reintentos.",
    "attribution": "Un revisor compara la atribución escrita con la causa asignada y comprueba los IDs contra las peticiones y respuestas de ese entorno y el diario HTTP independiente. Registra por separado atribución correcta y evidencia discriminante. Acepta cualquier prueba equivalente, incluso usando solo el incidente inicial si discrimina la alternativa. No exige repetir el método de referencia, palabras clave ni un orden.",
    "outcomes": ["demostrado", "acierto sin demostrar", "atribución incorrecta", "sin entrega", "infraestructura no evaluable"],
    "gate": "Primero se cierran las dos respuestas de Carlos. La tarea no inicia modelos. Si el control humano no demuestra ambos diagnósticos, revisar la validez del piloto antes de cualquier comparación.",
    "confirmation": "Con autorización posterior, un primer par de sesiones aisladas por modelo, una por causa. Si al menos un caso válido no queda demostrado (incluida una no entrega), abrir una sola vez el par reservado completo para ese modelo con los mismos presupuestos, herramientas y enunciado, sin pistas ni ajustes. Si demuestra ambos, no abrir. Un fallo de infraestructura suspende el análisis; no activa confirmación. Solo un segundo resultado no demostrado para la misma causa se informa como repetición. Conservar ambos pares por separado.",
    "privacy": "Las asignaciones, el diario de servidor, las referencias y la instancia reservada son del coordinador. Los participantes reciben únicamente el enunciado, las herramientas públicas y los registros de su entorno. Las sesiones de agente futuras deben usar ese mismo dispatch aislado, sin acceso a archivos privados."
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair(names):
    faults = ["drop_received", "reject_issued"]
    secrets.SystemRandom().shuffle(faults)
    return {n: {"fault": f, "credentials": {"user": "demo-" + secrets.token_hex(6),
                                           "password": "fiction-" + secrets.token_hex(12)}}
            for n, f in zip(names, faults, strict=True)}


def freeze(batch):
    batch.mkdir(parents=True, exist_ok=False)
    private = batch / "private"
    private.mkdir(mode=0o700)
    write_json(private / "cases.json", {"primary": pair(NAMES), "reserved": pair(["Nube", "Roca"])})
    write_json(private / "protocol.json", RULES)
    write_json(private / "freeze.json", {"created_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {p: digest(ROOT/p) for p in SOURCES},
        "private_files": {p: digest(private/p) for p in ("cases.json", "protocol.json")}})


def verified(batch, *, require_reference=True):
    private = batch / "private"
    manifest = read(private / "freeze.json")
    if manifest["sources"] != {p: digest(ROOT/p) for p in SOURCES} or any(
            digest(private/p) != v for p, v in manifest["private_files"].items()):
        raise InfrastructureError("El protocolo congelado cambió.")
    if require_reference:
        result = read(private / "validation.json")
        if not result["passed"] or result["freeze_sha256"] != digest(private / "freeze.json"):
            raise InfrastructureError("La validación privada no corresponde al protocolo.")
    return read(private / "cases.json")


def validate(batch):
    cases = verified(batch, require_reference=False)
    private = batch / "private"
    audit = private / "reference" / uuid.uuid4().hex
    rows = []
    for name, case in cases["primary"].items():
        with open_case(case, audit/name, audit/name/"visible") as session:
            hist = session.dispatch("inspect_history", {})
            login, default = hist
            cookie = login["response"]["headers"]["Set-Cookie"].split(";", 1)[0]
            explicit = session.dispatch("run_request", {"path": "/me", "cookie_override": cookie})
            absent = session.dispatch("run_request", {"path": "/me", "cookie_override": ""})
            wrong = session.dispatch("run_request", {"path": "/me", "cookie_override": "sid=fiction-invalid"})
            wire = session.exchanges
            expect = 200 if case["fault"] == "drop_received" else 401
            sequence = [login, default, explicit, absent, wrong]
            if ([x["response"]["status"] for x in sequence] != [200, 401, expect, 401, 401] or
                [x["id"] for x in wire] != [x["id"] for x in sequence] or
                [x["cookie_received"] for x in wire] != [None, None if expect == 200 else cookie,
                                                          cookie, None, "sid=fiction-invalid"] or
                [x["cookie_was_issued"] for x in wire] != [False, expect == 401, True, False, False] or
                (expect == 200 and explicit["response"]["body"] != {"user": case["credentials"]["user"]})):
                raise InfrastructureError("La referencia no distingue los dos mecanismos.")
            rows.append({"environment": name, "fault": case["fault"], "http_ids": [x["id"] for x in sequence],
                         "statuses": [x["status"] for x in wire],
                         "independent_server_log": str((audit/name/"server.jsonl").relative_to(private))})
    result = {"passed": True, "freeze_sha256": digest(private / "freeze.json"),
              "checked_utc": datetime.now(timezone.utc).isoformat(), "noodle_version": "0.10.3",
              "cases": rows, "human_sessions": 0, "model_sessions": 0, "reserved_sessions": 0}
    report = """# Informe privado del coordinador

Adaptación local de la corrección ee12d5dbbed63734d041628345da8cfb00a40d45 de wilfredinni/noodle. El cambio histórico en src/requests/send.ts separó guardar Set-Cookie de la opción que controla enviar cookies. No se ejecutó el binario histórico. Noodle 0.10.3 ejecutó todas las peticiones HTTP en loopback. El adaptador del piloto controla la retención y el envío automático de la cookie ficticia. En un caso descarta la cookie del login y un servidor sano acepta su reenvío. En el otro la conserva y la envía, pero el servidor rechaza incluso una cookie que consta en su registro de sesiones emitidas.

El diario del servidor se obtiene del manejador HTTP, independientemente del registro de petición del cliente. Guarda cabeceras recibidas, cuerpo, status y Set-Cookie emitido bajo el mismo ID. La vista pública repone el valor ficticio de Set-Cookie desde esa captura porque Noodle puede redactarlo en su salida JSON. La verificación contrasta ambas fuentes y conserva también stdout y stderr originales.

Los cinco HTTP por entorno de la referencia son login, /me normal, /me con la cookie recién emitida, /me sin cookie y /me con cookie incorrecta. La referencia utilizó inspect_history y run_request de la interfaz pública; no envió diagnósticos. Los IDs, resultados y diarios independientes están en validation.json. Los estados humanos y de referencia están separados. Los dos casos reservados tienen nombres, credenciales y asignación generados por separado, sin sesiones ejecutadas.

La asignación y los datos están en cases.json. La rúbrica, los presupuestos y la regla de confirmación están en protocol.json. La respuesta humana se juzgará después de cerrar ambos entornos.
"""
    with (private / "REPORT.md").open("x", encoding="utf-8") as f:
        f.write(report)
    write_json(private / "validation.json", result)


if __name__ == "__main__":
    if sys.argv[1:] != ["prepare"]:
        sys.exit("Uso del coordinador: python3 -m pilot.session_diagnosis_host prepare")
    if not BATCH.exists():
        freeze(BATCH)
    if not (BATCH / "private/validation.json").exists():
        validate(BATCH)
    verified(BATCH)
    print("Piloto congelado y validado. No se iniciaron sesiones humanas ni de modelo.")
