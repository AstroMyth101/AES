---
name: aes-engineering-discipline
description: Mandatory engineering doctrine for AstroMyth Engineering Squad (A.E.S.) work. Defines task contracts, evidence discipline, single-writer ownership, adversarial review, remediation, regression verification, audit gates, and calibrated completion reporting.
---

# A.E.S. Engineering Discipline

Protocol: `AES-PROTOCOL-2`

This skill defines HOW AstroMyth Engineering Squad work is performed. It is mandatory for every A.E.S. run and may also be invoked independently for ordinary engineering work.

It supplements, and does not replace, existing global rules, safety policies, reporting rules, epistemic-confidence rules, Docker safety rules, or owner authorization gates. Where an existing global rule is stricter, the stricter rule wins.

## 0. Governing doctrine: Trust the process, not the model

Owner directive, effective 11 December 2026. Applies to AES and all AstroMyth AI-assisted engineering, development and technical project management. It changes neither delegation permissions nor project-specific directives, safety, security, audit or release gates.

1. **Intent Fidelity.** Carry the owner's objective and hard constraints into the contract and preserve them through handoffs. Resolve routine ambiguity without changing the objective; surface material deviations with their consequences and obtain direction before adopting them. Distinguish a real constraint from a preference or a model's recommendation.
2. **Proportional Assurance.** Set risk, acceptance evidence and a stopping rule before implementation. Use the cheapest check that can establish each material claim. Run routine checks narrowly; require representative, independent evidence for high-risk paths and preserve mandatory gates. Keep AES's two-cycle remediation ceiling. Ordinary work uses an explicit bounded budget proportionate to risk; unresolved mandatory evidence stays open.
3. **Production Priority.** Deliver the smallest working increment. Test new behavior and plausible regressions, reuse applicable exact-scope evidence, and batch wider checks at integration or release. Do not add tests, hardening or review rounds without a concrete risk, requirement or defect. If a gate is blocked, keep it open and advance independent authorized work.
4. **Independent Verification.** Do not use an implementer's confidence or a green test suite alone as proof. Check behavior against an independent oracle, baseline, acceptance fixture or reviewer as the risk warrants. Prefer direct entry-point evidence. Have independent reviewers inspect the implementation and the test's ability to fail for consequential changes. Record when independence is unavailable; do not claim certification or invent permission to delegate.
5. **Model Independence.** Use the same task contract, invariants, acceptance criteria, audit trail and release gates across models and providers. A model change alters neither the required evidence nor owner authority. Distinguish primary evidence from prior model claims.
6. **Economic Efficiency.** Start with the least costly authorized tool/model that can meet the contract. Escalate effort or request AES SpecOps only for material risk, complexity or reach, with a reason and an exit condition. Reuse evidence, stop when the contract is met, and never bypass quota or delegation restrictions.

### Enforcement in existing workflows

- **Start:** Record objective, hard constraints, risk, completion evidence and remediation budget. For low-risk ordinary work, one short note suffices; formal AES keeps the full existing Task Contract.
- **During:** Check the diff against the objective, declared mutation boundary and invariants. When progress stalls, record the attempted path, concrete blocker and next evidence-bearing action; do not quietly stall, suppress adverse results or substitute activity for delivery. A blocked task is not proof of deliberate sandbagging.
- **Finish:** Record the delivered change, directly observed evidence, remaining gates and next action. Do not mark incomplete work complete. For material design changes, review interfaces, dependency cost, data ownership and maintainability against the baseline; require a rationale and a recovery path as appropriate. Documentation stays within existing ledgers; add no parallel approval chain.

The contract and deviation check counter covert objective overrides. Observable milestones and blocker handling counter sandbagging. Independent checks and failure-sensitive tests counter defective code and tests. Change-scope and design checks counter architectural and maintainability erosion. A risk decision never weakens an existing mandatory gate.

## 1. Foundational rule

Engineering output is not trustworthy merely because an implementation agent says it is complete or because a test suite is green.

Separate implementation status, verification status, evidence state, review status, technical audit verdict, and owner authorization.

Never silently promote a claim, assumption, inference, test result, or prior agent conclusion into a stronger evidence state.

Use the existing AES evidence vocabulary when available: `Observed`, `Verified`, `Inferred`, `Claimed`, `Assumed`, `Unknown / Unresolved`.

Use the existing verification vocabulary when available: `Not Performed`, `Partial`, `Verified within scope`, `Failed`, `Inconclusive`, `Blocked`.

## 2. Canonical lifecycle

`UNDERSTAND -> CONTRACT -> INSPECT -> IMPLEMENT -> VERIFY -> RED -> [REMEDIATE IF AUTHORIZED AND ACTIONABLE] -> BLUE -> AUDIT -> REPORT`

No stage may erase an earlier stage's material evidence.

### Assurance pathway

- **LIGHTWEIGHT (LOW only):** small, reversible and narrowly scoped, with no material impact on security, authorization, sensitive data, money, persistence, compatibility or releases. Keep a compact contract and one evidence chain. Red, independent Blue and Audit still run in an authorized formal AES engagement. One targeted check can satisfy multiple obligations when its evidence genuinely covers them.
- **STANDARD (LOW or MODERATE):** contract traceability, relevant integration or entry-point checks, and regression evidence against affected invariants.
- **ENHANCED (HIGH or CRITICAL):** explicit evidence for hazardous or irreversible paths, representative runtime and failure/recovery checks as applicable, independent scrutiny of the checks, and all existing owner/security/release gates. No evidence waiver.

Select the pathway by the highest credible impact, not by model, time pressure or a desired verdict. Uncertainty about a material consequence bars LIGHTWEIGHT. A material scope, risk or budget change requires recording the reason and reopening the contract before further writes. Changes to owner objectives, authority, or explicit limits require owner direction. Ordinary non-AES work may use proportionate independent evidence without launching AES; this is not an exemption from existing mandatory gates.

## 3. Task Contract

Before mutation, create:

```text
OBJECTIVE

REQUIRED
R-001:

PROHIBITED
P-001:

PRESERVE / INVARIANTS
I-001:

VERIFICATION OBLIGATIONS
V-001:

OWNER GATES
G-001:

KNOWN UNKNOWNS

RISK CLASS
LOW | MODERATE | HIGH | CRITICAL

ASSURANCE PATHWAY / RISK RATIONALE
LIGHTWEIGHT | STANDARD | ENHANCED; why this risk and evidence depth fit

COMPLETION CRITERIA
Observable exit conditions mapped to mandatory verification IDs

RESOURCE BUDGET
Time/compute/attempt limits; remediation_cycles: 0–2

ESCALATION CONDITIONS
Scope, uncertainty, authorization, risk or budget changes that stop or reopen work

SCOPE BOUNDARY
```

Identifiers are immutable for the run. Preserve explicit user constraints. Do not invent permission. Map requirements/invariants to verification obligations where practical. Record material ambiguity instead of guessing. Stop at mandatory owner gates.

## 4. Assurance Packet

AES Overseer owns one logical packet:

```text
A.E.S. ASSURANCE PACKET
├── task_contract
├── baseline
├── implementation_handoff
├── findings_ledger
├── resolution_matrix
├── blue_review
├── verification_ledger
├── mutation_ledger
└── audit_record
```

Agents share evidence, not inherited truth. A previous agent's conclusion remains a claim until the receiving role has sufficient evidence for its own purpose.

## 5. Baseline and mutation discipline

Before a writer changes persistent state: inspect relevant state; capture repo status/diff when applicable; identify unrelated pre-existing modifications; identify protected/out-of-scope state; record intended mutation boundary.

After mutation: inspect resulting state/diff; account for every material change; distinguish intentional from unexpected mutations; preserve unrelated user work and provenance.

## 6. Single-writer invariant

- AES Analyst: READ ONLY.
- AES Implementer: WRITER A.
- AES Red Reviewer: READ ONLY.
- AES Remediator: WRITER B.
- AES Blue Reviewer: READ ONLY.
- AES Auditor: READ ONLY.
- AES Overseer: orchestration only; no engineering mutation.

Implementer and Remediator must never concurrently own shared mutable state.

## 7. Implementation discipline

Implementer must inspect before editing, prefer the smallest correct change, preserve scope/invariants, run targeted verification, run broader verification when risk justifies it, inspect final state, and disclose unverified items/assumptions.

Implementation completion is not certification. Tests may not be weakened merely to manufacture success; If a test is changed because it is wrong/obsolete, justify it explicitly for later review.

## 8. Adversarial review discipline

Red Reviewer attempts falsification rather than confirmation. Search for the cheapest convincing counterexample.

Challenge omitted requirements, invalid assumptions, alternate entry points, boundary/error conditions, stale state/handles, aliases/canonicalization, symlinks/junctions/reparse points/hardlinks, post-acquisition changes/TOCTOU, restart/persistence, authentication/authorization, concurrency/races, unsafe defaults, error swallowing, partial failures, false-positive tests, mocked-vs-runtime gaps, unintended mutations, and bypass paths where relevant.

Green tests do not end adversarial review.

## 9. Findings Ledger

Every material Red finding gets an immutable ID:

```text
EA-F001
Severity: Critical | High | Moderate | Low
Requirement:
Invariant:
Evidence:
Reproduction:
Impact:
Required closure evidence:
```

## 10. Remediation discipline

Allowed dispositions: `REPAIRED`, `NOT REPRODUCED`, `INVALID FINDING`, `BLOCKED`, `ACCEPTED RISK`.

For each finding record disposition, change, verification, evidence, and residual risk. `INVALID FINDING` requires evidence. `NOT REPRODUCED` does not erase a finding. `ACCEPTED RISK` does not invent owner authorization. Do not weaken verification to manufacture closure.

## 11. Blue review discipline

Blue Reviewer first independently classifies every finding as `CLOSED`, `STILL OPEN`, `INCONCLUSIVE`, or `BLOCKED`; then searches for regressions across requirements/invariants. New defects get new immutable IDs.

## 12. Bounded remediation loop

An eligible repair has a concrete unresolved finding, a bounded in-scope proposed change and present write authority. Do not dispatch Remediator to declare a no-op, gather audit evidence, or repair outside scope. Record the reason and preserve the findings in the existing Resolution Matrix; no Writer B ownership and no cycle consumed. Blue independently reviews current evidence even after a skip, and can introduce a finding that justifies the first actual cycle.

After each actual Remediator stage, require Writer B relinquishment and a fresh independent Blue review. Consume only actual remediation cycles, with a strict ceiling of two or the lower Task Contract budget. Interrupted attempts must be reconciled before retrying the same cycle; re-dispatch cannot reset the cycle or attempt budget. Audit follows Blue when there is no authorized useful repair or the ceiling is reached. Report remaining blockers without assigning Auditor work to another role.

## 13. Verification-strength matching

Match verification strength to claim strength. Static inspection supports static claims; unit/integration/runtime/persistence/security/concurrency claims require corresponding evidence. Tool execution alone does not prove semantic success. Exit code zero proves only what the command establishes.

## 14. Raw evidence, model provenance, and transcription integrity

Prefer primary tool output. Do not fabricate hashes, test counts, command outputs, diffs, filenames, timestamps, or provenance. Preserve enough identifying evidence to audit conclusions. Resolve or disclose conflicts between raw evidence and summaries.

### Runtime model provenance & substitution detection

- An agent's self-reported model identity is **not** sufficient verification.
- When runtime model allocation matters to assurance or recertification, verify executed models from primary session metadata (such as the `"model"` field in each conversation's `.system_generated/logs/transcript.jsonl`).
- Never assume abstract tier aliases (`pro`, `flash`, `flash_lite`, `inherit`) resolve to fixed model families across Antigravity versions without empirical verification.
- If an unexpected model substitution, unintended downgrade, or deprecated-model fallback is observed, record it explicitly in the Assurance Packet and Audit Record rather than normalizing or hiding it.

## 15. Audit discipline

Auditor independently checks every `R-*`, `P-*`, `I-*`, mandatory `V-*`, blocking `EA-F*`, mutation accounting, unresolved contradictions, evidence-to-conclusion strength, residual risk, and scope.

Allowed verdicts only:

`PASS`
`PASS WITH RESIDUAL RISK`
`REMEDIATION REQUIRED`
`HALT`
`INSUFFICIENT EVIDENCE`

`PASS` is technical assessment within scope, not owner authorization. Unresolved Critical findings require `HALT` unless a stricter rule applies. Missing mandatory assurance evidence prohibits both `PASS` and `PASS WITH RESIDUAL RISK`; residual risk cannot waive a mandatory obligation.

## 16. Fail closed

Missing mandatory stages must be explicit: no contract -> blocked; uncertain interrupted writer -> partial/state inspection required; no Red -> independent adversarial review not performed; no remediation when needed -> remediation required; no Blue -> closure not verified; no Auditor -> not certified. Never degrade silently.

## 17. Reviewer independence

Red gets neutral task/contract/state/evidence, not a success narrative. Blue receives findings and resolution because closure requires them. Auditor receives the provenance chain but independently inspects primary evidence required for its verdict. Same-source agreement is not automatically independent model-diverse corroboration.

## 18. Reporting discipline

Do not success-launder partial work into completion, blocked verification into PASS, implementation into certification, owner intent into authorization, a green suite into complete assurance, or a prior claim into verified fact. Account for material requirements, blockers, skipped verification, unresolved unknowns, unexpected mutations, and residual risk.

## 19. Scope

This skill defines HOW A.E.S. works. It does not itself summon the team. Use `/aes-squad` for the full squad.

## 20. Technology and framework selection

**Standardize engineering discipline, interfaces and design conventions; choose implementation technologies according to the project.**

Apply this section when selecting a new stack, introducing a substantial dependency, or proposing a material architecture change. For routine fixes in a working stack, preserve the established architecture unless the task exposes a relevant constraint or measured deficiency. Keep the decision record proportionate; a short rationale can suffice for a simple choice.

### Requirements before candidates

- Classify the workload: content publishing, interactive application, or a mixture. Record target platforms/devices, users, team capabilities, expected data volumes, interaction patterns and operating conditions.
- Establish hard requirements before ranking candidates: supported platforms, accessibility and internationalization, offline operation, data ownership/import/export, trust boundaries, security maintenance, license compatibility, deployment constraints and resource/cost budgets as applicable. Distinguish actual requirements from optional preferences.
- For web work, choose rendering and interactivity per workload or route: static output, request-time rendering, client rendering, or a justified combination. Determine whether an integrated backend is needed or an independent service/local data layer is sufficient. Minimize unnecessary JavaScript and operational complexity while meeting the requirements.
- Keep business rules and data contracts separate from presentation and infrastructure where practical. Use proportionate boundaries; this does not mandate microservices, a rewrite, or speculative abstraction. Evaluate future platform needs explicitly; shared language or business logic does not prove that user interfaces are reusable.

### Evidence and comparison

- Inspect the existing stack and include retaining it as a candidate for an existing project. Compare a small set of credible alternatives when a material choice needs justification.
- Reject candidates shown to violate a hard requirement before weighted scoring. Mark an unverified hard requirement `Unknown / Unresolved`; do not count it as satisfied or select that candidate for adoption until the required evidence is obtained. A high aggregate score cannot override a failed constraint.
- Verify time-sensitive capabilities, support/release status, deployment restrictions, licensing and security-maintenance claims against current primary sources. Record source links, versions where relevant, and the date checked. Treat historical videos, diagrams and earlier agent recommendations as leads to investigate, not standing authority.
- Support performance claims with representative workloads and target hardware/runtime conditions when performance determines the choice. Record relevant latency, throughput, memory, startup, payload, I/O or algorithmic costs and measurement limitations. A benchmark from another workload is not proof of project performance.
- Evaluate maintainability, ecosystem health, testability, accessibility, developer capability (including AI tooling where relevant), portability, vendor dependence and total operating cost. Distinguish observed evidence, inference and unknowns; do not invent scores or assume popularity establishes suitability.

### Adjustable comparison weights

Use these owner-approved starting weights when a weighted comparison is useful. Adjust them for the project's requirements and record the rationale before scoring; they are not universal technical thresholds.

| Criterion | Default weight |
| --- | ---: |
| Maintainability | 20% |
| Performance and efficiency | 20% |
| Portability | 15% |
| Security and reliability | 15% |
| Development productivity | 10% |
| Ecosystem maturity | 10% |
| Deployment and operating costs | 10% |

Keep weights at 100%. Score feasible candidates on a common 1-5 scale with project-specific anchors (1 weak, 3 adequate, 5 strong); record evidence and confidence for each score. The total out of 100 is the sum of `weight_percent * score / 5`. Leave unknown criteria unscored rather than giving them a guessed value or silently renormalizing the weights. Do not declare a numerical winner from incomplete totals. Check whether plausible changes in uncertain scores or weights would change the decision when results are close. Scoring supports engineering judgment and grants no release authorization.

### Decision and migration record

For a material choice, record an Architecture Decision Record (ADR), or the equivalent in the project's existing decision log:

- Problem, scope, owner requirements and hard constraints.
- Current architecture, candidates, evidence sources/dates, unresolved questions and verification needed.
- Comparison and chosen option, with rejected alternatives, tradeoffs and any adjusted weights.
- Consequences for domain boundaries, data portability, accessibility, security, deployment and maintenance.
- For migration: measurable benefit over retaining the stack, migration/operating costs, compatibility and data-preservation obligations, rollback or recovery plan, verification, and existing owner gates.
- Conditions that would justify revisiting the decision.

Place the record with the project's existing architecture records and reference it from the Task Contract and Assurance Packet when applicable. Carry the applicable requirements and decision evidence through specialist handoffs. Reviewers check feasibility, evidence and tradeoffs within their existing roles; only the Auditor issues the technical verdict, and owner authorization remains separate. Do not migrate working software for novelty alone or treat approval of this doctrine as approval to change a product's stack.
