"""Trusted runner for isolated model turns on the frozen HTTP diagnosis task."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import uuid

from .adapter import InfrastructureError, write_json
from .codex_runner import CLI_VERSION, EFFORT, MODEL, Client, execute_turn, instructions_for, preflight
from .session_diagnosis import BATCH, NAMES, TASK, open_case, read
from .session_diagnosis_host import verified
from .session import ROOT

RUN = BATCH / "private/model-gpt-6-astra-xhigh-001"


@contextmanager
def blind_client(directory):
    original = Path(os.environ.get("CODEX_HOME", Path.home()/".codex")).resolve()
    with TemporaryDirectory(prefix="api-diagnosis-") as temp:
        home, workspace = Path(temp)/"cli", Path(temp)/"workspace"
        home.mkdir(mode=0o700)
        workspace.mkdir()
        # Use the CLI's existing login without copying credentials or inheriting its chat database.
        (home/"auth.json").symlink_to(original/"auth.json")
        probes = [BATCH/"respuestas"/f"{n}.json" for n in NAMES]
        probes.append(BATCH/"private/cases.json")
        probes.extend(p for p in (original/"history.jsonl", original/"session_index.jsonl") if p.is_file())
        client = Client(directory, workspace, instructions_for(TASK), codex_home=home, private_probes=probes)
        try:
            pre = preflight(client, workspace, TASK)
            th = pre["thread"]
            if th.get("turns") != [] or th.get("cliVersion") != "0.166.0" or pre.get("runtimeWorkspaceRoots") != []:
                raise InfrastructureError("Unexpected thread history, version, or workspace roots")
            write_json(directory/"preflight.json", pre)
            yield client, th["id"]
        finally:
            client.close()


def run_one(case, name, directory):
    directory.mkdir(parents=True, exist_ok=False)
    metadata = {"environment": name, "model": MODEL, "effort": EFFORT, "budgets": TASK["budgets"]}
    try:
        with blind_client(directory) as (client, thread_id):
            metadata["thread_id"] = thread_id
            with open_case(case, directory/"fixture", directory/"visible") as session:
                task = {k: v for k, v in TASK.items() if k != "tools"}
                task.update(environment=name, initial_history=session.dispatch("inspect_history", {}))
                write_json(directory/"turn-input.json", task)
                write_json(directory/"turn-start.json", {"utc": datetime.now(timezone.utc).isoformat()})
                termination = execute_turn(client, session, thread_id, task, metadata, time_limit=None)
                result = {"termination": termination, "metadata": metadata, "submission": session.answer,
                          "http_used": session.adapter.attempts}
                if termination["status"] not in ("completed", "no_submission", "budget_exhausted"):
                    raise InfrastructureError(str(termination))
    except Exception as exc:
        write_json(directory/"infrastructure.json", {"error": str(exc), "metadata": metadata})
        raise
    write_json(directory/"result.json", result)
    return result


def main(stage):
    config = verified(BATCH)
    review = read(ROOT/"reports/session-diagnosis-001/human-assisted.json")
    if not all(any(r["environment"] == n and r["demonstrated"] for r in review["cases"]) for n in NAMES):
        raise InfrastructureError("Human gate is not satisfied")
    if subprocess.check_output(["codex", "--version"], text=True).strip() != CLI_VERSION:
        raise InfrastructureError("Unexpected Codex CLI version")
    if stage == "preflight":
        directory = RUN/"preflight"/uuid.uuid4().hex
        directory.mkdir(parents=True)
        with blind_client(directory):
            pass
        return
    if stage not in ("primary", "reserved"):
        raise ValueError("Invalid stage")
    if stage == "reserved":
        decision = read(RUN/"primary-review.json")
        if not decision["activate_confirmation"]:
            raise ValueError("Confirmation not activated")
    for name, case in config[stage].items():
        directory = RUN/stage/name
        if (directory/"result.json").is_file():
            continue
        run_one(case, name, directory)
        print(f"{stage} {name} completed", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
