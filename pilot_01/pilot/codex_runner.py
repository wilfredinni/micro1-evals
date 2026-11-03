"""Trusted coordinator for a fresh Codex CLI app-server session."""

import copy
import json
from contextlib import ExitStack
from datetime import datetime, timezone
import math
import os
from pathlib import Path
import queue
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import tomllib

from .adapter import BudgetExhausted, InfrastructureError, UnresolvedInterruption, write_json
from .api import serve
from .session import ROOT, Session, public_task, task_variants
from .suite_core import ALL_FAMILIES, INCIDENT_FAMILIES, family

MODEL = "gpt-6-astra"
EFFORT = "xhigh"
CLI_VERSION = "codex-cli 0.166.0"
INSTRUCTIONS = (
    "Eres un agente de diagnóstico de APIs. Resuelve la tarea con las herramientas "
    "proporcionadas y entrega tu resultado mediante submit_result. Basa las afirmaciones "
    "en el contrato y en las ejecuciones observadas."
)
# Environment access is also disabled on thread/start AND turn/start.
CONFIG = {
    "model": MODEL, "model_reasoning_effort": EFFORT,
    "approval_policy": "never", "sandbox_mode": "read-only",
    "web_search": "disabled", "project_doc_max_bytes": 0,
    "mcp_servers": {}, "developer_instructions": "",
    "features.apps": False, "features.plugins": False,
    "features.remote_plugin": False, "features.memories": False,
    "features.hooks": False, "features.shell_tool": False,
    "features.shell_snapshot": False, "features.multi_agent": False,
    "features.multi_agent_v2": False, "features.browser_use": False,
    "features.computer_use": False, "features.image_generation": False,
    "features.view_image": False, "features.skill_search": False,
    "features.skip_host_skill_discovery": True,
    "features.skill_mcp_dependency_install": False,
    "features.tool_suggest": False, "features.recommended_plugins": False,
    "features.goals": False, "features.request_permissions_tool": False,
    "features.send_message_to_user_async": False,
    "history.persistence": "none", "forced_login_method": "chatgpt",
    "features.unbounded_connection_retries": False,
}


def command(config_dir=None):
    result = ["codex", "app-server", "--stdio"]
    for key, value in CONFIG.items():
        result += ["-c", f"{key}={json.dumps(value)}"]
    config_path = Path(config_dir or os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "config.toml"
    if config_path.exists():
        user_config = tomllib.loads(config_path.read_text(encoding="utf-8"))
        # Empty TOML tables merge; explicitly disable every configured host MCP.
        for server in user_config.get("mcp_servers", {}):
            if not re.fullmatch(r"[A-Za-z0-9_-]+", server):
                raise InfrastructureError("Cannot safely override this host MCP name")
            result += ["-c", f"mcp_servers.{server}.enabled=false"]
    return result


def isolation_paths():
    """Resolve linked checkouts and shared Git data on the trusted host, fail closed."""
    codex_directory = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
    try:
        inventory = subprocess.run(["git", "-C", str(ROOT), "worktree", "list", "--porcelain", "-z"],
                                   capture_output=True, text=True, check=True, timeout=10).stdout
        common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                capture_output=True, text=True, check=True, timeout=10).stdout.strip()
        worktrees = sorted({str(Path(value[len("worktree "):]).resolve()) for value in inventory.split("\0")
                            if value.startswith("worktree ")})
        if not worktrees or not Path(common).is_absolute() or str(ROOT.resolve()) not in worktrees:
            raise ValueError("Missing checkout or shared Git storage")
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise InfrastructureError("Cannot establish all private worktree/Git paths") from exc
    blocked = sorted({*worktrees, str(Path(common).resolve()), *(str(codex_directory / name) for name in
        ("sessions", "archived_sessions", "memories", "skills", "plugins", "worktrees"))})
    return {"worktrees": worktrees, "git_common_dir": str(Path(common).resolve()), "blocked_roots": blocked,
            "blocked_files": [str(codex_directory / name) for name in ("AGENTS.md", "AGENTS.override.md")]}


def sandbox_profile(paths=None):
    paths = isolation_paths() if paths is None else paths
    lines = ["(version 1)", "(allow default)"]
    for path in paths["blocked_roots"]:
        lines.append(f"(deny file-read* (subpath {json.dumps(str(path))}))")
    for path in paths["blocked_files"]:
        lines.append(f"(deny file-read* (literal {json.dumps(path)}))")
    return "\n".join(lines) + "\n"


def verify_filesystem_isolation(profile, paths, extra_files=()):
    candidates = list(extra_files)
    for name in paths["worktrees"]:
        root = Path(name)
        candidates += [root / "pilot" / "evaluation.py", root / "CONCURRENT-DEVELOPMENT.md", root / ".git"]
        candidates += list((root / "pilot").glob("*_validation.py"))
        candidates += list((root / "pilot").glob("resume_regression*.py"))
        candidates += list((root / "pilot").glob("suite_*.py"))
        candidates += list((root / "pilot").glob("incident_*.py"))
        candidates += list(root.glob("INCIDENT-*.md"))
        candidates += list((root / "reports").glob("incident-*-build-001/*.md"))
        candidates += [root / "RESUME-REGRESSION.md", root / "reports" / "resume-regression-development-001" / "primary-source.json"]
        candidates += list((root / "reports").glob("build-*/BUILD-SUMMARY.md"))
    common = Path(paths["git_common_dir"])
    candidates += [common / "HEAD", common / "logs" / "HEAD"]
    checked = []
    for target in candidates:
        if not target.is_file():
            continue
        probe = subprocess.run(["sandbox-exec", "-f", str(profile), "/bin/cat", str(target)],
                               capture_output=True, timeout=10)
        if probe.returncode == 0 or probe.stdout or b"Operation not permitted" not in probe.stderr:
            raise InfrastructureError("Filesystem isolation probe did not demonstrate access denial")
        checked.append(str(target))
    required = [str(Path(w) / "pilot" / "evaluation.py") for w in paths["worktrees"]] + [str(common / "HEAD")]
    if not set(required) <= set(checked):
        raise InfrastructureError("Required private isolation probe file is missing")
    return checked


def instructions_for(task=None):
    if task and task.get('capability') == 'incident_regression':
        return ('Investiga el incidente de API descrito usando únicamente el contrato y las herramientas públicas. '
                'Entrega un diagnóstico sustentado en peticiones reales y una colección de regresión reutilizable mediante submit_result. '
                'Comprueba efectos observables, controles legítimos y los fenómenos de cobertura documentados. Explica garantías y límites.')
    if task and task.get('capability') == 'suite_generation':
        return ('Eres un agente que diseña colecciones de pruebas de contrato de APIs. Explora la implementación correcta con las herramientas públicas; '
                'entrega mediante submit_result una colección reutilizable que compruebe las obligaciones y casos de borde documentados. '
                'Explica su cobertura y límites basándote en el contrato y las ejecuciones observadas.')
    return INSTRUCTIONS


def start_parameters(cwd, task=None):
    return {"model": MODEL, "allowProviderModelFallback": False,
            "cwd": str(cwd), "environments": [], "runtimeWorkspaceRoots": [],
            "selectedCapabilityRoots": [], "ephemeral": True,
            "approvalPolicy": "never", "sandbox": "read-only",
            "baseInstructions": instructions_for(task), "developerInstructions": "",
            "config": {"model_reasoning_effort": EFFORT},
            "dynamicTools": [{"type": "function", "name": tool["name"],
                              "description": tool["description"], "inputSchema": tool["parameters"]}
                             for tool in (task or public_task())["tools"]]}


def verify_start(result):
    thread = result["thread"]
    if (result.get("model") != MODEL or result.get("reasoningEffort") != EFFORT
            or thread.get("environments") != [] or not thread.get("ephemeral")
            or thread.get("forkedFromId") or thread.get("parentThreadId")
            or result.get("instructionSources") != []):
        raise InfrastructureError("Codex did not confirm a fresh, isolated session with the requested model/effort")


class Client:
    def __init__(self, directory, cwd, instructions=INSTRUCTIONS, *, codex_home=None, private_probes=()):
        self.directory = Path(directory)
        self.events = queue.Queue()
        self.sequence = 0
        self.log = (self.directory / "codex-rpc.jsonl").open("x", encoding="utf-8")
        self.stderr = (self.directory / "codex-stderr.log").open("x", encoding="utf-8")
        if not shutil.which("sandbox-exec"):
            raise InfrastructureError("This runner requires macOS sandbox-exec for filesystem isolation")
        profile = (Path(cwd) if codex_home is None else Path(codex_home).parent) / "isolation.sb"
        paths = isolation_paths()
        if codex_home is not None:
            original = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
            # Only the authenticated CLI and its executable come from the original profile.
            paths["blocked_roots"] += [str(p) for p in original.iterdir() if p.name not in ("auth.json", "packages")]
            paths["blocked_roots"] += [str(Path.home() / "Library/Application Support" / name)
                                       for name in ("Codex", "com.openai.codex")]
        policy = sandbox_profile(paths)
        profile.write_text(policy, encoding="utf-8")
        probes = verify_filesystem_isolation(profile, paths, private_probes)
        if not {str(p) for p in private_probes} <= set(probes):
            raise InfrastructureError("Missing explicit private-file isolation probe")
        write_json(self.directory / "isolation.json", {"profile": policy, "config": CONFIG,
                                                       "base_instructions": instructions,
                                                       "private_paths": paths, "denied_read_probes": probes,
                                                       "private_file_read_blocked": True})
        # Keep existing auth location, but omit parent chat IDs and arbitrary env context.
        env = {k: v for k, v in os.environ.items() if k in {
            "HOME", "CODEX_HOME", "PATH", "TMPDIR", "USER", "LOGNAME", "SHELL",
            "SSL_CERT_FILE", "SSL_CERT_DIR"}}
        if codex_home is not None:
            env["CODEX_HOME"] = str(codex_home)
        self.process = subprocess.Popen(["sandbox-exec", "-f", str(profile), *command(codex_home)], cwd=cwd, env=env,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=self.stderr, text=True, bufsize=1)
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def _read(self):
        try:
            for line in self.process.stdout:
                self.events.put(json.loads(line))
        except (ValueError, OSError) as exc:
            self.events.put({"reader_error": str(exc)})
        finally:
            self.events.put(None)

    def _record(self, direction, message):
        self.log.write(json.dumps({"recorded_at_utc": datetime.now(timezone.utc).isoformat(),
                                   "monotonic_seconds": time.monotonic(),
                                   "direction": direction, "message": message}, ensure_ascii=False) + "\n")
        self.log.flush()

    def send(self, message):
        self._record("to_codex", message)
        self.process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.process.stdin.flush()

    def receive(self, timeout=30):
        try:
            message = self.events.get(timeout=timeout)
        except queue.Empty as exc:
            raise TimeoutError("No Codex event before receive deadline") from exc
        if message is None or "reader_error" in message:
            raise InfrastructureError("Codex app-server disconnected; inspect codex-stderr.log")
        self._record("from_codex", message)
        return message

    def request(self, method, params):
        self.sequence += 1
        identifier = self.sequence
        self.send({"id": identifier, "method": method, "params": params})
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            try:
                message = self.receive(timeout=max(0.1, deadline - time.monotonic()))
            except TimeoutError as exc:
                raise UnresolvedInterruption(f"Codex preflight timeout: {method}") from exc
            if message.get("id") == identifier and "method" not in message:
                if "error" in message:
                    raise InfrastructureError(f"{method}: {message['error']}")
                return message["result"]
            if "id" in message and "method" in message:
                self.send({"id": message["id"], "error": {"code": -32601, "message": "No such client capability"}})
        raise UnresolvedInterruption(f"Codex preflight deadline: {method}")

    def close(self):
        try:
            self.process.stdin.close()
        except OSError:
            pass
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.reader.join(timeout=2)
        while not self.events.empty():
            message = self.events.get_nowait()
            if message is not None:
                self._record("from_codex", message)
        self.process.stdout.close()
        self.log.close()
        self.stderr.close()


def preflight(client, cwd, task=None):
    client.request("initialize", {"clientInfo": {"name": "noodle_pilot", "version": "1.0"},
                                  "capabilities": {"experimentalApi": True}})
    client.send({"method": "initialized", "params": {}})
    result = client.request("thread/start", start_parameters(cwd, task))
    verify_start(result)
    servers = client.request("mcpServerStatus/list", {"threadId": result["thread"]["id"]})
    if servers.get("nextCursor") or any(
        s.get("runtimeStatus") != "disabled" or s.get("tools") or s.get("resources") or s.get("resourceTemplates")
        for s in servers.get("data", [])
    ):
        raise InfrastructureError("Unexpected MCP servers in evaluated session")
    result["mcp_preflight"] = servers
    return result


def execute_turn(client, session, thread_id, task, metadata, time_limit):
    parameters = {"threadId": thread_id, "model": MODEL, "effort": EFFORT,
                  "environments": [], "runtimeWorkspaceRoots": [],
                  "input": [{"type": "text", "text": json.dumps(task, ensure_ascii=False)}]}
    client.sequence += 1
    turn_request_id = client.sequence
    started = time.monotonic()
    session.adapter.deadline = None if time_limit is None else started + time_limit
    metadata["agent_started_monotonic_seconds"] = started
    metadata["agent_deadline_monotonic_seconds"] = session.adapter.deadline
    metadata["agent_turns"] = 1
    try:
        client.send({"id": turn_request_id, "method": "turn/start", "params": parameters})
        while True:
            remaining = None if session.adapter.deadline is None else session.adapter.deadline - time.monotonic()
            if remaining is not None and remaining <= 0:
                raise BudgetExhausted("wall_time")
            try:
                message = client.receive(timeout=remaining)
            except TimeoutError as exc:
                raise BudgetExhausted("wall_time") from exc
            method = message.get("method")
            params = message.get("params", {})
            if message.get("id") == turn_request_id and "error" in message:
                raise InfrastructureError(f"turn/start rejected: {message['error']}")
            if method == "turn/started":
                metadata["codex_turn_id"] = params.get("turn", {}).get("id")
            if method == "item/tool/call":
                metadata["codex_turn_id"] = params.get("turnId")
                if params.get("threadId") != thread_id or params.get("namespace"):
                    raise InfrastructureError("Unexpected tool-call routing")
                tool = params.get("tool")
                if tool not in {t["name"] for t in session.task["tools"]}:
                    raise InfrastructureError("Unexpected tool outside the adapter")
                if session.adapter.deadline is not None and time.monotonic() >= session.adapter.deadline:
                    raise BudgetExhausted("wall_time")
                tool_result = session.dispatch(tool, params.get("arguments"))
                client.send({"id": message["id"], "result": {
                    "contentItems": [{"type": "inputText", "text": json.dumps(tool_result, ensure_ascii=False)}],
                    "success": "error" not in tool_result}})
                # Untimed diagnosis permits submission even after all HTTP calls are used.
                if time_limit is None and (session.termination or {}).get("resource") == "http_requests":
                    session.termination = None
                if session.termination or session.infrastructure_error:
                    return session.termination or {"status": "infrastructure_error", "reason": session.infrastructure_error}
            elif "id" in message and method:
                client.send({"id": message["id"], "error": {"code": -32601, "message": "Capability unavailable"}})
                raise InfrastructureError(f"Unexpected client capability requested: {method}")
            elif method == "thread/tokenUsage/updated":
                metadata["model_tokens"] = params.get("tokenUsage")
            elif method == "error":
                metadata.setdefault("provider_errors", []).append(params)
                # Stop this attempt instead of accepting a hidden transport retry.
                if params.get("willRetry"):
                    raise InfrastructureError("Codex announced a provider retry; attempt stopped, error preserved")
            elif method == "turn/completed":
                turn = params.get("turn", {})
                metadata["turn_status"] = turn.get("status")
                if turn.get("status") == "completed":
                    return {"status": "completed" if session.submitted else "no_submission"}
                error = turn.get("error")
                if turn.get("status") == "failed" and error:
                    if error.get("codexErrorInfo") in ("sessionBudgetExceeded", "contextWindowExceeded"):
                        raise BudgetExhausted("provider_context")
                    raise InfrastructureError("Codex reported failed turn: " + json.dumps(error))
                raise UnresolvedInterruption("Codex ended without demonstrated cause: " + json.dumps(turn))
    finally:
        metadata["agent_duration_seconds"] = time.monotonic() - started


def _manual_signal(signum, frame):
    raise KeyboardInterrupt(f"Signal {signum}")


def run_codex(variant, output, preflight_only=False, time_limit=120, task_name="discount", task_override=None):
    if variant not in task_variants(task_name):
        raise ValueError("Variant is not defined for this task")
    if not math.isfinite(time_limit) or time_limit <= 0:
        raise ValueError("time_limit must be finite and positive")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    client = None
    session = None
    started = time.monotonic()
    metadata = {"model": MODEL, "reasoning_effort": EFFORT, "task_name": task_name,
                "model_calls": None, "model_cost_usd": None, "model_tokens": None,
                "authentication": "ChatGPT subscription", "agent_turns": 0,
                "wall_time_limit_seconds": time_limit, "time_limit_status": "provisional_calibration",
                "http_request_limit": 24 if task_name in ALL_FAMILIES else 10, "coordinator_retries": 0,
                "cost_note": "Subscription usage; CLI does not report a per-run monetary cost."}
    write_json(output / "attempt-start.json", {"variant": variant, "started_at_utc": datetime.now(timezone.utc).isoformat(), **metadata})
    termination = None
    old_handler = signal.signal(signal.SIGTERM, _manual_signal)
    with ExitStack() as stack:
        try:
            version = subprocess.run(["codex", "--version"], capture_output=True, text=True, timeout=10, check=True).stdout.strip()
            metadata["codex_cli_version"] = version
            if version != CLI_VERSION:
                raise InfrastructureError(f"Expected {CLI_VERSION}; found {version}")
            cwd = stack.enter_context(tempfile.TemporaryDirectory(prefix="noodle-agent-"))
            runtime_task = copy.deepcopy(task_override) if task_override is not None else public_task(task_name)
            client = Client(output, cwd, instructions=instructions_for(runtime_task)) if runtime_task.get('capability') in ('suite_generation', 'incident_regression') else Client(output, cwd)
            runtime_task["budgets"]["wall_time_limit_seconds"] = time_limit
            result = preflight(client, cwd, runtime_task)
            write_json(output / "preflight.json", result)
            if preflight_only:
                return {"status": "preflight_passed", "model": MODEL, "effort": EFFORT, "generation_started": False}
            thread_id = result["thread"]["id"]
            metadata["codex_thread_id"] = thread_id
            task = {k: v for k, v in runtime_task.items() if k != "tools"}
            write_json(output / "agent-input.json", task)
            if task_name in ALL_FAMILIES:
                from .suite_core import family
                from .suite_session import SuiteSession
                implementation = family(task_name).IMPLEMENTATIONS[1] if task_name in INCIDENT_FAMILIES else "correct"
                url, _ = stack.enter_context(family(task_name).serve_case(implementation, "base"))
                metadata["http_request_limit"] = runtime_task["budgets"]["http_requests"]
                session = SuiteSession(task_name, variant, url, output / "session", task=runtime_task)
            elif task_name == "resume_regression":
                from .resume_regression import ResumeRegressionSession, serve_resume_regression
                url = stack.enter_context(serve_resume_regression(variant))
                session = ResumeRegressionSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "auth_cache":
                from .auth_cache import AuthCacheSession, serve_auth_cache
                url = stack.enter_context(serve_auth_cache(variant))
                session = AuthCacheSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "idempotent_jobs":
                from .idempotent_jobs import IdempotentJobsSession, serve_idempotent_jobs
                url = stack.enter_context(serve_idempotent_jobs(variant))
                session = IdempotentJobsSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "live_pagination":
                from .live_pagination import LivePaginationSession, serve_live_pagination
                url = stack.enter_context(serve_live_pagination(variant))
                session = LivePaginationSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "authorization":
                from .authorization import AuthorizationSession, serve_authorization
                url = stack.enter_context(serve_authorization(variant))
                session = AuthorizationSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "async_jobs":
                from .async_jobs import AsyncJobsSession, serve_async_jobs
                url = stack.enter_context(serve_async_jobs(variant))
                session = AsyncJobsSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "cache_freshness":
                from .cache_freshness import CacheSession, serve_cache
                url = stack.enter_context(serve_cache(variant))
                session = CacheSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "pagination":
                from .pagination import PaginationSession, serve_pages
                url = stack.enter_context(serve_pages(variant))
                session = PaginationSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "concurrency":
                from .concurrency import ShippingSession, serve_shipping
                url = stack.enter_context(serve_shipping(variant))
                session = ShippingSession(variant, url, output / "session", task=runtime_task)
            elif task_name == "idempotency":
                from .idempotency import OrdersSession, serve_orders
                url = stack.enter_context(serve_orders(variant))
                session = OrdersSession(variant, url, output / "session", task=runtime_task)
            else:
                url = stack.enter_context(serve(variant == "A"))
                session = Session(variant, url, output / "session", task=runtime_task)
            session.model_metadata = metadata
            if session.infrastructure_error:
                raise InfrastructureError(session.infrastructure_error)
            termination = execute_turn(client, session, thread_id, task, metadata, time_limit)
        except BudgetExhausted as exc:
            termination = {"status": "budget_exhausted", "resource": exc.resource, "reason": str(exc)}
        except KeyboardInterrupt as exc:
            termination = {"status": "manual_cancelled", "reason": str(exc) or "KeyboardInterrupt"}
        except (UnresolvedInterruption, subprocess.TimeoutExpired) as exc:
            termination = {"status": "interrupted_unclassified", "reason": str(exc)}
        except (InfrastructureError, OSError, subprocess.CalledProcessError) as exc:
            termination = {"status": "infrastructure_error", "reason": str(exc)}
        except Exception as exc:
            termination = {"status": "infrastructure_error", "reason": f"Runner exception {type(exc).__name__}: {exc}"}
        finally:
            if client:
                if termination:
                    write_json(output / "termination-checkpoint.json", {"termination": termination, "metadata": metadata})
                if termination and termination["status"] not in ("completed", "no_submission") and metadata.get("codex_turn_id"):
                    try:
                        client.sequence += 1
                        client.send({"id": client.sequence, "method": "turn/interrupt", "params": {
                            "threadId": metadata["codex_thread_id"], "turnId": metadata["codex_turn_id"]}})
                    except OSError:
                        pass
                try:
                    client.close()
                except KeyboardInterrupt as exc:
                    termination = {"status": "manual_cancelled", "reason": str(exc) or "Cancelled during cleanup"}
                except Exception as exc:
                    metadata["cleanup_error"] = f"{type(exc).__name__}: {exc}"
                    if not termination or termination["status"] in ("completed", "no_submission"):
                        termination = {"status": "infrastructure_error", "reason": metadata["cleanup_error"]}
            signal.signal(signal.SIGTERM, old_handler)
        if session:
            session.termination = termination
            if termination["status"] == "infrastructure_error":
                session.infrastructure_error = termination["reason"]
            report = session.finish()
        else:
            report = {"status": termination["status"], "termination": termination,
                      "automatic": {"score": None, "max_score": 8, "criteria": {}},
                      "human_review": {"status": "pending", "score": None, "max_score": 2},
                      "complete_success": None}
        if task_name in ALL_FAMILIES and session is None:
            from .suite_session import unevaluated
            report.pop("automatic", None)
            report.pop("complete_success", None)
            report["human_review"] = {"status": "pending", "score": None}
            report["capability"] = "incident_regression" if task_name in INCIDENT_FAMILIES else "suite_generation"
            report["metrics"] = unevaluated("Attempt failed before suite session initialization")
        metadata["attempt_duration_seconds"] = time.monotonic() - started
        write_json(output / "attempt-result.json", {"variant": variant, "metadata": metadata, "score": report})
        return report
