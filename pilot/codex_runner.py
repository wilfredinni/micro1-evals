"""Trusted coordinator for a fresh Codex CLI app-server session."""

import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
import tomllib

from .adapter import InfrastructureError, write_json
from .api import serve
from .session import ROOT, Session, public_task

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
}


def command():
    result = ["codex", "app-server", "--stdio"]
    for key, value in CONFIG.items():
        result += ["-c", f"{key}={json.dumps(value)}"]
    config_path = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "config.toml"
    if config_path.exists():
        user_config = tomllib.loads(config_path.read_text(encoding="utf-8"))
        # Empty TOML tables merge; explicitly disable every configured host MCP.
        for server in user_config.get("mcp_servers", {}):
            if not re.fullmatch(r"[A-Za-z0-9_-]+", server):
                raise InfrastructureError("Cannot safely override this host MCP name")
            result += ["-c", f"mcp_servers.{server}.enabled=false"]
    return result


def sandbox_profile():
    codex_directory = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
    blocked = [ROOT.resolve(), codex_directory / "sessions", codex_directory / "archived_sessions",
               codex_directory / "memories", codex_directory / "skills", codex_directory / "plugins"]
    lines = ["(version 1)", "(allow default)"]
    for path in blocked:
        lines.append(f"(deny file-read* (subpath {json.dumps(str(path))}))")
    for name in ("AGENTS.md", "AGENTS.override.md"):
        lines.append(f"(deny file-read* (literal {json.dumps(str(codex_directory / name))}))")
    return "\n".join(lines) + "\n"


def start_parameters(cwd):
    return {"model": MODEL, "allowProviderModelFallback": False,
            "cwd": str(cwd), "environments": [], "runtimeWorkspaceRoots": [],
            "selectedCapabilityRoots": [], "ephemeral": True,
            "approvalPolicy": "never", "sandbox": "read-only",
            "baseInstructions": INSTRUCTIONS, "developerInstructions": "",
            "config": {"model_reasoning_effort": EFFORT},
            "dynamicTools": [{"type": "function", "name": tool["name"],
                              "description": tool["description"], "inputSchema": tool["parameters"]}
                             for tool in public_task()["tools"]]}


def verify_start(result):
    thread = result["thread"]
    if (result.get("model") != MODEL or result.get("reasoningEffort") != EFFORT
            or thread.get("environments") != [] or not thread.get("ephemeral")
            or thread.get("forkedFromId") or thread.get("parentThreadId")
            or result.get("instructionSources") != []):
        raise InfrastructureError("Codex did not confirm a fresh, isolated session with the requested model/effort")


class Client:
    def __init__(self, directory, cwd):
        self.directory = Path(directory)
        self.events = queue.Queue()
        self.sequence = 0
        self.log = (self.directory / "codex-rpc.jsonl").open("x", encoding="utf-8")
        self.stderr = (self.directory / "codex-stderr.log").open("x", encoding="utf-8")
        if not shutil.which("sandbox-exec"):
            raise InfrastructureError("This runner requires macOS sandbox-exec for filesystem isolation")
        profile = Path(cwd) / "isolation.sb"
        profile.write_text(sandbox_profile(), encoding="utf-8")
        probe = subprocess.run(["sandbox-exec", "-f", str(profile), "/bin/cat", str(ROOT / "pilot" / "evaluation.py")],
                               capture_output=True, timeout=10)
        if probe.returncode == 0 or probe.stdout:
            raise InfrastructureError("Filesystem isolation probe failed")
        write_json(self.directory / "isolation.json", {"profile": sandbox_profile(), "config": CONFIG,
                                                       "base_instructions": INSTRUCTIONS,
                                                       "private_file_read_blocked": True})
        # Keep existing auth location, but omit parent chat IDs and arbitrary env context.
        env = {k: v for k, v in os.environ.items() if k in {
            "HOME", "CODEX_HOME", "PATH", "TMPDIR", "USER", "LOGNAME", "SHELL",
            "SSL_CERT_FILE", "SSL_CERT_DIR"}}
        self.process = subprocess.Popen(["sandbox-exec", "-f", str(profile), *command()], cwd=cwd, env=env,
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

    def send(self, message):
        self.log.write(json.dumps({"direction": "to_codex", "message": message}, ensure_ascii=False) + "\n")
        self.log.flush()
        self.process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.process.stdin.flush()

    def receive(self, timeout=30):
        try:
            message = self.events.get(timeout=timeout)
        except queue.Empty as exc:
            raise InfrastructureError("Codex transport did not respond during preflight") from exc
        if message is None or "reader_error" in message:
            raise InfrastructureError("Codex app-server disconnected; inspect codex-stderr.log")
        self.log.write(json.dumps({"direction": "from_codex", "message": message}, ensure_ascii=False) + "\n")
        self.log.flush()
        return message

    def request(self, method, params):
        self.sequence += 1
        identifier = self.sequence
        self.send({"id": identifier, "method": method, "params": params})
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            message = self.receive(timeout=max(0.1, deadline - time.monotonic()))
            if message.get("id") == identifier and "method" not in message:
                if "error" in message:
                    raise InfrastructureError(f"{method}: {message['error']}")
                return message["result"]
            if "id" in message and "method" in message:
                self.send({"id": message["id"], "error": {"code": -32601, "message": "No such client capability"}})
        raise InfrastructureError(f"Codex preflight deadline: {method}")

    def close(self):
        self.process.stdin.close()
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
        self.process.stdout.close()
        self.log.close()
        self.stderr.close()


def preflight(client, cwd):
    client.request("initialize", {"clientInfo": {"name": "noodle_pilot", "version": "1.0"},
                                  "capabilities": {"experimentalApi": True}})
    client.send({"method": "initialized", "params": {}})
    result = client.request("thread/start", start_parameters(cwd))
    verify_start(result)
    servers = client.request("mcpServerStatus/list", {"threadId": result["thread"]["id"]})
    if servers.get("nextCursor") or any(
        s.get("runtimeStatus") != "disabled" or s.get("tools") or s.get("resources") or s.get("resourceTemplates")
        for s in servers.get("data", [])
    ):
        raise InfrastructureError("Unexpected MCP servers in evaluated session")
    result["mcp_preflight"] = servers
    return result


def run_codex(variant, output, preflight_only=False):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    version = subprocess.run(["codex", "--version"], capture_output=True, text=True, timeout=10, check=True).stdout.strip()
    if version != CLI_VERSION:
        raise InfrastructureError(f"This isolation configuration was checked with {CLI_VERSION}; found {version}")
    client = None
    session = None
    metadata = {"model": MODEL, "reasoning_effort": EFFORT, "codex_cli_version": version,
                "model_calls": None, "model_cost_usd": None, "model_tokens": None,
                "authentication": "ChatGPT subscription", "agent_turns": 0,
                "cost_note": "Subscription usage; CLI does not report a per-run monetary cost."}
    try:
        with tempfile.TemporaryDirectory(prefix="noodle-agent-") as cwd:
            client = Client(output, cwd)
            result = preflight(client, cwd)
            write_json(output / "preflight.json", result)
            if preflight_only:
                return {"status": "preflight_passed", "model": MODEL, "effort": EFFORT, "generation_started": False}
            thread_id = result["thread"]["id"]
            metadata["codex_thread_id"] = thread_id
            task = {k: v for k, v in public_task().items() if k != "tools"}
            write_json(output / "agent-input.json", task)
            with serve(variant == "A") as url:
                session = Session(variant, url, output / "session")
                session.model_metadata = metadata
                if session.infrastructure_error:
                    return session.finish()
                parameters = {"threadId": thread_id, "model": MODEL, "effort": EFFORT,
                              "environments": [], "runtimeWorkspaceRoots": [],
                              "input": [{"type": "text", "text": json.dumps(task, ensure_ascii=False)}]}
                client.sequence += 1
                turn_request_id = client.sequence
                client.send({"id": turn_request_id, "method": "turn/start", "params": parameters})
                metadata["agent_turns"] = 1
                started = time.monotonic()
                while True:
                    message = client.receive(timeout=None)
                    method = message.get("method")
                    params = message.get("params", {})
                    if message.get("id") == turn_request_id and "error" in message:
                        raise InfrastructureError(f"turn/start: {message['error']}")
                    if method == "item/tool/call":
                        if params.get("threadId") != thread_id or params.get("namespace"):
                            raise InfrastructureError("Unexpected tool-call routing")
                        tool = params.get("tool")
                        if tool not in {t["name"] for t in public_task()["tools"]}:
                            raise InfrastructureError("Unexpected tool outside the adapter")
                        tool_result = session.dispatch(tool, params.get("arguments"))
                        client.send({"id": message["id"], "result": {
                            "contentItems": [{"type": "inputText", "text": json.dumps(tool_result, ensure_ascii=False)}],
                            "success": "error" not in tool_result}})
                    elif "id" in message and method:
                        client.send({"id": message["id"], "error": {"code": -32601, "message": "Capability unavailable"}})
                        raise InfrastructureError(f"Unexpected client capability requested: {method}")
                    elif method == "thread/tokenUsage/updated":
                        metadata["model_tokens"] = params.get("tokenUsage")
                    elif method == "turn/completed":
                        metadata["turn_status"] = params.get("turn", {}).get("status")
                        if metadata["turn_status"] != "completed":
                            session.infrastructure_error = "Codex turn did not complete: " + json.dumps(params.get("turn", {}).get("error"))
                        break
                metadata["agent_duration_seconds"] = time.monotonic() - started
                return session.finish()
    except (InfrastructureError, OSError, subprocess.SubprocessError, KeyboardInterrupt) as exc:
        write_json(output / "runner-error.json", {"status": "infrastructure_error", "error": str(exc), "metadata": metadata})
        if session and not session.finished:
            session.infrastructure_error = str(exc) or "Coordinator interrupted"
            return session.finish()
        return {"status": "infrastructure_error", "reason": str(exc), "automatic": {"score": None, "max_score": 8}}
    finally:
        if client:
            client.close()
