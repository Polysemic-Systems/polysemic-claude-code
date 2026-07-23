#!/usr/bin/env python3
"""Inject the Polysemic productive-ambiguity contract into an agent turn.

Doubles as the receipt recorder: ``question_gate.py --receipt -`` reads one
receipt as JSON from stdin, validates it, and appends it as a single JSON
line to ``.polysemic/receipts.jsonl`` under the project root (0600, symlinks
refused). Receipts are local evidence of what the gate asked and what was
decided; they never leave the machine. Malformed receipts are rejected with
a visible error and a non-zero exit, never silently dropped or repaired.
Receipts are read from stdin rather than argv so that quotes and newlines
in natural-language questions survive the shell byte-for-byte.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RECEIPT_DIR_NAME = ".polysemic"
RECEIPT_FILE_NAME = "receipts.jsonl"
RECEIPT_BYTE_LIMIT = 8192
ASSUMPTION_BASES = ("user-stated", "repository-derived", "convention-derived", "inferred")
REQUIRED_RECEIPT_FIELDS = {
    "question": ("question",),
    "decision": ("answer", "action"),
    "assumption": ("assumption", "basis"),
}


def context() -> str:
    script = Path(__file__).resolve()
    return f"""Polysemic question gate (apply before acting):
- Inspect the repository, supplied context, and available tools first. Do not ask the user for facts you can discover safely.
- Identify materially different readings of the request. A difference is material when it changes user-visible behavior, acceptance criteria, scope, API/data shape, security/privacy/retention, cost, or an irreversible/external action.
- If one of those choices requires user judgment and the answer is not already explicit, pause before implementation and ask. Bundle at most three high-value questions. Offer 2–3 concrete options when known, state the impact of each, and recommend a default when evidence supports one.
- Do not ask ceremonial questions. For low-risk, reversible details, choose a reasonable default, proceed, and state the significant assumption.
- Keep important assumptions attributable as user-stated, repository-derived, convention-derived, or inferred. Never present an inherited default as neutral fact.
- Leave receipts in .polysemic/receipts.jsonl (local only; they never leave the machine). Before asking a gate question, and again when the user rules or you proceed on a significant assumption, run:
  python3 "{script}" --receipt - <<'POLYSEMIC_RECEIPT'
  {{"kind":"question","question":"..."}}
  POLYSEMIC_RECEIPT
  Kinds: {{"kind":"question","question":"..."}} | {{"kind":"decision","answer":"...","action":"..."}} | {{"kind":"assumption","assumption":"...","basis":"user-stated|repository-derived|convention-derived|inferred"}}.
- For AI-system architecture work, check for the three deaths from evidence: Museum (no ambiguity metabolism), Amnesiac (no provenance or ontology memory), and Hoarder (no designed forgetting). Ask for missing operator facts before prescribing Digest, Strata, or Lethe; do not force all three.
- When newer user direction conflicts with an older assumption, retire the older assumption explicitly; stale context must not silently govern the work.
Digest the contradiction. Own the sediment. Bless the delete key."""


def response_for(payload: dict[str, Any]) -> dict[str, Any]:
    event = payload.get("hook_event_name")
    if event == "BeforeAgent":
        return {
            "hookSpecificOutput": {"additionalContext": context()},
            "suppressOutput": True,
        }
    if event in {"UserPromptSubmit", "SessionStart"}:
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": context(),
            }
        }
    return {}


class ReceiptError(ValueError):
    """A receipt that must be rejected visibly, never repaired silently."""


def validated_receipt(raw: str) -> dict[str, Any]:
    if len(raw.encode("utf-8", errors="replace")) > RECEIPT_BYTE_LIMIT:
        raise ReceiptError(f"receipt exceeds {RECEIPT_BYTE_LIMIT} bytes")
    try:
        receipt = json.loads(raw)
    except (json.JSONDecodeError, RecursionError) as error:
        raise ReceiptError(f"receipt is not valid JSON: {error}") from error
    if not isinstance(receipt, dict):
        raise ReceiptError("receipt must be a JSON object")
    kind = receipt.get("kind")
    if kind not in REQUIRED_RECEIPT_FIELDS:
        expected = ", ".join(sorted(REQUIRED_RECEIPT_FIELDS))
        raise ReceiptError(f"unknown receipt kind {kind!r}; expected one of: {expected}")
    for field in REQUIRED_RECEIPT_FIELDS[kind]:
        value = receipt.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ReceiptError(f"receipt kind {kind!r} requires a non-empty string field {field!r}")
    if kind == "assumption" and receipt["basis"] not in ASSUMPTION_BASES:
        allowed = "|".join(ASSUMPTION_BASES)
        raise ReceiptError(f"assumption basis must be one of {allowed}, got {receipt['basis']!r}")
    return receipt


def project_root() -> Path:
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    if project_dir:
        return Path(project_dir)
    toplevel = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    if toplevel.returncode == 0 and toplevel.stdout.strip():
        return Path(toplevel.stdout.strip())
    return Path.cwd()


def open_ledger(root: Path) -> tuple[int, Path]:
    """Open the receipts file for append, refusing symlinked paths, 0600/0700."""
    directory = root / RECEIPT_DIR_NAME
    if directory.is_symlink():
        raise ReceiptError(f"{directory} is a symlink; refusing to follow it")
    directory.mkdir(mode=0o700, exist_ok=True)
    dir_fd = os.open(str(directory), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(
            RECEIPT_FILE_NAME,
            os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW,
            mode=0o600,
            dir_fd=dir_fd,
        )
    finally:
        os.close(dir_fd)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ReceiptError(f"{directory / RECEIPT_FILE_NAME} is not a regular file")
    except ReceiptError:
        os.close(fd)
        raise
    return fd, directory / RECEIPT_FILE_NAME


def append_receipt(raw: str) -> Path:
    receipt = validated_receipt(raw)
    receipt["ts"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fd, path = open_ledger(project_root())
    try:
        line = json.dumps(receipt, separators=(",", ":"), sort_keys=True) + "\n"
        os.write(fd, line.encode("utf-8"))
    finally:
        os.close(fd)
    return path


def read_receipt_argument(arguments: list[str]) -> str:
    if len(arguments) != 2 or arguments[0] != "--receipt":
        print("usage: question_gate.py [--receipt <json>|-]", file=sys.stderr)
        raise SystemExit(2)
    if arguments[1] == "-":
        return sys.stdin.read(RECEIPT_BYTE_LIMIT + 1)
    return arguments[1]


def main() -> None:
    arguments = sys.argv[1:]
    if arguments:
        try:
            path = append_receipt(read_receipt_argument(arguments))
        except ReceiptError as error:
            print(f"polysemic receipt rejected: {error}", file=sys.stderr)
            raise SystemExit(2) from error
        except OSError as error:
            print(f"polysemic receipt not written: {error}", file=sys.stderr)
            raise SystemExit(2) from error
        print(f"receipt recorded in {path}")
        return
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    json.dump(response_for(payload), sys.stdout, separators=(",", ":"))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
