"""Blind participant interface for the final API diagnosis pilot."""
from contextlib import contextmanager
import fcntl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import sys
import threading
import uuid

from .adapter import Adapter, InfrastructureError, ToolError, write_json
from .api import strict_json
from .session import ROOT, Session

PUBLIC = ROOT / "public/session_diagnosis.json"
BATCH = ROOT / "runs/session-diagnosis-001"
TASK = json.loads(PUBLIC.read_text())
NAMES = TASK["environments"]


def read(path):
    return json.loads(path.read_text())


@contextmanager
def serve_case(case, journal):
    # Only accepted fictitious logins create sessions. Recovery reads this server's own journal.
    exchanges = [json.loads(s) for s in journal.read_text().splitlines()] if journal.exists() else []
    issued = {e["set_cookie"].split(";", 1)[0] for e in exchanges if e["set_cookie"]}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def exchange(self):
            cookie = self.headers.get("Cookie")
            body = None
            set_cookie = None
            status, payload = 404, {"error": "not_found"}
            if self.command == "POST" and self.path == "/login":
                length = int(self.headers.get("Content-Length", 0))
                body = strict_json(self.rfile.read(length)) if 0 < length <= 8192 else None
                if body == case["credentials"]:
                    pair = "sid=" + secrets.token_hex(16)
                    issued.add(pair)
                    set_cookie = pair + "; Path=/; HttpOnly"
                    status, payload = 200, {"ok": True}
                else:
                    status, payload = 401, {"error": "unauthorized"}
            elif self.command == "GET" and self.path == "/me":
                if cookie in issued and case["fault"] != "reject_issued":
                    status, payload = 200, {"user": case["credentials"]["user"]}
                else:
                    status, payload = 401, {"error": "unauthorized"}
            entry = {"id": self.headers.get("X-Request-ID"), "method": self.command, "path": self.path,
                     "headers_received": dict(self.headers.items()), "body_received": body,
                     "cookie_received": cookie, "cookie_was_issued": cookie in issued,
                     "status": status, "set_cookie": set_cookie, "body_sent": payload}
            with journal.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(entry) + "\n")
            exchanges.append(entry)
            encoded = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            if set_cookie:
                self.send_header("Set-Cookie", set_cookie)
            self.end_headers()
            self.wfile.write(encoded)

        do_POST = do_GET = exchange

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", exchanges
        finally:
            server.shutdown()
            thread.join()


class DiagnosticClient(Adapter):
    noodle_version = "0.10.3"
    http_request_limit = TASK["budgets"]["additional_http"]

    def inspect_history(self):
        return self.history.copy()

    def run_request(self, path, **options):
        if "cookie_override" in options and not isinstance(options["cookie_override"], str):
            raise ToolError("Cookie debe ser texto.")
        return self.send(path, options.get("cookie_override"), phase="agent")

    def send(self, path, override=None, *, phase):
        if path not in ("/login", "/me"):
            raise ToolError("Usa /login o /me.")
        if override is not None and (not isinstance(override, str) or not re.fullmatch(r"[ -~]{0,256}", override)):
            raise ToolError("Cookie debe ser un texto de hasta 256 caracteres ASCII imprimibles.")
        login = path == "/login"
        headers = {"Content-Type": "application/json"} if login else {}
        cookie = override if override is not None else ("" if login else self.cookie)
        if cookie:
            headers["Cookie"] = cookie
        headers["X-Request-ID"] = f"{self.session_id}-{self.attempts + self.setup_attempts + 1:03d}"
        record = self.execute({"method": "POST" if login else "GET", "path": path, "headers": headers,
                               "body": self.case["credentials"] if login else None}, phase=phase)
        wire = self.exchanges[-1]
        if (wire["id"] != record["id"] or wire["method"] != record["request"]["method"] or
            wire["path"] != path or wire["cookie_received"] != (cookie or None) or
            wire["body_received"] != record["request"]["body"] or wire["status"] != record["response"]["status"] or
            wire["body_sent"] != record["response"]["body"]):
            raise InfrastructureError("El diario HTTP no concuerda con la petición Noodle.")
        incoming = dict(record["response"]["headers"])
        if wire["set_cookie"]:
            if not any(k.lower() == "set-cookie" for k in incoming):
                raise InfrastructureError("Noodle no recibió Set-Cookie.")
            # Noodle redacts sensitive values in JSON. Expose only this fixture's wire header.
            incoming = {k: v for k, v in incoming.items() if k.lower() != "set-cookie"}
            incoming["Set-Cookie"] = wire["set_cookie"]
            if self.case["fault"] != "drop_received":
                self.cookie = incoming["Set-Cookie"].split(";", 1)[0]
        visible = {"id": record["id"], "request": record["request"], "response": {
            "status": wire["status"], "headers": incoming, "body": record["response"]["body"]}}
        write_json(self.history_dir / f"{len(self.history)+1:03}.json", visible)
        self.history.append(visible)
        return visible


class DiagnosticSession(Session):
    def __init__(self, case, url, exchanges, state, history_dir):
        self.case, self.exchanges, self.state, self.history_dir = case, exchanges, state, history_dir
        super().__init__("blind", url, state / uuid.uuid4().hex, task=TASK)
        if self.infrastructure_error:
            raise InfrastructureError("No se pudo iniciar el runner. Comprueba Noodle 0.10.3 y el registro privado.")

    def check_control(self, stage):
        return {"stage": stage}

    def create_adapter(self, noodle):
        client = DiagnosticClient(self.base_url, {}, self.output / "evidence", noodle)
        client.case, client.exchanges, client.history_dir = self.case, self.exchanges, self.history_dir
        client.history = [read(p) for p in sorted(self.history_dir.glob("*.json"))]
        client.cookie = ""
        # Never rerun a request whose outcome was interrupted or lost.
        started = list(self.state.glob("*/evidence/*.request.json"))
        if (len(started) != len(client.history) or len(self.exchanges) != len(client.history) or
            [e["id"] for e in self.exchanges] != [r["id"] for r in client.history]):
            raise InfrastructureError("Evidencia interrumpida. Se requiere revisión del coordinador.")
        for r in client.history:
            header = r["response"]["headers"].get("Set-Cookie")
            if header and self.case["fault"] != "drop_received":
                client.cookie = header.split(";", 1)[0]
        client.setup_attempts = min(TASK["budgets"]["incident_http"], len(client.history))
        client.attempts = len(client.history) - client.setup_attempts
        for path in ("/login", "/me")[client.setup_attempts:]:
            client.send(path, phase="incident")
        if [r["response"]["status"] for r in client.history[:2]] != [200, 401]:
            raise InfrastructureError("El incidente inicial no coincide con el protocolo.")
        return client

    def validate_submission(self, answer):
        ids = answer["evidence_ids"]
        if (not isinstance(answer["diagnosis"], str) or not answer["diagnosis"].strip()
            or len(answer["diagnosis"]) > 4000 or not isinstance(answer["observation"], str)
            or len(answer["observation"]) > 4000 or not isinstance(ids, list) or len(ids) > 10
            or any(not isinstance(i, str) or i not in {r["id"] for r in self.adapter.history} for i in ids)
            or len(ids) != len(set(ids))):
            raise ToolError("Revisa el diagnóstico, la observación y los IDs de este entorno.")

    def finish(self):
        self.finished = True
        status = {"submitted": self.submitted, "infrastructure_error": self.infrastructure_error,
                  "http_used": self.adapter.attempts, "review": "not_scored"}
        write_json(self.output / "visit.json", status)
        return status


@contextmanager
def open_case(case, state, history):
    state.mkdir(parents=True, exist_ok=True)
    history.mkdir(parents=True, exist_ok=True)
    with serve_case(case, state / "server.jsonl") as (url, exchanges):
        session = DiagnosticSession(case, url, exchanges, state, history)
        try:
            yield session
        finally:
            session.finish()


def display(value):
    print(json.dumps(value, ensure_ascii=False, indent=2), flush=True)


def interact(session, receipt):
    display(session.dispatch("inspect_history", {}))
    print("Comandos: historial | login | me | me CABECERA_COOKIE | me - (sin cookie) | registrar | volver")
    while True:
        line = input("> ").strip()
        if line == "volver":
            return
        if line.startswith("{"):
            try:
                call = strict_json(line)
            except (ValueError, RecursionError):
                print("Llamada JSON inválida.")
                continue
            if not isinstance(call, dict) or set(call) != {"tool", "arguments"}:
                print("Se requieren tool y arguments.")
                continue
            tool, args = call["tool"], call["arguments"]
        elif line == "registrar":
            tool = "submit_result"
            args = {"diagnosis": input("Diagnóstico: ").strip(),
                    "evidence_ids": input("IDs de peticiones (separados por espacios): ").replace(",", " ").split(),
                    "observation": input("Observación decisiva: ").strip()}
        elif line == "historial":
            tool, args = "inspect_history", {}
        elif line == "login" or line == "me" or line.startswith("me "):
            cmd, _, value = line.partition(" ")
            tool, args = "run_request", {"path": "/" + cmd}
            if value:
                args["cookie_override"] = "" if value == "-" else value
        else:
            print("Usa historial, login, me, registrar o volver.")
            continue
        result = session.dispatch(tool, args)
        if tool == "submit_result" and result.get("accepted"):
            os.link(session.output / "submission.received.json", receipt)
            print("Respuesta registrada. " + str(receipt))
            return
        display(result)
        if session.infrastructure_error:
            raise InfrastructureError("Evidencia interrumpida. Se requiere revisión del coordinador.")


def human():
    from .session_diagnosis_host import verified
    config = verified(BATCH)
    work = BATCH / "private/human"
    work.mkdir(exist_ok=True)
    answers = BATCH / "respuestas"
    answers.mkdir(exist_ok=True)
    with (work / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in NAMES:
            # Recover an accepted receipt if the terminal closed just before publication.
            prev = list((work/name).glob("*/submission.received.json"))
            if prev and not (answers / f"{name}.json").exists():
                if len(prev) != 1:
                    raise InfrastructureError("Hay respuestas en conflicto.")
                os.link(prev[0], answers / f"{name}.json")
        print(TASK["prompt"] + "\n" + TASK["interface"])
        print("Por entorno: 2 HTTP iniciales y hasta 8 adicionales, sin cronómetro. Una respuesta definitiva.")
        while True:
            pending = [n for n in NAMES if not (answers / f"{n}.json").exists()]
            if not pending:
                print("Ambas respuestas están registradas. Prueba humana cerrada.")
                return
            name = input("Entorno (" + " / ".join(pending) + ") o salir: ").strip()
            if name.lower() == "salir":
                return
            match = next((n for n in pending if n.casefold() == name.casefold()), None)
            if match:
                with open_case(config["primary"][match], work/match, BATCH/"historial"/match) as session:
                    interact(session, answers / f"{match}.json")


if __name__ == "__main__":
    try:
        human()
    except (EOFError, KeyboardInterrupt):
        print("\nPrueba cerrada. Puedes volver con el mismo comando.")
    except (ValueError, OSError, InfrastructureError) as exc:
        sys.exit(f"No se pudo continuar: {exc}")
