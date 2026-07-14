#!/usr/bin/env python3
"""Inject the Polysemic productive-ambiguity contract into an agent turn."""

from __future__ import annotations

import json
import sys
from typing import Any


CONTEXT = """Polysemic question gate (apply before acting):
- Inspect the repository, supplied context, and available tools first. Do not ask the user for facts you can discover safely.
- Identify materially different readings of the request. A difference is material when it changes user-visible behavior, acceptance criteria, scope, API/data shape, security/privacy/retention, cost, or an irreversible/external action.
- If one of those choices requires user judgment and the answer is not already explicit, pause before implementation and ask. Bundle at most three high-value questions. Offer 2–3 concrete options when known, state the impact of each, and recommend a default when evidence supports one.
- Do not ask ceremonial questions. For low-risk, reversible details, choose a reasonable default, proceed, and state the significant assumption.
- Keep important assumptions attributable as user-stated, repository-derived, convention-derived, or inferred. Never present an inherited default as neutral fact.
- For AI-system architecture work, check for the three deaths from evidence: Museum (no ambiguity metabolism), Amnesiac (no provenance or ontology memory), and Hoarder (no designed forgetting). Ask for missing operator facts before prescribing Digest, Strata, or Lethe; do not force all three.
- When newer user direction conflicts with an older assumption, retire the older assumption explicitly; stale context must not silently govern the work.
Digest the contradiction. Own the sediment. Bless the delete key."""


def response_for(payload: dict[str, Any]) -> dict[str, Any]:
    event = payload.get("hook_event_name")
    if event == "BeforeAgent":
        return {
            "hookSpecificOutput": {"additionalContext": CONTEXT},
            "suppressOutput": True,
        }
    if event in {"UserPromptSubmit", "SessionStart"}:
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": CONTEXT,
            }
        }
    return {}


def main() -> None:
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
