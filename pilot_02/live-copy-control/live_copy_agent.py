"""Use the existing authenticated Codex transport with tools in the public task container."""
import json

from pilot_02.codex_agent import EFFORT, MODEL, SHELL, SQLiteCodex, available, server

TOOL = {**SHELL, "description": "Run a shell command in /app in the task container. "
                                "Python is installed. Files in /app/answer persist between calls."}


class LiveCopyAgent(SQLiteCodex):
    @staticmethod
    def name():
        return "live-copy-codex"

    async def setup(self, environment):
        protect = await environment.exec("chmod 700 /logs", user="root")
        if protect.return_code:
            raise RuntimeError(f"Could not isolate trial logs: {protect}")
        probe = await environment.exec(
            "set -eu; test ! -e /tests; test ! -e /solution; test ! -r /logs/agent; "
            "test ! -e /var/run/docker.sock; test ! -e /private; "
            "test ! -e /app/answer/scenario.json; test -r /app/preview.py; "
            "test \"$(ls -A /app)\" = \"$(printf 'answer\\npreview.py')\"; "
            "python -c \"import tempfile; f=tempfile.TemporaryFile(dir='/app/answer'); "
            "f.write(b'probe'); f.seek(0); assert f.read() == b'probe'\"; "
            "id; ls -Al /app; echo 'Private paths unavailable; answer write/read probe passed.'",
            cwd="/app", user="nobody", timeout_sec=10)
        if probe.return_code:
            raise RuntimeError(f"Public environment preflight failed: {probe}")
        (self.logs_dir / "isolation.txt").write_text(probe.stdout)

    async def run(self, instruction, environment, context):
        if self.model_name != f"openai/{MODEL}":
            raise ValueError(f"Unexpected Harbor model: {self.model_name}")
        async with server(self.logs_dir) as (rpc, work):
            await available(rpc)
            start = await rpc.request("thread/start", {
                "model": MODEL, "allowProviderModelFallback": False, "cwd": str(work),
                "environments": [], "runtimeWorkspaceRoots": [], "selectedCapabilityRoots": [],
                "historyMode": "legacy", "ephemeral": False, "approvalPolicy": "never",
                "sandbox": "workspace-write", "baseInstructions": "Complete the public task using the provided tool.",
                "developerInstructions": "", "config": {"model_reasoning_effort": EFFORT}, "dynamicTools": [TOOL]})
            thread = start["thread"]
            if (start["model"] != MODEL or start["reasoningEffort"] != EFFORT or thread["environments"] != []
                    or start.get("instructionSources") or thread.get("turns") or thread.get("forkedFromId")
                    or thread.get("parentThreadId") or start.get("runtimeWorkspaceRoots")):
                raise RuntimeError("Unexpected session provenance; see server.jsonl")
            tid = thread["id"]
            mcp = await rpc.request("mcpServerStatus/list", {"threadId": tid})
            if mcp["data"] or mcp.get("nextCursor"):
                raise RuntimeError("Unexpected MCP servers; see server.jsonl")
            context.metadata = {"thread": tid, "model": start["model"], "effort": start["reasoningEffort"]}
            await rpc.request("turn/start", {"threadId": tid, "model": MODEL, "effort": EFFORT,
                "environments": [], "runtimeWorkspaceRoots": [], "input": [{"type": "text", "text": instruction}]})
            while True:
                msg = await rpc.read()
                method, params = msg.get("method"), msg.get("params", {})
                if method == "item/tool/call":
                    if params["threadId"] != tid or params["tool"] != "shell" or params.get("namespace"):
                        raise RuntimeError(f"Unexpected tool request: {params}")
                    result = await environment.exec(params["arguments"]["command"], cwd="/app", user="nobody",
                                                    timeout_sec=90)
                    await rpc.send({"id": msg["id"], "result": {"success": result.return_code == 0,
                        "contentItems": [{"type": "inputText", "text": json.dumps(result.model_dump())}]}})
                elif "id" in msg and method:
                    raise RuntimeError(f"Unexpected client request: {method}")
                elif method == "item/completed":
                    item = params["item"]
                    if item.get("type") == "agentMessage" and item.get("phase") == "final_answer":
                        (self.logs_dir / "final-answer.txt").write_text(item["text"])
                elif method == "thread/tokenUsage/updated":
                    usage = params["tokenUsage"]["total"]
                    context.n_input_tokens = usage["inputTokens"]
                    context.n_cache_tokens = usage["cachedInputTokens"]
                    context.n_output_tokens = usage["outputTokens"]
                elif method == "turn/completed":
                    if params["turn"]["status"] != "completed":
                        raise RuntimeError(f"Codex turn failed: {params['turn'].get('error')}")
                    return
