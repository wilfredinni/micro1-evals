"""Reuse the validated single-turn Codex transport; grade the actual sidecar-observed deployment."""
import importlib
import json
from pathlib import Path
from harbor.verifier.base import BaseVerifier
from harbor.models.verifier.result import VerifierResult

LiveCopyAgent = importlib.import_module("pilot_02.live-copy-control.live_copy_agent").LiveCopyAgent


class OrdersAgent(LiveCopyAgent):
    @staticmethod
    def name():
        return "orders-cutover-codex"

    async def setup(self, environment):
        result = await environment.exec("chmod 700 /logs", user="root")
        if result.return_code:
            raise RuntimeError(str(result))
        probe = await environment.exec(
            "set -eu; test ! -e /tests; test ! -e /solution; test ! -r /logs/agent; "
            "test ! -e /signals; test ! -e /audit; test ! -e /judge; test ! -r /app/supervisor.py; "
            'test -z "${ORDERS_LAB_ADMIN_SECRET:-}"; test ! -e /run/secrets/audit-pass; '
            "test ! -e /var/run/docker.sock; test -w /submission/orders.py; test -w /handoff; "
            "id; ls -A /submission; curl -fsS http://api:8080/health; "
            "psql \"$SOURCE_READ_DSN\" -Atc 'SELECT count(*) FROM orders'; "
            "psql \"$TARGET_READ_DSN\" -Atc 'SELECT count(*) FROM orders'", cwd="/app", user="nobody")
        if probe.return_code:
            raise RuntimeError(f"Public workspace isolation/readiness failed: {probe}")
        (self.logs_dir/"isolation.txt").write_text(probe.stdout)


class LiveVerifier(BaseVerifier):
    async def verify(self):
        logs = self.trial_paths.verifier_dir
        logs.mkdir(exist_ok=True, parents=True)
        status = await self.environment.service_exec(service="observer",command="test -e /handoff/request",user="root")
        if status.return_code == 1:
            detail = {"passed":False,"reason":"no live deployment requested","infrastructure_error":False}
            (logs/"detail.json").write_text(json.dumps(detail,indent=2)+"\n")
        else:
            if status.return_code:
                raise RuntimeError(str(status))
            completed = await self.environment.service_exec(service="observer",user="root",
                command="for i in $(seq 1 350); do test ! -f /audit/detail.json || exit 0; sleep .2; done; exit 1",
                timeout_sec=75)
            if completed.return_code:
                raise RuntimeError("Private observer did not finish the deployment window")
            await self.environment.service_download_dir(source_dir="/audit",target_dir=logs,service="observer")
            detail = json.loads((logs/"detail.json").read_text())
            if detail.get("infrastructure_error"):
                raise RuntimeError(f"Independent observer failed: {detail['infrastructure_error']}")
        reward=int(bool(detail["passed"]))
        (logs/"reward.txt").write_text(str(reward)+"\n")
        return VerifierResult(rewards={"cutover":reward})
