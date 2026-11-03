"""Harbor runs shell commands in Docker. Only the host-side Codex CLI authenticates."""
import asyncio
import json
import os
import re
import shutil
import subprocess
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from harbor.agents.base import BaseAgent

MODEL = "gpt-6-astra"
EFFORT = "xhigh"
CODEX = shutil.which("codex")
SHELL = {
    "type": "function", "name": "shell",
    "description": "Run a shell command in the task container from /work. "
                   "SQLite and Python are installed. Files persist between calls.",
    "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}},
                    "required": ["command"], "additionalProperties": False},
}
DISABLED = ("shell_tool", "apps", "plugins", "remote_plugin", "memories", "hooks", "multi_agent",
            "multi_agent_v2", "browser_use", "computer_use", "image_generation", "view_image",
            "skill_search", "tool_suggest", "goals", "request_permissions_tool",
            "send_message_to_user_async", "unbounded_connection_retries", "code_mode")


class Protocol:
    def __init__(self, process, incoming, outgoing):
        self.process = process
        self.incoming = incoming
        self.outgoing = outgoing
        self.sequence = 0

    async def send(self, message):
        raw = json.dumps(message, ensure_ascii=False).encode() + b"\n"
        self.outgoing.write(raw)
        self.process.stdin.write(raw)
        await self.process.stdin.drain()

    async def read(self):
        raw = await self.process.stdout.readline()
        if not raw:
            raise RuntimeError("Codex app-server closed stdout; see stderr.log")
        self.incoming.write(raw)
        return json.loads(raw)

    async def request(self, method, params):
        self.sequence += 1
        await self.send({"id": self.sequence, "method": method, "params": params})
        async with asyncio.timeout(75):
            while True:
                msg = await self.read()
                if msg.get("id") == self.sequence and "method" not in msg:
                    if "error" in msg:
                        raise RuntimeError(f"{method}: {msg['error']}")
                    return msg["result"]
                if "id" in msg and "method" in msg:
                    raise RuntimeError(f"Unexpected Codex request: {msg['method']}")


@asynccontextmanager
async def server(logs):
    original = Path.home()
    with tempfile.TemporaryDirectory(prefix="micro1-codex-") as temp:
        home = Path(temp).resolve()
        config = home / ".codex"
        config.mkdir(mode=0o700)
        (config / "auth.json").symlink_to(original / ".codex/auth.json")
        work = home / "workspace"
        work.mkdir()
        policy = home / "isolation.sb"
        blocked = [Path(__file__).resolve().parents[1], original / ".agents", original / ".codex/memories_v2",
                   original / ".codex/sessions", original / ".codex/archived_sessions", original / ".codex/skills",
                   original / ".codex/plugins", original / ".codex/config.toml", original / ".codex/AGENTS.md"]
        policy.write_text("(version 1)\n(allow default)\n" + "".join(
            f"(deny file-read* (subpath {json.dumps(str(path))}))\n" for path in blocked))
        prefix = ["sandbox-exec", "-f", str(policy)]
        private = Path(__file__).resolve().parent / "criteria.md"
        if subprocess.run([*prefix, "/usr/bin/head", "-c", "1", private],
                          capture_output=True).returncode == 0:
            raise RuntimeError("Codex can read private criteria during isolation probe")
        flags = {"web_search": "disabled", "project_doc_max_bytes": 0, "features.skip_host_skill_discovery": True,
                 **{f"features.{name}": False for name in DISABLED}}
        command = [*prefix, CODEX, "app-server", "--stdio"]
        for key, value in flags.items():
            command += ["-c", f"{key}={json.dumps(value)}"]
        with ((logs / "server.jsonl").open("xb", buffering=0) as incoming,
              (logs / "client.jsonl").open("xb", buffering=0) as outgoing,
              (logs / "stderr.log").open("xb") as stderr):
            process = await asyncio.create_subprocess_exec(
                *command, cwd=work, env={"HOME": str(home), "CODEX_HOME": str(config),
                                        "PATH": os.environ["PATH"], "TMPDIR": str(home)},
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=stderr, limit=16*1024*1024)
            try:
                rpc = Protocol(process, incoming, outgoing)
                await rpc.request("initialize", {"clientInfo": {"name": "sqlite_pilot", "version": "1"},
                                                 "capabilities": {"experimentalApi": True}})
                await rpc.send({"method": "initialized", "params": {}})
                yield rpc, work
            finally:
                process.stdin.close()
                try:
                    await asyncio.wait_for(process.wait(), 5)
                except TimeoutError:
                    process.kill()
                    await process.wait()
                for rollout in config.glob("sessions/**/rollout-*.jsonl"):
                    shutil.copyfile(rollout, logs / rollout.name)


async def available(rpc):
    models = await rpc.request("model/list", {"limit": 100, "includeHidden": True})
    model = next((m for m in models["data"] if m["model"] == MODEL), {})
    if EFFORT not in {v["reasoningEffort"] for v in model.get("supportedReasoningEfforts", [])}:
        raise RuntimeError(f"Codex did not list {MODEL}/{EFFORT}")
    return model


class SQLiteCodex(BaseAgent):
    @staticmethod
    def name():
        return "sqlite-codex"

    def version(self):
        return subprocess.check_output([CODEX, "--version"], text=True).strip()

    async def setup(self, environment):
        prep = await environment.exec("chmod 1777 /work && chmod 700 /logs", user="root")
        probe = await environment.exec(
            "test ! -e /tests && test ! -e /solution && test ! -r /logs/agent && "
            "test ! -S /var/run/docker.sock && test -w /work && sqlite3 -version && python --version && "
            "ls -1 /work && sqlite3 -readonly ledger.sqlite 'SELECT count(*) FROM invoices'", cwd="/work", user="nobody")
        if prep.return_code or probe.return_code:
            raise RuntimeError(f"Docker isolation preflight: {prep} {probe}")
        (self.logs_dir / "docker-preflight.txt").write_text(probe.stdout or "")

    async def run(self, instruction, environment, context):
        if (self.model_name or "").split("/")[-1] != MODEL:
            raise ValueError(f"Unexpected Harbor model: {self.model_name}")
        # A fresh local CLI home has no previous threads or MCP configuration.
        async with server(self.logs_dir) as (rpc, work):
            await available(rpc)
            start = await rpc.request("thread/start", {
                "model": MODEL, "allowProviderModelFallback": False, "cwd": str(work), "environments": [],
                "runtimeWorkspaceRoots": [], "selectedCapabilityRoots": [], "historyMode": "legacy",
                "ephemeral": False, "approvalPolicy": "never", "sandbox": "read-only",
                "baseInstructions": "Use the provided tool to complete the task. "
                                    "The tool runs in /work, which contains README.md.",
                "developerInstructions": "", "config": {"model_reasoning_effort": EFFORT}, "dynamicTools": [SHELL]})
            thread = start["thread"]
            if (start["model"] != MODEL or start["reasoningEffort"] != EFFORT or thread["environments"] != []
                    or start.get("instructionSources") or thread.get("turns") or thread.get("forkedFromId")
                    or thread.get("parentThreadId") or start.get("runtimeWorkspaceRoots")):
                raise RuntimeError("Codex session identity or isolation check failed; see server.jsonl")
            tid = thread["id"]
            servers = await rpc.request("mcpServerStatus/list", {"threadId": tid})
            if servers["data"] or servers.get("nextCursor"):
                raise RuntimeError("Unexpected MCP servers; see server.jsonl")
            context.metadata = {"thread": tid, "model": start["model"], "effort": start["reasoningEffort"]}
            await rpc.request("turn/start", {"threadId": tid, "model": MODEL, "effort": EFFORT,
                "environments": [], "runtimeWorkspaceRoots": [], "input": [{"type": "text", "text": instruction}]})
            while True:
                msg = await rpc.read()
                method, p = msg.get("method"), msg.get("params", {})
                if method == "item/tool/call":
                    if p["threadId"] != tid or p["tool"] != "shell" or p.get("namespace"):
                        raise RuntimeError(f"Unexpected tool call: {p['tool']}")
                    reply = await environment.exec(p["arguments"]["command"], cwd="/work", user="nobody", timeout_sec=90)
                    body = json.dumps(reply.model_dump(), ensure_ascii=False)
                    await rpc.send({"id": msg["id"], "result": {"success": reply.return_code == 0,
                                   "contentItems": [{"type": "inputText", "text": body}]}})
                elif "id" in msg and method:
                    raise RuntimeError(f"Unexpected client request: {method}")
                elif method == "item/completed" and p["item"].get("type") == "agentMessage":
                    (self.logs_dir / "answer.md").write_text(p["item"]["text"])
                elif method == "thread/tokenUsage/updated":
                    usage = p["tokenUsage"]["total"]
                    context.n_input_tokens = usage["inputTokens"]
                    context.n_cache_tokens = usage["cachedInputTokens"]
                    context.n_output_tokens = usage["outputTokens"]
                elif method == "turn/completed":
                    if p["turn"]["status"] != "completed":
                        raise RuntimeError(f"Codex turn: {p['turn'].get('error')}")
                    answer = self.logs_dir / "answer.md"
                    if answer.exists() and not await environment.is_file("/work/submission.sql"):
                        blocks = re.findall(r"^\x60{3}sql[^\S\n]*\n(.*?)^\x60{3}[^\S\n]*$", answer.read_text(),
                                            flags=re.I | re.M | re.S)
                        if len(blocks) == 1:
                            extracted = self.logs_dir / "sql-from-answer.sql"
                            extracted.write_text(blocks[0])
                            await environment.upload_file(extracted, "/work/submission.sql")
                    return


if __name__ == "__main__":
    # Query the live catalogue without starting a thread or sending a model turn.
    import sys

    async def check():
        path = Path(sys.argv[1])
        path.mkdir(parents=True, exist_ok=False)
        async with server(path) as (rpc, _):
            print(json.dumps(await available(rpc), ensure_ascii=False, indent=2))

    asyncio.run(check())
