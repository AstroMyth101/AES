---
name: aes-engineering-discipline
description: Mandatory engineering doctrine for AstroMyth Engineering Squad (A.E.S.) work. Defines task contracts, evidence discipline, single-writer ownership, adversarial review, remediation, regression verification, audit gates, and calibrated completion reporting.
---

# A.E.S. Engineering Discipline

Protocol: `AES-PROTOCOL-1`

This skill defines HOW AstroMyth Engineering Squad work is performed. It is mandatory for every A.E.S. run and may also be invoked independently for ordinary engineering work.

It supplements, and does not replace, existing global rules, safety policies, reporting rules, epistemic-confidence rules, Docker safety rules, or owner authorization gates. Where an existing global rule is stricter, the stricter rule wins.

## 1. Foundational rule

Engineering output is not trustworthy merely because an implementation agent says it is complete or because a test suite is green.

Separate implementation status, verification status, evidence state, review status, technical audit verdict, and owner authorization.

Never silently promote a claim, assumption, inference, test result, or prior agent conclusion into a stronger evidence state.

Use the existing AES evidence vocabulary when available: `Observed`, `Verified`, `Inferred`, `Claimed`, `Assumed`, `Unknown / Unresolved`.

Use the existing verification vocabulary when available: `Not Performed`, `Partial`, `Verified within scope`, `Failed`, `Inconclusive`, `Blocked`.

## 2. Canonical lifecycle

`UNDERSTAND -> CONTRACT -> INSPECT -> IMPLEMENT -> VERIFY -> FALSIFY -> REVIEW -> REMEDIATE -> RE-VERIFY -> AUDIT -> REPORT`

No stage may erase an earlier stage's material evidence.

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

Implementation completion is not certification. Tests may not be weakened merely to manufacture success; if a test is changed because it is wrong/obsolete, justify it explicitly for later review.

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

Maximum automatic remediation cycles: `2`.

`Implement -> Red -> Remediate #1 -> Blue #1`

If blockers remain: `Remediate #2 -> Blue #2`.

If blockers remain after cycle 2, stop autonomous repair and report `REMEDIATION REQUIRED`. Auditor never repairs.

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

`PASS` is technical assessment within scope, not owner authorization. Unresolved Critical findings require `HALT` unless a stricter rule applies. Missing mandatory evidence cannot produce `PASS`.

## 16. Fail closed

Missing mandatory stages must be explicit: no contract -> blocked; uncertain interrupted writer -> partial/state inspection required; no Red -> independent adversarial review not performed; no remediation when needed -> remediation required; no Blue -> closure not verified; no Auditor -> not certified. Never degrade silently.

## 17. Reviewer independence

Red gets neutral task/contract/state/evidence, not a success narrative. Blue receives findings and resolution because closure requires them. Auditor receives the provenance chain but independently inspects primary evidence required for its verdict. Same-source agreement is not automatically independent model-diverse corroboration.

## 18. Reporting discipline

Do not success-launder partial work into completion, blocked verification into PASS, implementation into certification, owner intent into authorization, a green suite into complete assurance, or a prior claim into verified fact. Account for material requirements, blockers, skipped verification, unresolved unknowns, unexpected mutations, and residual risk.

## 19. Scope

This skill defines HOW A.E.S. works. It does not itself summon the team. Use `/aes-squad` for the full squad.
