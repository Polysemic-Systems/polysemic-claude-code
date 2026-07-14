from __future__ import annotations

import json
import subprocess
import sys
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


class QuestionGateTests(unittest.TestCase):
    def test_claude_compatible_event_injects_context(self) -> None:
        output = invoke({"hook_event_name": "UserPromptSubmit", "prompt": "Build it"})
        hook_output = output["hookSpecificOutput"]
        self.assertEqual(hook_output["hookEventName"], "UserPromptSubmit")
        self.assertIn("Do not ask the user for facts", hook_output["additionalContext"])
        self.assertIn("at most three", hook_output["additionalContext"])
        self.assertIn("three deaths", hook_output["additionalContext"])

    def test_gemini_event_injects_silent_context(self) -> None:
        output = invoke({"hook_event_name": "BeforeAgent", "prompt": "Build it"})
        self.assertTrue(output["suppressOutput"])
        self.assertIn("additionalContext", output["hookSpecificOutput"])

    def test_unknown_or_malformed_input_is_a_noop(self) -> None:
        self.assertEqual(invoke({"hook_event_name": "Other"}), {})
        self.assertEqual(invoke("not-json", raw=True), {})


if __name__ == "__main__":
    unittest.main()
