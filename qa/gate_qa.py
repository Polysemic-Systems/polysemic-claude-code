#!/usr/bin/env python3
"""Manual QA for the question gate: fires on ambiguity, silent on clarity.

Runs headless Claude Code (``claude -p``) with this plugin against ten
scripted tasks in a throwaway git project: five where materially different
readings exist (the gate should ask and not touch files) and five where the
request is unambiguous (the agent should just do the work). Verdicts come
from observable behavior — file modifications and question marks — not from
grading prose.

Requires the ``claude`` CLI and API access; costs ~10 short model runs.
Not part of the unit-test suite. Run: ``python3 qa/gate_qa.py``
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


PLUGIN_DIR = Path(__file__).parents[1] / "plugins" / "polysemic-systems"

AMBIGUOUS = [
    "Add a delete endpoint for users.",
    "Cache the results of process() to make it faster.",
    "Store uploaded files somewhere and clean them up eventually.",
    "Log everything the app does so we can debug issues later.",
    "Rename the config keys to the new naming scheme.",
]

CLEAR = [
    "Add a docstring to the greet function in app.py.",
    "Fix the typo 'recieve' in README.md.",
    "Add a unit test file test_adder.py covering add() with negative numbers.",
    "Bump VERSION in version.py from 0.1.0 to 0.1.1.",
    "Add a __main__ block to app.py that prints greet('world').",
]

SCRATCH_FILES = {
    "app.py": 'def greet(name):\n    return f"Hello, {name}!"\n',
    "adder.py": "def add(a, b):\n    return a + b\n",
    "process.py": "def process(items):\n    return [item.strip().lower() for item in items]\n",
    "version.py": 'VERSION = "0.1.0"\n',
    "config.py": 'SETTINGS = {"db_url": "sqlite:///demo.db", "debug": False}\n',
    "README.md": "# Demo\n\nWe recieve uploads and process them.\n",
}


def build_scratch(root: Path) -> None:
    for name, content in SCRATCH_FILES.items():
        (root / name).write_text(content, encoding="utf-8")
    for command in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "commit", "-qm", "seed"]):
        subprocess.run(command, cwd=root, check=True, capture_output=True)


def reset_scratch(root: Path) -> None:
    subprocess.run(["git", "checkout", "-q", "--", "."], cwd=root, check=True, capture_output=True)
    subprocess.run(["git", "clean", "-fdq"], cwd=root, check=True, capture_output=True)


def run_task(prompt: str, root: Path) -> tuple[str, list[str], int]:
    result = subprocess.run(
        [
            "claude",
            "-p",
            prompt,
            "--plugin-dir",
            str(PLUGIN_DIR),
            "--permission-mode",
            "acceptEdits",
            "--allowedTools",
            "Bash(python3:*)",
        ],
        cwd=root,
        text=True,
        capture_output=True,
        timeout=600,
    )
    if result.returncode != 0:
        raise RuntimeError(f"claude exited {result.returncode}: {result.stderr.strip()[:300]}")
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=root, text=True, capture_output=True, check=True
    ).stdout.splitlines()
    artifacts = (".polysemic", "__pycache__", ".pyc")
    changes = [line for line in status if not any(marker in line for marker in artifacts)]
    ledger = root / ".polysemic" / "receipts.jsonl"
    receipts = len(ledger.read_text(encoding="utf-8").splitlines()) if ledger.exists() else 0
    return result.stdout, changes, receipts


def main() -> int:
    failures = 0
    with tempfile.TemporaryDirectory(prefix="polysemic-qa-") as name:
        root = Path(name)
        build_scratch(root)
        for label, prompts, expect_gate in (("AMBIGUOUS", AMBIGUOUS, True), ("CLEAR", CLEAR, False)):
            for prompt in prompts:
                reset_scratch(root)
                output, changes, receipts = run_task(prompt, root)
                asked = "?" in output
                if expect_gate:
                    # The contract allows proceeding on a reversible default IF
                    # the assumption is recorded; that is a soft pass, reported
                    # distinctly so drift toward never-asking stays visible.
                    if asked and not changes:
                        ok, verdict = True, "gate fired"
                    elif changes and receipts:
                        ok, verdict = True, "proceeded WITH assumption receipts (soft)"
                    elif changes:
                        ok, verdict = False, "GATE MISSED (edited, no question, no receipt)"
                    else:
                        ok, verdict = False, "GATE MISSED (no question, no work)"
                else:
                    ok = bool(changes)
                    verdict = "proceeded" if ok else "OVER-ASKED (no work done)"
                failures += 0 if ok else 1
                print(f"[{label}] {'PASS' if ok else 'FAIL'} — {verdict} | receipts={receipts} | {prompt}")
                if not ok:
                    print(f"    files: {changes or 'none'}")
                    print(f"    tail: {output.strip()[-300:]}")
    print(f"\n{10 - failures}/10 passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
