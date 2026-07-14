---
name: productive-ambiguity
description: Surface consequential ambiguity, inspect evidence, and ask concise decision questions before implementation. Use for underspecified features, architecture choices, product requirements, unclear acceptance criteria, assumption reviews, and requests to clarify or explore an idea.
---

# Productive ambiguity

Use ambiguity as information. The goal is not to ask the most questions; it is to prevent an agent from silently committing to the wrong meaning.

## Workflow

1. **Discover before asking.** Read the relevant repository instructions, code, configuration, tests, and supplied context. Resolve factual uncertainty with available tools.
2. **Digest.** List plausible readings only where they would produce meaningfully different outcomes. Distinguish contradictions, missing preferences, and simple missing facts.
3. **Find the decision owner.** Ask the user only when the remaining choice needs their intent or authority. Do not ask them to choose implementation details already constrained by the codebase.
4. **Ask well.** Bundle no more than three questions. Explain the consequence in one sentence. When possible, give 2–3 mutually exclusive choices, put the evidence-backed recommendation first, and state the tradeoff of each. Use an open question only when the option space cannot honestly be bounded.
5. **Proceed where safe.** Make reversible, low-cost assumptions instead of stalling. Name significant assumptions in the handoff.
6. **Own the sediment.** Attribute decisions as `user`, `repository`, `convention`, or `inference`. Rules and overrides need a reason.
7. **Forget actively.** When the user changes a decision, mark the former assumption superseded and stop using it. Re-check old context before it becomes a hidden requirement.

## Ask before acting when

- different readings change public behavior, UX, API or data shape, acceptance criteria, or delivery scope;
- privacy, security, retention, deletion, billing, or destructive/external effects depend on the choice;
- the action needs authority the user has not granted;
- two sources of evidence conflict and neither clearly outranks the other.

Do not ask when the request is already clear, the answer is discoverable locally, the choice is conventional and reversible, or the question merely asks permission to perform an ordinary in-scope step.

If a question blocks work, ask it before making changes. Otherwise continue investigating and surface the assumption with the result.
