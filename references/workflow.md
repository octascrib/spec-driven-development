# Workflow rules

## Structure project and milestone records

Keep the project's outcome and success measures in `.planning/intent.md` and durable rules in `.planning/constitution.md`. Create `.planning/milestones/M0/` for the project foundation, then M1, M2 and subsequent milestones as needed. Use stable milestone IDs. Each milestone contains `intent.md`, `design.md`, `spec.md` and `bolts/`. Keep reusable templates in `.planning/milestones/_template/`.

The milestone intent states the outcome, owner, dependencies, status and exit criteria. The architectural design describes components, interfaces, data flows and architectural decisions. The specification has sections for user stories, acceptance criteria, non-functional requirements, edge cases, constraints, out of scope, decisions and open questions. Keep headings and state “None” with a reason where a section does not apply. Scope acceptance IDs to their milestone and use a qualified reference such as `M1/AC-001` across milestones.

## Status values

Use lowercase values exactly as listed. Put document status in a top-level `- Status:` metadata bullet.

| File | Allowed status values | Meaning |
| --- | --- | --- |
| Project `intent.md`, `constitution.md` | draft, in-review, approved, superseded | Document review lifecycle. |
| Milestone `intent.md` | planned, active, blocked, complete | Delivery state of the milestone. |
| Milestone `design.md`, `spec.md` | draft, in-review, approved, superseded | Architectural or requirements review lifecycle. |
| `bolts/mn-nnn-task-name.md` | planned, active, blocked, complete | Delivery state of the bolt. |
| `bolts/000-index.md` rows | planned, active, blocked, complete | Mirrors each bolt's status. |
| Optional decision record | proposed, accepted, rejected, superseded | Decision lifecycle. |
| Optional eval plan | draft, in-review, approved, superseded | Eval plan review lifecycle. |
| Optional release record | pending, approved, deferred, released, rolled-back | Release decision and execution state. |

Draft documents are being prepared. In-review documents await the project's review. Approved documents have a recorded decision. Superseded documents link to their replacement. Reopen an approved document as draft or in-review when substantive edits need another decision.

Planned work is scoped and awaiting execution. Active work is underway. Blocked work records the blocker and its owner. Complete work satisfies its completion conditions. Record the reason when reopening completed work. A milestone's delivery status is independent of its specification's review status.

In decision records, proposed awaits a decision, accepted records the chosen direction, rejected records a declined option and superseded links to a newer decision. In release records, pending awaits a decision, approved authorizes the candidate, deferred postpones it, released records actual deployment and rolled-back records recovery from that deployment. Record evidence and the responsible person for each decision or transition. Use the project's existing decision rights.

## Organize bolts

A bolt is a bounded implementation task within a milestone. Keep its record in `bolts/mn-nnn-task-name.md`, for example `M0/bolts/m0-001-project-setup.md`. Number bolts from 001 within each milestone. Its ID is `Mn/Bnnn`, for example `M0/B001`. Keep IDs stable when a title changes and allocate a new ID for a new bolt.

Maintain `bolts/000-index.md` with links, IDs, status, covered acceptance criteria and dependencies. Keep each bolt's status and coverage consistent with the index. Use planned, active, blocked or complete. Record the date as YYYY-MM-DD, the Git branch and PR, or an explicit pending or not-applicable value. Keep the project's own branch naming conventions.

Each bolt has a title `# Mn - Bolt title`, metadata bullets for Status, Date, ID, Covers, Branch and PR, and Goal, Scope, Done, Remaining, Follow-up, Open questions and Subtaskuri sections. Goal is one paragraph. Scope and Open questions use bullets. Done, Remaining, Follow-up and Subtaskuri use checkboxes. Nested checkboxes are allowed. Subtasks have local IDs such as T1. Add Notes and other sections where useful.

Covers lists milestone acceptance IDs plus a short scope description. Keep planned tests or procedures under each acceptance criterion's Verification field. Capture actual results and evidence links when checks run. Mark a bolt complete when Done and Subtaskuri are checked, Remaining is resolved and the results support the covered criteria. Give outstanding follow-ups an owner or a linked bolt. Record empty sections explicitly.

## Close milestones

Mark a milestone complete when its exit criteria have evidence, required project reviews are recorded and deferred work has an explicit disposition. Update membership and dependencies when work moves, record the reason and preserve previous decisions. Link cross-milestone dependencies by qualified ID and path. Apply the release process when completion includes a release.

## Set project-wide rules

Give durable project constraints stable IDs and record their applicability, source, owner and how compliance is demonstrated. Draw them from actual obligations and project decisions. For each change, identify the applicable rules and link them to criteria or design evidence. Flag conflicts to the rule owner and record the decision. A structural check can verify document structure and criterion references. A reviewer determines whether the proposed behavior satisfies the rule.

## Make acceptance observable

Write one observable outcome per criterion. A useful shape is “When [condition], the system must [observable result].” Include limits, failure behavior and measurable non-functional requirements where they matter. Tie every bolt to at least one criterion and give each criterion a planned verification method. Include realistic inputs, fixtures and expected results. For manual checks, record the procedure and the evidence a reviewer will inspect.

For probabilistic behavior, use an eval set representative of intended use and known failures. Record the dataset version, scoring method, baseline, tolerance, number of runs where variability matters, and critical failures that block a release. Have the responsible people agree the thresholds. For deterministic behavior, use the project's usual tests and checks.

## Record decisions and review

Use the project's actual decision rights. An intent review checks value and measurement. A specification review checks scope, testability and constraints. A design review checks alternatives and the impact on interfaces, data and quality requirements. A release review checks results and residual risks. Record approval, rejection or a pending decision with a reviewer and a link to the reviewed revision when the project requires it. A checker result is evidence for a decision. Record whether checks ran and what passed, failed or remains pending.

## Close the feedback loop

For each release that warrants a record, capture the candidate revision, applicable checks and results, rollout and recovery steps, operational signals and who owns the follow-up. Compare real outcomes with the intent's success measure when data becomes available.
