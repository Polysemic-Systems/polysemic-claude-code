---
name: diagnose-ai-system
description: Diagnose AI and agent architectures as Hoarder, Amnesiac, or Museum from repository and operational evidence, then prescribe Digest, Strata, Lethe, or a combination. Use when auditing AI infrastructure, reviewing agent memory, evaluating model-output seams, assessing provenance or ontology drift, planning a POC, or asking which Polysemic organ a system needs.
---

# Diagnose an AI system

Diagnose from evidence, not metaphor. A system can have multiple pathologies; unknown evidence stays unknown.

## Workflow

1. Define the system boundary: deployed application, model seam, category or policy layer, and memory stores.
2. Inspect code, schemas, prompts, storage configuration, retention jobs, audit logs, and tests before asking for facts.
3. Read [references/diagnostic.md](references/diagnostic.md). Mark every relevant signal as observed, absent, contradicted, or unknown, with a source.
4. Assign a primary diagnosis only when evidence supports it. Add secondary diagnoses where independent failures coexist. Do not force the triad onto a healthy or out-of-scope component.
5. Ask at most three questions when unknowns could change the prescription. Prefer questions about ownership, failure behavior, retention, deletion proof, provenance, and category change.
6. Prescribe the smallest falsifiable POC. Name its success test and what should deliberately remain out of scope.

## Output

Return:

- **Diagnosis:** primary and secondary deaths, each with confidence.
- **Evidence:** source-linked observations and important counterevidence.
- **Questions:** only unresolved operator decisions that change the diagnosis.
- **Prescription:** organ, first POC slice, success test, and explicit non-goals.
- **Escalation path:** how the first organ creates evidence for the next, without forcing a bundle.

Use direct engineering language first; the organic metaphor should make the architecture memorable, not replace technical evidence.

