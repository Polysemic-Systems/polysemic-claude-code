from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "hooks" / "question_gate.py"


def invoke(payload: object, raw: bool = False) -> dict[str, object]:
    input_text = str(payload) if raw else json.dumps(payload)
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=input_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(result.stdout)


def record(
    receipt_argument: str, project_dir: Path, stdin_text: str | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--receipt", receipt_argument],
        input=stdin_text,
        text=True,
        capture_output=True,
        env={"CLAUDE_PROJECT_DIR": str(project_dir), "PATH": "/usr/bin:/bin"},
    )


class QuestionGateTests(unittest.TestCase):
    def test_claude_compatible_event_injects_context(self) -> None:
        output = invoke({"hook_event_name": "UserPromptSubmit", "prompt": "Build it"})
        hook_output = output["hookSpecificOutput"]
        self.assertEqual(hook_output["hookEventName"], "UserPromptSubmit")
        self.assertIn("Do not ask the user for facts", hook_output["additionalContext"])
        self.assertIn("at most three", hook_output["additionalContext"])
        self.assertIn("three deaths", hook_output["additionalContext"])

    def test_context_carries_receipt_instructions_in_shell_safe_form(self) -> None:
        output = invoke({"hook_event_name": "UserPromptSubmit", "prompt": "Build it"})
        context = output["hookSpecificOutput"]["additionalContext"]
        self.assertIn("--receipt -", context)
        self.assertIn("<<'POLYSEMIC_RECEIPT'", context)
        self.assertIn(str(SCRIPT.resolve()), context)
        self.assertIn(".polysemic/receipts.jsonl", context)
        self.assertIn("never leave the machine", context)

    def test_context_basis_list_matches_validator(self) -> None:
        from importlib import util

        spec = util.spec_from_file_location("question_gate", SCRIPT)
        module = util.module_from_spec(spec)
        spec.loader.exec_module(module)
        context = module.context()
        self.assertIn("|".join(module.ASSUMPTION_BASES), context)

    def test_gemini_event_injects_silent_context(self) -> None:
        output = invoke({"hook_event_name": "BeforeAgent", "prompt": "Build it"})
        self.assertTrue(output["suppressOutput"])
        self.assertIn("additionalContext", output["hookSpecificOutput"])

    def test_unknown_or_malformed_input_is_a_noop(self) -> None:
        self.assertEqual(invoke({"hook_event_name": "Other"}), {})
        self.assertEqual(invoke("not-json", raw=True), {})


class ReceiptTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.project = Path(self._tmp.name)
        self.ledger = self.project / ".polysemic" / "receipts.jsonl"

    def test_question_receipt_appends_one_timestamped_line(self) -> None:
        result = record('{"kind":"question","question":"Soft or hard delete?"}', self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.ledger), result.stdout)
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        receipt = json.loads(lines[0])
        self.assertEqual(receipt["kind"], "question")
        self.assertIn("ts", receipt)

    def test_stdin_receipt_preserves_apostrophes_byte_for_byte(self) -> None:
        question = "What's the user's retention window? Don't guess."
        raw = json.dumps({"kind": "question", "question": question})
        result = record("-", self.project, stdin_text=raw)
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads(self.ledger.read_text(encoding="utf-8"))
        self.assertEqual(receipt["question"], question)

    def test_each_kind_round_trips_and_lines_accumulate(self) -> None:
        receipts = [
            '{"kind":"question","question":"Which retention policy?"}',
            '{"kind":"decision","answer":"30 days","action":"TTL sweep nightly"}',
            '{"kind":"assumption","assumption":"UTC timestamps","basis":"repository-derived"}',
        ]
        for raw in receipts:
            result = record("-", self.project, stdin_text=raw)
            self.assertEqual(result.returncode, 0, result.stderr)
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), len(receipts))
        for line in lines:
            json.loads(line)

    def test_ledger_is_private_to_the_user(self) -> None:
        record('{"kind":"question","question":"Q?"}', self.project)
        self.assertEqual(stat.S_IMODE(self.ledger.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.ledger.parent.stat().st_mode), 0o700)

    def test_malformed_receipts_fail_visibly_and_write_nothing(self) -> None:
        rejected = [
            "not-json",
            '"just a string"',
            '{"kind":"telemetry","question":"?"}',
            '{"kind":"retirement","retired":"old assumption"}',
            '{"kind":"question"}',
            '{"kind":"question","question":"   "}',
            '{"kind":"decision","answer":"yes"}',
            '{"kind":"assumption","assumption":"x","basis":"vibes"}',
            json.dumps({"kind": "question", "question": "q" * 9000}),
        ]
        for raw in rejected:
            result = record("-", self.project, stdin_text=raw)
            self.assertEqual(result.returncode, 2, raw[:80])
            self.assertIn("polysemic receipt", result.stderr)
        self.assertFalse(self.ledger.exists())

    def test_symlinked_ledger_paths_are_refused(self) -> None:
        target = self.project / "elsewhere"
        target.mkdir()
        (self.project / ".polysemic").symlink_to(target)
        result = record('{"kind":"question","question":"Q?"}', self.project)
        self.assertEqual(result.returncode, 2)
        self.assertIn("symlink", result.stderr)
        self.assertEqual(list(target.iterdir()), [])

        (self.project / ".polysemic").unlink()
        (self.project / ".polysemic").mkdir(mode=0o700)
        victim = self.project / "victim.txt"
        victim.write_text("untouched\n", encoding="utf-8")
        self.ledger.symlink_to(victim)
        result = record('{"kind":"question","question":"Q?"}', self.project)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(victim.read_text(encoding="utf-8"), "untouched\n")

    def test_wrong_usage_exits_nonzero(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--receipt"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage", result.stderr)


if __name__ == "__main__":
    unittest.main()
