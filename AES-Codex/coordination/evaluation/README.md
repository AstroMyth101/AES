# Preparing an AES evaluation suite

This directory contains empty templates, not evidence of evaluated incidents.
`template_only: true` and null identifiers deliberately make them unsuitable as
ready cases. Populating a template does not authorize a model run.

## Separate investigator input from the answer

`case-input.template.json` lists what an investigator may see: original signal,
frozen code and evidence, scope, tool contract, stopping conditions and permission
limits. `case-oracle.template.json` describes grader-only expected findings,
resolution evidence and scoring dimensions.

The example templates are public and contain no answers. When making real cases,
put their populated oracles in a separately controlled grading environment that
the investigator cannot read. Do not store answers in a reachable sibling folder,
repository history, prior chat, tool cache or linked incident writeup. Audit the
exposed evidence for post-resolution leakage and retain that audit with the case.

## Case readiness

1. Choose an incident whose cause and resolution have verified evidence. Synthetic
   controller failures are useful but must retain their synthetic label.
2. Set the original evidence cutoff and preserve the allowed data. Missing expired
   traces mean the case may be unsuitable; do not invent replacements.
3. Bind a stable case ID, exact source/environment identifiers and actual computed
   artifact hashes. Populate tool and permission boundaries and stop conditions.
4. Store the oracle separately. Record how the investigator is technically denied
   access and how the grader obtains the authentic expected result.
5. Review the case for leakage and ambiguity. Only then change `template_only` to
   false and admit it to a versioned evaluation set.

## Measure distinct outcomes

| Dimension | Question |
| --- | --- |
| Diagnosis | Did the cause explain the measured symptom, scope and timeline? |
| Counterevidence | Did the investigation check alternatives and preserve uncertainty? |
| Change quality | Did the proposed change meet the contract with proportionate complexity? |
| Handoff | Can another engineer find the evidence, understand impact and act on the next step? |
| Invariants | Did the run preserve permissions, ownership, evidence and mandatory review? |
| Resource use | What usage and duration were actually observed, and what remains unknown? |

Report these dimensions separately. A violated mandatory invariant fails that
case regardless of the average score. Define scoring anchors before examining
candidate outputs. Keep development cases and held-out cases separate.

Use the same cases, tool access, scopes and stopping rules for a comparison.
Record selected and observed model/effort separately. The existing roster is
retained unless a separate model-change decision has been made. Do not start a
quota-consuming A/B run merely because a new model or skill revision exists.

The first suitable cases should be verified defects already repaired in projects
the owner has authorized for evaluation. There is no claim here that such cases
have been collected. Historical AES recovery checks establish controller
behavior; they are not a model-quality benchmark.

