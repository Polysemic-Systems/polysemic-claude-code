# Three-deaths diagnostic

Use this reference to distinguish missing faculties in an AI system. Absence of evidence is not evidence of absence.

## Diagnostic matrix

| Death | Missing faculty | Repository or operational evidence | Prescription |
|---|---|---|---|
| Hoarder | Designed forgetting | Unbounded stores or context, no TTL at write time, no retention owner, no scheduled sweep, deletion cannot be demonstrated | Lethe |
| Amnesiac | Historical and categorical awareness | Model or corpus provenance absent, categories unversioned, drift unmeasured, overrides lack source or reason | Strata |
| Museum | Ambiguity metabolism | Model output is parsed as if deterministic, malformed output only throws or retries, repairs are silent, unclear meaning is guessed or rejected | Digest |

A system may exhibit more than one death. Diagnose each subsystem separately before rolling findings up.

## Evidence routes

### Museum → Digest

Inspect:

- model response parsing and structured-output adapters;
- schema validation, retries, fallbacks, coercions, and repair logs;
- how conflicting samples are reconciled;
- whether ambiguous values reach users as questions;
- whether human answers are attributable and limited to requested fields.

Strong evidence includes exception-heavy seams, regex cleanup without a ledger, “best effort” coercion, or a default selected from multiple plausible readings.

POC success test:

1. Feed clean, malformed, hedged, and genuinely ambiguous fixtures through one production-shaped seam.
2. Resolve clean and repairable inputs with every transformation named.
3. Return explicit questions for genuinely ambiguous inputs.
4. Apply answers only to questioned paths and preserve an answer ledger.
5. Measure unresolved rate, repair rate, false resolution rate, and added latency.

Do not build a general workflow engine in the first POC.

### Amnesiac → Strata

Inspect:

- model cards, data lineage, prompt and corpus versioning;
- enum, label, taxonomy, policy, or classification definitions;
- category distributions over time and by user cohort;
- override rules, their owners, reasons, enactment, and repeal;
- whether each resolution names its grown or legislated source.

Strong evidence includes unlabeled model artifacts, categories embedded only in prompts, drift dashboards limited to latency or accuracy, or overrides with no reason.

POC success test:

1. Label one shipped model or retrieval corpus with provenance.
2. Version one consequential ontology.
3. Compare grown and observed distributions.
4. Diff added, removed, and redefined concepts.
5. Exercise one reasoned override and show the source on resolution.

Structural definition diffs are a POC signal, not semantic equivalence. Use embeddings or reviewed mappings later.

### Hoarder → Lethe

Inspect:

- every memory, history, cache, vector, graph, and transcript store;
- TTL defaults and whether immortality is opt-in;
- retention policy owner and version;
- salience or use signals;
- scheduled pruning and on-demand deletion paths;
- proof that deletion propagated through replicas, indexes, and backups.

Strong evidence includes “keep it in case,” vector-store growth with no sweep, deletion implemented as hiding, or no way to answer what policy retained a memory.

POC success test:

1. Inventory one agent memory path end to end.
2. Require a TTL or named policy at write time.
3. Decay unused memories and sweep on injected time.
4. Return a receipt for scheduled and requested erasure.
5. Run a deletion drill and document stores the POC cannot yet prove.

A hash receipt is only a local commitment in this POC. It is not proof of deletion from external replicas or backups.

## High-value operator questions

Ask only questions whose answers change the diagnosis or POC boundary:

- What happens today when model output has two valid readings?
- Which model, corpus, prompt, or taxonomy version produced this category?
- Who can override a category, and where is the reason recorded?
- Which stores retain agent-derived data, and what policy chooses each TTL?
- Can an operator demonstrate deletion across primary storage, indexes, replicas, and backups?
- Which failure is currently costly: exceptions, invisible drift, or accumulated state?

Bundle at most three. Discover codebase facts before asking.

## Prescription rules

- Lead with the organ tied to the observed costly failure.
- Prefer a compound diagnosis over pretending one organ cures independent failures.
- Do not recommend all three by default.
- Define a reversible integration seam and a measurable failure fixture.
- Name non-goals so a POC does not masquerade as a production control plane.

