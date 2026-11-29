---
name: spec-driven-development
description: Set up or use spec-driven development to turn a product outcome into testable criteria, design decisions, implementation tasks, and release evidence. Use for changes that need a specification, traceability review, or a reusable SDD setup.
---

# Spec-driven development

Read the project's contributor instructions and existing specifications. Reuse its paths, issue tracker, test runner, and decision process where they provide the same information. For a new setup, read [adoption](references/adoption.md) and adapt the [planning templates](assets/templates/planning/). Work on the phase the user requested.

1. **Intent.** Record who needs what outcome, the evidence for it, how success will be measured, and the scope. Flag assumptions that could change the outcome.
2. **Inception.** Derive observable acceptance criteria and relevant quality constraints. Give criteria stable IDs and specify positive, negative, and boundary cases as applicable. Record affected interfaces, significant trade-offs, and unresolved decisions. Trace each criterion to how it will be verified.
3. **Construction.** Deliver small, independently verifiable increments. Tie each task to criteria and reuse existing project components where they fit. Reconcile changes to agreed behavior with the specification and review process before treating them as accepted. Run the applicable checks and capture results.
4. **Operations.** Collect evidence against the criteria for the candidate revision, follow the project's release and approval process, and record rollout, recovery and monitoring where applicable. Feed observations back into the next intent.

Use [workflow rules](references/workflow.md) to choose the amount of documentation, structure milestones and bolts, handle approvals and decide what to verify. Use `.planning/intent.md` for the project outcome and `.planning/milestones/Mn/` for each milestone. M0 establishes the foundation. Each milestone has `intent.md`, `design.md` for architecture, `spec.md`, and `bolts/` with `000-index.md` and individual bolt records. Scale the content to the work.

When the project adopts the bundled milestone format, use the [checker](scripts/main.py) as documented in [adoption](references/adoption.md). Cite command results and human decisions from their actual records. Read the [source mapping](references/source-mapping.md) when explaining the origin of the workflow or adapting it to a similar procurement.
