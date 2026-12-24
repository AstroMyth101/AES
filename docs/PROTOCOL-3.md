# AES-PROTOCOL-3: materiality, conditional review and consolidated audit

This is the operating and migration guide for the approved AES-PROTOCOL-3 workflow in new conventional AES-4, AES-Codex and AES-DE-Codex runs. Source rollout is underway; live host qualification has not been performed. Verify installation status per environment and apply existing release authority. A technical verdict does not grant additional permissions.

## What changes

- The existing Overseer assumes the former Auditor's duties and final technical verdict. No separate Auditor is dispatched for new protocol-3 runs.
- A completed Red review with zero findings skips both Remediator and Blue.
- Findings require an explicit Overseer decision before any repair. A reviewer recommendation is evidence for that decision, not a work order.
- Only authorized FIX decisions enter a bounded repair. Each actual repair requires a fresh independent Blue review of the resulting artifact.
- Standard and economic profiles retain two actual repair cycles or the lower contract limit. S-AES retains its independent adaptive protocol and finite shared budget, without a universal cycle ceiling.

The Analyst function remains mandatory. For new runs the existing Overseer performs it when all Adaptive Role Consolidation checks pass; all other runs retain separate Analyst dispatch. Model allocations remain profile-specific; this change makes no claim that a particular model caused prior failures or that role-count reduction equals compute savings.

## Decision branches

| Observed condition | Next action | Evidence consequence |
| --- | --- | --- |
| Red completed; no findings | Record Remediator and Blue as skipped; existing Overseer audits | Mandatory acceptance evidence must still be satisfied. |
| Findings with authorized FIX decisions | Bounded Remediator, writer release, fresh Blue, Overseer audit | Blue binds closure/regression checks to the resulting artifact. |
| All findings have justified nonblocking DEFER/DISMISS decisions; no FIX | Record skips and adjudication; Overseer audits | The approved no-FIX path preserves every finding and its evidence. |
| Investigation or evidence gap | One bounded evidence-producing action, or report the gap | An empty ledger does not make an incomplete review clean. |
| Unresolved blocker, exhausted real limit or uncertain writer | Stop the affected activity and report actual state | No forced pass; preserve existing findings and ownership. |

The no-FIX shortcut is permitted only for documented DEFER/DISMISS decisions compatible with all mandatory requirements. It cannot turn a critical finding, unavailable evidence or unverified requirement into accepted risk. This no-FIX policy is approved as part of the protocol.

## Findings and authority

Keep these dimensions separate:

- **Evidence state:** Observed, Verified, Inferred, Claimed, Assumed, or Unknown / Unresolved.
- **Severity:** Critical, High, Moderate or Low consequence.
- **Exposure:** realistic trigger, supported path and relevant safeguards.
- **Confidence:** Low, Moderate, High or Very High, with a reason based on evidence.
- **Materiality:** why the issue affects this mission's acceptance.
- **Disposition:** FIX, DEFER, DISMISS, INVESTIGATE or BLOCK, decided by the Overseer with rationale and evidence.

A speculative concern is an evidence limitation, not a severity class. Do not invent numerical probabilities. Record the smallest adequate correction and the complexity/regression risk it introduces. Require a material reason for a release-blocking conclusion; retain credible rare catastrophic risks.

FIX permits only its assigned finding IDs, mutation boundary and available budget. DEFER records permitted nonblocking residual risk; DISMISS needs evidence of invalidity or inapplicability. INVESTIGATE grants a bounded inquiry, not permission to change the implementation. BLOCK records the unmet condition. Reviewers preserve independent findings; the Overseer may challenge them with evidence but may not erase dissent.

## Review completion and final audit

Red supplies an explicit review_summary.status of COMPLETE, BLOCKED or INCONCLUSIVE, `review_summary.workspace_sha256`, `evidence_refs`, and a `verification_ledger` entry for every verification obligation. COMPLETE means the report is complete; it can still report failed or missing evidence. Passing requires the actual mandatory evidence, not a status label. A later material change invalidates affected review coverage.

The existing Overseer checks the original objective; all R/P/I and mandatory V obligations; finding/resolution consistency; relevant Blue evidence; mutations; contradictions; provenance; scope; resource use; and residual risk. It reads primary artifacts or receives them through authorized coordinator transport. The standard Overseer remains prohibited from engineering writes; copying an audit duty does not grant additional tool privileges. Its inspection of another agent's log must not be called independent reproduction.

Independent technical review remains separate from authorship. For a clean implementation, Red supplies that review. After a repair, fresh Blue supplies closure and regression evidence. The consolidated audit reconciles the record and determines the final technical result:

| Verdict | Meaning |
| --- | --- |
| PASS | Mandatory acceptance conditions supported within scope; no blocking finding remains. |
| PASS WITH RESIDUAL RISK | Mandatory conditions supported; remaining disclosed risk is within existing authority. |
| REMEDIATION REQUIRED | A demonstrated defect prevents acceptance. |
| INSUFFICIENT EVIDENCE | Required evidence or independent assessment is missing/inconclusive, absent a stronger negative result. |
| HALT | A critical unresolved condition or prohibited action stops the affected work. |

Record skipped stages as skipped with their reasons, not as passed. A host failure or missing review is not proof of a software defect. No verdict grants release, disclosure or risk-acceptance authority beyond the task.

## Bounded work and convergence

Keep one task contract and assurance record. Stop optional review, tests and hardening once acceptance evidence is sufficient. Reopen a resolved issue only when evidence, the artifact or a material assumption changes. New unrelated findings normally enter the existing backlog unless they block current acceptance.

Consume cycles only for actual repairs; retain attempt accounting and uncertain-writer reconciliation. Plan finite work within the bound contract and host limits. Any supported contract revision must preserve consumed resources and evidence; it cannot reset limits or reinterpret an actual owner/host hard cap. Do not add another approval chain or dispatch an agent solely to report that it has no work.

## Versioned migration

1. Keep a recoverable copy of the installed version and inspect local customizations before replacing definitions.
2. Start protocol-3 only for new runs. Retain the original protocol, bound source bundle, role roster, model allocation, evidence and recovery rules for every active or historical protocol-1/2 run. Do not relabel stored evidence or recompute historical chains under new rules.
3. Install each conventional profile's launcher, discipline, roles and dispatcher as one coherent bundle. Legacy Auditor files exist for older recovery; their presence does not make them active in the new roster.
4. Verify the host's supported dispatch and read-only evidence access. A prompt restriction is not a runtime sandbox. An assignment generator does not launch agents or prove isolation.
5. Exercise clean review, authorized repair with Blue, nonblocking no-FIX decisions, incomplete review, stale evidence, cycle exhaustion and legacy resume through the actual supported adapter before claiming live qualification. Offline tests establish only their tested local scope.
6. Record source revision, installed version and verified behavior separately. Rollback uses the preserved original bundle and its matching recorded runs, not a mixture of old and new role instructions.

The conventional recovery interfaces and their limitations are documented in [AES-Codex recovery](../AES-Codex/recovery/README.md) and [AES-DE-Codex recovery](../AES-DE-Codex/recovery/README.md). S-AES retains [its own doctrine](../S-AES/.agents/skills/s-aes/references/overseer.md).

## Scope of this protocol revision

This revision preserves the registered Analyst for escalation and profile-specific model allocations. Distributed infrastructure, automatic production deployment and live comparative benchmarking remain outside this revision. Evaluate correct routing and independent evidence alongside completed accepted deliverables, defects, human intervention, elapsed execution and actual measured cost; do not optimize for a passing label or number of agents.

## Adaptive Role Consolidation — proposed December 24 extension

**Adaptive Role Consolidation (new runs only, decision before dispatch):** The Overseer must perform the read-only Analyst function itself when every condition below is affirmatively supported by scoped primary evidence; otherwise dispatch the registered Analyst. Do not use the number of files, deadline, model, quota or the owner's desire for simplicity as eligibility evidence.

- Objective, requirements, constraints and preconditions are unambiguous; no material assumptions or known unknowns remain.
- Scope is narrow, bounded and reversible (LOW risk, LIGHTWEIGHT pathway); no material security, safety, authorization, privacy, sensitive-data, financial, persistence, compatibility, migration or release impact.
- Read-only evidence available to the existing Overseer is sufficient; no specialist expertise, command-assisted discovery, independent contract authorship or unavailable capability is required.
- Acceptance criteria are objective, mapped to verification obligations; the owner authority, privacy boundary, writer scope, owner gates and budget are explicit and unchanged.

The recovery checklist keys are `objective_unambiguous`, `narrow_reversible_low_risk`, `no_material_sensitive_impact`, `read_only_evidence_sufficient`, `no_specialist_or_separate_author_required`, `objective_acceptance`, and `authority_privacy_and_budget_clear`. Record each eligibility check as PASS, FAIL or UNKNOWN with rationale and evidence references, the routing decision and original request/input identity. Any FAIL/UNKNOWN, owner requirement for a separate Analyst, conflicting evidence, inaccessible inputs or a material change requires separate analysis (or stop if authority/evidence/role is unavailable). Before releasing Writer A, recheck eligibility and current inputs; if scope, risk or material assumptions change after contract acceptance, stop affected dispatch/writes, reconcile any active writer, preserve the contract/evidence and reopen analysis with the separate Analyst under supported recovery/owner authority. Do not reset budgets, alter owner gates or replay an uncertain writer.

The same full Task Contract is required and attributed to its actual author: `OVERSEER_CONSOLIDATED` (analyst function performed; separate Analyst dispatch SKIPPED, not passed) or `SEPARATE_ANALYST`. Record actual Overseer identity and requested versus observed allocation with primary provenance (unknown stays unknown); never fabricate a child ID, Analyst output or independent assessment. No extra role or model call for consolidation. The Overseer remains read-only; Writer A/B, neutral fresh Red, actual-repair fresh Blue, adjudication and final audit remain unchanged. Contract authorship is not independent engineering review. Preserve original evidence and owner release authority. Recorded runs keep their original routing and bound bundle; do not retrofit active or historical runs.

Recovery clients opt into `adaptive-v1` only at creation of a new protocol-3 run. The initial coordinator stage is `overseer_analysis`, never a dispatchable child. The existing coordinator resolves it atomically with evidence and an attributed contract or routes to Analyst. The old API default remains separate for compatibility. Bundled policy, role definitions and adapter must be adopted together. Old and in-flight records retain exact bundle identity. S-AES uses its own adaptive protocol and is unchanged.
