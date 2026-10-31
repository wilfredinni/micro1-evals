import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pilot.adapter import InfrastructureError
from pilot.codex_runner import (CONFIG, EFFORT, MODEL, isolation_paths, sandbox_profile,
                                start_parameters, verify_filesystem_isolation, verify_start)
from pilot.session import ROOT


class IsolationTests(unittest.TestCase):
    def test_only_public_dynamic_tools_and_no_environment(self):
        params = start_parameters("/tmp/empty-agent-workspace")
        self.assertEqual(params["environments"], [])
        self.assertEqual(params["runtimeWorkspaceRoots"], [])
        self.assertTrue(params["ephemeral"])
        self.assertFalse(params["allowProviderModelFallback"])
        self.assertEqual(params["model"], "gpt-6-astra")
        self.assertEqual(params["config"]["model_reasoning_effort"], "xhigh")
        self.assertEqual({t["name"] for t in params["dynamicTools"]},
                         {"inspect_request", "run_request", "submit_result"})
        for feature in ("apps", "plugins", "memories", "shell_tool", "hooks", "multi_agent"):
            self.assertFalse(CONFIG[f"features.{feature}"])

    def test_fail_closed_on_inherited_context_or_model_change(self):
        clean = {"model": MODEL, "reasoningEffort": EFFORT, "instructionSources": [],
                 "thread": {"environments": [], "ephemeral": True,
                            "forkedFromId": None, "parentThreadId": None}}
        verify_start(clean)
        bad = []
        for key, value in [("model", "different-model"), ("reasoningEffort", "low"),
                           ("instructionSources", ["/private/AGENTS.md"])]:
            bad.append({**clean, key: value})
        for key, value in [("environments", [{"cwd": "/"}]), ("environments", None),
                           ("ephemeral", False), ("forkedFromId", "parent"), ("parentThreadId", "parent")]:
            item = copy.deepcopy(clean)
            item["thread"][key] = value
            bad.append(item)
        for result in bad:
            with self.subTest(result=result), self.assertRaises(InfrastructureError):
                verify_start(result)

    def test_profile_protects_repository_and_saved_context(self):
        profile = sandbox_profile()
        self.assertIn(str(ROOT.resolve()), profile)
        for item in ("sessions", "archived_sessions", "memories", "AGENTS.md", "AGENTS.override.md"):
            self.assertIn(item, profile)
        self.assertNotIn("auth.json", profile)

    def test_all_linked_worktrees_and_shared_git_have_real_denial(self):
        paths = isolation_paths()
        with tempfile.TemporaryDirectory() as directory:
            profile = Path(directory) / "isolation.sb"
            profile.write_text(sandbox_profile(paths))
            denied = verify_filesystem_isolation(profile, paths)
        for worktree in paths["worktrees"]:
            self.assertIn(str(Path(worktree) / "pilot/evaluation.py"), denied)
            self.assertIn(worktree, sandbox_profile(paths))
        self.assertIn(str(Path(paths["git_common_dir"]) / "HEAD"), denied)

    def test_git_inventory_failure_is_not_silent_fallback(self):
        with patch("pilot.codex_runner.subprocess.run", side_effect=OSError("git unavailable")):
            with self.assertRaises(InfrastructureError):
                isolation_paths()


if __name__ == "__main__":
    unittest.main()
