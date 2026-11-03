import io
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pilot.adapter import InfrastructureError
from pilot.session_diagnosis import human, open_case, read
from pilot.session_diagnosis_host import freeze, validate, verified


class BlindSessionTests(unittest.TestCase):
    def test_frozen_pair_public_http_and_human_receipts(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "batch"
            freeze(root)
            validate(root)
            config = verified(root)
            self.assertEqual({c["fault"] for c in config["primary"].values()}, {"drop_received", "reject_issued"})
            users = [c["credentials"]["user"] for pair in config.values() for c in pair.values()]
            self.assertEqual(len(set(users)), 4)
            out = io.StringIO()
            # Disposable human UI smoke, including invalid JSON, bad IDs, a guess and a resume.
            with patch("pilot.session_diagnosis.BATCH", root), redirect_stdout(out):
                with patch("builtins.input", side_effect=["Bruma", "{bad", "me", "volver", "salir"]):
                    human()
                with patch("builtins.input", side_effect=["Bruma", "registrar", "guess", "not-an-id", "",
                          "registrar", "guess", "", "", "Duna", "registrar", "guess", "", "uncertain"]):
                    human()
                with patch("builtins.input", side_effect=AssertionError("closed session reopened")):
                    human()
            for n in config["primary"]:
                self.assertEqual(read(root/"respuestas"/f"{n}.json")["evidence_ids"], [])
            self.assertEqual(len(list((root/"historial/Bruma").glob("*.json"))), 3)
            self.assertEqual(len(list((root/"historial/Duna").glob("*.json"))), 2)
            self.assertNotIn("reject_issued", out.getvalue())
            self.assertNotIn("drop_received", out.getvalue())
            self.assertFalse((root/"private/reserved").exists())
            with (root/"private/cases.json").open("a") as f:
                f.write(" ")
            with self.assertRaises(InfrastructureError):
                verified(root)

    def test_resume_budget_is_per_environment_and_still_allows_submission(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)/"batch"
            freeze(root)
            case = verified(root, require_reference=False)["primary"]["Bruma"]
            state, history = root/"private/test", root/"history"
            with open_case(case, state, history) as session:
                first = session.dispatch("inspect_history", {})
                for _ in range(4):
                    self.assertNotIn("error", session.dispatch("run_request", {"path": "/me"}))
            with open_case(case, state, history) as session:
                self.assertEqual(session.dispatch("inspect_history", {})[:2], first)
                self.assertIn("error", session.dispatch("run_request", {"path": "/me", "cookie_override": None}))
                for _ in range(4):
                    self.assertNotIn("error", session.dispatch("run_request", {"path": "/me", "cookie_override": ""}))
                limit = session.dispatch("run_request", {"path": "/me"})
                self.assertEqual(limit["error"]["type"], "budget_exhausted")
                self.assertEqual(len(session.exchanges), 10)
                record = {"diagnosis": "diagnóstico de prueba", "evidence_ids": [first[0]["id"]], "observation": "x"}
                self.assertTrue(session.dispatch("submit_result", record)["accepted"])
                self.assertIn("error", session.dispatch("submit_result", record))
