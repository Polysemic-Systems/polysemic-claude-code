# Polysemic Systems for Claude Code

**Agents that ask before they guess.**

You say "add a delete endpoint for users." Soft-delete or hard-delete? An
agent that guesses wrong costs you a review round — or a table. This plugin
makes Claude Code pause on exactly those forks: the ones where different
readings of your request change behavior, data, cost, or something
irreversible. It asks one compact bundle of questions (at most three, with
options and a recommended default), then proceeds. Clear requests pass
through without ceremony — the gate is deliberately selective, and it never
asks about things it can look up in your repository itself.

Every question, answer, and significant assumption leaves a **receipt**: a
local, append-only record of what was asked and what was decided.

## Install

```text
/plugin marketplace add polysemic-systems/polysemic-claude-code
/plugin install polysemic-systems@polysemic-systems
```

## What you get

- A question gate on every prompt (`UserPromptSubmit` hook) that surfaces
  decision-changing ambiguity before the agent commits to one reading.
- `/polysemic-systems:productive-ambiguity` — the same contract, on demand.
- `/polysemic-systems:diagnose-ai-system` — classify an AI system's failure
  modes (Hoarder, Amnesiac, Museum) from evidence and prescribe the smallest
  falsifiable fix.
- Local receipts in `.polysemic/receipts.jsonl`.

## Receipts

When the gate fires, the agent records what happened by appending one JSON
line per event to `.polysemic/receipts.jsonl` in your project:

| kind | records | required fields |
|---|---|---|
| `question` | a gate question before it is asked | `question` |
| `decision` | your ruling and the action taken | `answer`, `action` |
| `assumption` | a default the agent proceeded on | `assumption`, `basis` |

The recorder rejects malformed receipts with a visible error rather than
repairing them silently, refuses symlinked ledger paths, and creates the
ledger private to your user (`0600`).

**Your data stays yours.** The recorder writes only to that local file.
It makes no network calls and needs no account. Delete the file whenever
you like; add `.polysemic/` to your `.gitignore` if you don't want receipts
in version control (teams that want a shared decision log can commit them
instead).

In default permission setups, the first receipt triggers a Bash permission
prompt for `question_gate.py`; choose "always allow" to make recording
silent from then on. In stricter or managed setups the write may be denied —
the gate still asks its questions; you just lose the ledger line.

## Local development

```sh
claude --plugin-dir ./plugins/polysemic-systems   # from the repo root
python3 -m unittest discover plugins/polysemic-systems/tests
claude plugin validate .
```

From a live session, run `/reload-plugins` after changes.

## Questions, problems, pilot interest

Open an issue at
[polysemic-systems/polysemic-claude-code](https://github.com/polysemic-systems/polysemic-claude-code/issues)
— including "the gate asked something useless" reports; nuisance questions
are bugs here, not noise. The wider argument lives at
[polysemic.systems](https://polysemic.systems/).
