# Source mapping

Page numbers are one-based PDF pages. The RFP's printed page number is one less than its PDF page number. The source files live in `docs/eef/` in the authoring repository.

| Source | Evidence | Portable application |
| --- | --- | --- |
| `RFP.pdf`, PDF p. 2 | The engagement seeks a working product and the ability for its owner to sustain it. | Define both the product outcome and any relevant operational handover in the intent. |
| `EEF_product_team_rfp_-_oct_2026_1.0.pdf`, PDF pp. 3–5 | EEF calls for evaluation expertise, measurable outcomes, ongoing user research, maintainable choices and documented decisions. | Use evidence to prioritize work, record significant trade-offs and plan verification while defining the change. |
| Full RFP, PDF p. 27, Appendix 5 | The client specifies categories of measurable non-functional requirements. | Identify applicable constraints from the adopting project's sources and assign owners and verification evidence. |
| `EEF-DPS-Technical-Product-Proposal.pdf`, PDF pp. 3–4, §§2–2.1 | Reuse and platform choices are assessed against needs. Regression evals have tolerances and critical failure conditions. | Evaluate meaningful alternatives and define project-specific release thresholds for probabilistic behavior. |
| Proposal, PDF pp. 13–17, §§6.2–10 | The proposed lifecycle moves from intent to operations. Small changes use lighter specifications. Repository records preserve decisions, task-to-criterion links, checks and human review. | Use a proportionate record, stable IDs and explicit verification. Map reviews to existing decision rights. |
| Proposal, PDF pp. 26–27, Annexes 2–4 | The proposed inputs, outputs and constitution are explicit. The example criteria specify observable behavior and map to checks. | Record project rules and write testable acceptance criteria before building. |

The full RFP defines the buyer's requirements. The proposal defines a proposed delivery method and an illustrative example. The JSON trace format, checker and hook adapters are implementation choices for this package. The adapting project supplies its own obligations, metrics, approval process and release tooling.
