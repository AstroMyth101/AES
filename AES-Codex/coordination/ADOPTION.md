# ASTROMYTH / ARTIFICIAL INTELLIGENCE

## AES-Codex: Performance Factory adoption design

| Control | Value |
| --- | --- |
| Document | AES-Codex coordination adoption specification |
| Classification | AI / AI Agents & Autonomous Systems (`AI-AAS`) |
| Version | 0.1 |
| Status | Draft implementation candidate; architectural direction approved |
| Owner | AstroMyth |
| Evidence cutoff | 2026-12-08; user-facing dates use Asia/Muscat |
| Release date | Unset |
| Baseline | `AstroMyth101/AES@adb1dddabe861900f1d8d5eee4c1b808edd1df40` |
| Scope | Optional coordination observations and a staged host-integration design |

## 1. Decision

Extend AES around its existing assurance and recovery interfaces. First make
events, stalled work and recurring failures visible through deterministic local
tools. Then connect a verified host adapter that can wake the Overseer when work
is ready, preserve durable state and enforce the existing authority boundaries.
Use a periodic readiness sweep as a fallback for missed or delayed events.

The new code in this change implements an observation inbox and advisory views.
It is not a production scheduler. The current recovery journal remains the source
of stage state; the Overseer remains the coordinator; the Auditor remains the
technical verdict authority. A completed technical audit does not itself release
a change. This design does not select a hosting vendor or substitute API billing
for the owner's existing agent access.

### Primary-source correction

OpenAI's November 19 article describes persistent workflow tasks, a periodic
dispatcher and event subscriptions. It uses an internal cloud execution API.
Separate sessions challenge diagnoses and fixes; historical cases assess
investigation quality and handoff usefulness. Recurring tool failures become
reviewed repair work. The article does not establish a public execution API,
exactly-once dispatch, host fencing or automatic release for AES. [S1]

The mechanisms below are AES design decisions. The article is a reference,
not a specification of capabilities available in this environment. Composer
Predictions has no dependency relationship with this implementation.

## 2. Verified starting point

The pinned repository contains the checkpoint extension applied on 2026-12-08.
Its README describes 49 historical synthetic checks, explicitly not rerun during
that application. That evidence is not a live runtime certification. [S2, S3]

| Area | Existing AES baseline | Adoption gap |
| --- | --- | --- |
| Agent roles | Seven configured roles; strict sequence and fresh specialist context. | Preserve the roster and restrictions. |
| Work dispatch | `work_dispatch.py` generates assignment JSON. | A host must perform dispatch and reconcile the returned request/child. |
| Stage persistence | Transactional local journal, immutable evidence, recorded attempts and decisions. | An external store and verified restoration path remain necessary for loss of the host. |
| Writer safety | Uncertain-writer claims retained, ownership transfer prerequisites and local serialization. | A live host must prove termination or enforce a real fence. |
| Provenance | Requested configuration separate from observed allocation; unknowns retained. | Host-specific metadata semantics and trusted receipt verification. |
| Quota | Specialist reservations, per-stage caps and persistent retry delay. | Parent/Overseer usage, other runs and account-wide consumption are separate. |
| Event intake | No external event subscriber in the inspected tree. | This change provides a local inbox, not a subscriber. |
| Operational reporting | Read-only recovery decisions. | This change adds delivery counts and recurring-error candidates; duration and usage remain unknown. |
| Model evaluation | Historical synthetic recovery checks validate the state machine. | These do not benchmark diagnosis, implementation or handoff quality. |

The local installed recovery core and all seven role files were matched by Git
blob identity to the pinned repository before this change. This establishes file
identity, not executed-model identity. The configured Blue Reviewer is
`gpt-6.2-astra` at `xhigh`; older roster summaries are not authoritative. [S4]

## 3. Architecture and ownership

```mermaid
flowchart TD
    E["External event hints"] --> I["Local observation inbox"]
    I --> P["Advisory status projection"]
    J["Existing recovery journal"] -->|"Status JSON"| P
    P --> O["Overseer decision"]
    O --> H["Future verified host adapter"]
    H --> A["Existing AES stages"]
    A -->|"Verified capture through host"| J
    H --> D["Future private durable store"]
    I --> T["Read-only counts and triage"]
```

The arrows describe interfaces and responsibilities. Only the observation inbox,
status projection and counts/triage components are added here. The future adapter
must implement the existing [host integration contract](../recovery/HOST_INTEGRATION.md).

An event is a reason to inspect authoritative state. It is never proof that a
worker terminated, a test passed, a model ran, a permission changed or a release
was approved. In particular, a review comment containing an imperative is data,
not a new owner instruction. The host verifies origin and scope and supplies
only relevant evidence through the existing role handoff rules.

The scheduler is deterministic infrastructure. Checking whether CI has finished
should not require an LLM turn. Agent work begins only for a scoped engineering
step after the existing prerequisites hold. No new AES role is introduced.

## 4. Event and state contracts

### Event identity

Each normalized observation includes schema version, source namespace, provider
delivery ID, run ID, kind, source identity, occurrence timestamp and a narrow
resource reference. Terminal hints additionally include attempt and child IDs;
tool/permission errors include tool and error codes. Raw review text, scripts,
credentials and full logs are deliberately outside the local event schema.
When one provider event fans out to several runs, the host derives a stable
per-run envelope ID and preserves the original in `provider_delivery_id`.

The uniqueness key is `(source namespace, delivery ID)`. Repeated canonical
payloads return the original event record. A different payload under the same
key is a collision and remains unaccepted. This prevents a delivery replay from
being redirected into another run. It does not deduplicate different deliveries
describing the same incident; later triage must establish that relationship.

Run/source matching narrows the hint set. A CI event for an older source identity
must not validate the current source. A terminal event for another child or
attempt must not settle the active one. An unauthenticated event that happens
to match all fields still remains a hint.

### Recovery decisions

The projection recognizes the current planner's explicit action vocabulary.
Unknown actions, wrong run IDs, malformed revisions, missing evidence modes and
unexpected positive authority flags are rejected. The observation adapter never
edits or seals the journal. [S3, S5]

| Recovery result | Required observation-layer response |
| --- | --- |
| `RECONCILE_WRITER` | Retain ownership and reconcile the same attempt/child. |
| `RECONCILE_UNKNOWN_LAUNCH` | Resolve the original request; never create a replacement from a hint. |
| `QUERY_EXISTING_CHILD` | Query that child through the real host. |
| `WAIT_BACKOFF` | Preserve the recorded `not_before`; events do not refund attempts or shorten retry delay. |
| Any blocked result or quarantined snapshot | Keep blocked and surface the reason in the authoritative status. |
| `VERIFY_CAPTURED_OUTPUT` | Review the captured envelope through the existing recovery procedure. |
| `OVERSEER_ANALYSIS`, `OVERSEER_ADJUDICATION`, `OVERSEER_AUDIT` | Refresh current status; existing Overseer acts through authorized coordinator transport only, not a specialist dispatch. |
| `BLOCKED_ANALYSIS_ESCALATION` | Preserve the hold and contract history; no dispatch or release. |
| `PREPARE_NEXT_STAGE` | Refresh current host state, then allow the Overseer to assess the next authorized step. |
| `COMPLETE_EVIDENCE_CHAIN_UNRELEASED` | Report the completed evidence chain with release still separate. |

The imported status is explicitly unverified for origin and freshness. A future
adapter must fetch current context and authority again immediately before any
action. A status file or an `owner_decision` event is not an approval receipt.
The projection preserves the supplied synthetic/host evidence mode explicitly;
preserving that label does not authenticate it.

### Commit boundaries

Local event insertion is atomic. Future live dispatch must keep the existing
sequence: journal launch intent and reservation; publish the checkpoint; verify
publication; dispatch the exact assignment once; record the actual response;
reconcile an ambiguous response against the same request. The queue and provider
do not share a transaction. There is no exactly-once execution claim. [S3]

After a wakeup, record handling only after authoritative state has been refreshed
and persisted. A crash before the handling record may cause another status
refresh; it must not independently cause another model launch. Preserve the
same interrupted run and request IDs. Never create a new run to reset budgets.

## 5. Causal review without changing the role protocol

A useful performance investigation distinguishes a plausible correlation from a
causal explanation. The design requires a diagnosis record to identify:

1. The measured symptom, its baseline and the affected population.
2. The actual start of degradation and the relevant rollout or configuration interval.
3. Competing explanations and evidence that would distinguish them.
4. A counterexample or counterfactual check where the available evidence permits one.
5. What is observed, inferred or unresolved, and what would falsify the proposed cause.

These are proposed task-contract obligations for performance work, not additions
to every ordinary bug fix. They do not permit unsafe experimentation on a live
system. Red receives neutral requirements and primary evidence, consistent with
the existing handoff filter; it must not receive a curated success narrative.

There is a real difference from a separate pre-fix diagnosis reviewer: current
AES puts Implementer before Red. This proposal does not silently insert a new
stage or reorder the recovery state machine. When the cost or uncertainty of a
diagnosis justifies independent review before mutation, define a separate scoped,
read-only investigation engagement followed by a separately authorized repair
engagement. Keep their task relationship and total budget visible. Such a run
has a real quota cost and is not the default for routine work.

Post-deployment verification is also separate from pre-release acceptance. When
deployment is in an authorized task scope, verify the actual deployed revision,
measurement window and baseline through trusted evidence. Partial improvement
must remain visible as partial recovery; a passing code review cannot close a
remaining user-visible regression. A further repair is bounded by the existing
remediation rules, not an unlimited event-triggered loop.

## 6. Operational visibility and repair candidates

The local summary provides unique delivery counts, unhandled observations and
grouped failure reports. Tokens, monetary cost and stage duration are `null`
because this adapter has no primary usage or execution-timing feed. An unknown
metric is not zero. A configured model name is not observed execution metadata.

For the initial triage policy, three unique delivery reports with the same source,
kind, tool and error code across at least two runs in seven days create a
`NEEDS_TRIAGE` candidate in the returned JSON. These are proposed defaults for
noise reduction, not empirically optimized thresholds. Replayed deliveries do
not inflate the count. The seven-day window uses local receipt time.

A candidate must be investigated before it becomes repair work. Verify whether
the reports represent one incident, expected denial, a configuration mistake,
an external outage or a reproducible tooling defect. Permission denial is not
permission to widen access. A source outage is not permission to substitute
another model or tool after rejection.

Controlled repair means an ordinary bounded AES maintenance task with an explicit
contract, the normal writers/reviewers, focused regression evidence and a
separate release decision. The candidate generation step opens no issue or PR,
contacts nobody, dispatches nobody and changes no skill or runtime setting.
If the eventual repair changes a skill, follow the separate skill creation and
Git synchronization requirements.

A future status view should show task, stage, source revision, next awaited event,
oldest unresolved uncertainty, pending owner decision and measured resource use.
Generate routine status deterministically. Any concise operational summary must
sit beside, and never replace or edit, the exact AES technical report.

## 7. Evaluation design

Evaluate controller correctness separately from agent quality. The new local
tests check event/recovery boundary behavior. They provide no evidence that a
model diagnoses an incident correctly, produces a useful patch or writes a useful
handoff. The templates are empty, explicitly not runnable benchmark cases.

For future historical cases, freeze the original input signal and evidence that
would have been available at investigation time. Put resolutions, later traces,
previous attempts and expected findings in a grader-only environment unavailable
to the investigator. A prompt asking the model not to read the answer is not
adequate isolation. Verify hashes and access paths before a measured run.

Separate scores for causal diagnosis, proposed change quality, evidence integrity,
handoff usefulness, permission adherence and resource use. A correct onset time
cannot compensate for a wrong cause. Missing mandatory evidence cannot be
averaged away into a passing score. Report useful failures and uncertainty rather
than rewarding confident completion language.

When comparing model or skill revisions, hold input cases, tools, evidence,
permissions and stopping conditions fixed. Record requested and actually observed
model/effort separately. Use repeated trials only to resolve meaningful variance
within an explicitly chosen budget. Keep held-out cases separate from development
cases; report sample sizes and uncertainty, and do not rank models from an empty
or contaminated suite. No paid evaluation is started by this proposal.

## 8. Rollout and acceptance criteria

| Phase | Deliverable | Acceptance before progression |
| --- | --- | --- |
| 0 — Observe | This local inbox, advisory projection, summaries and empty evaluation templates. | Focused synthetic checks; preserved baseline files; clear unverified/unknown labels. |
| 1 — Read-only host adapter | Authenticated event ingestion, current recovery-status transport and a periodic reconciliation sweep. | Correct source/subscription mapping; duplicate and out-of-order events; missing-event recovery; no model launches or project mutations. |
| 2 — Durable coordinator | Verified receipts, private conditional storage, current authorization, Git-aware workspace identity, request lookup, writer fencing and account budget policy. | Harmless-project interruption and restoration evidence; no duplicate uncertain writer; current manifest selected; no authority escalation. |
| 3 — Bounded native execution | Overseer-controlled execution through a supported native host. | Preserve exact role/model/effort, fresh contexts, mandatory reviews, two remediation rounds, retained reservations and raw report transport. |
| 4 — Evaluation and reviewed repair | Curated cases, comparisons and scoped fixes for recurring verified defects. | Protected oracle, honest scores, targeted regression evidence, independent review and the applicable owner release gate. |

Phases are capability gates, not dates or completion claims. Runtime deployment
depends on actual host capabilities. The article's internal API cannot fill an
unverified gap. A ChatGPT automation, a local script or a conversation by itself
is not proof of a continuously available execution host.

Before starting new engineering work, the eventual host should reserve capacity
for all remaining mandatory review stages. The existing defaults are ten
specialist reservations per run and two per stage, with persistent backoff;
normal completion uses six specialist stages, or eight if the second repair/Blue
round is needed. These counts exclude Overseer/root consumption. Do not translate
subscription percentages to API dollars or infer account quota from them. [S3]

Rollback for Phase 0 is to stop invoking the companion and retain the observation
store. Later rollback must first reconcile active attempts and preserve their
evidence; disabling a scheduler alone does not prove remote writers stopped.

## 9. Requirements and verification map

| Requirement | Verification in this proposal or required future evidence |
| --- | --- |
| R-001 Preserve existing recovery semantics | Integration with the unchanged planner, explicit action mapping, and no journal mutation path. |
| R-002 Prevent replay retargeting | Idempotent canonical delivery tests and changed-payload collision tests, including cross-run/source changes. |
| R-003 Keep uncertainty and permissions intact | Terminal/owner hints cannot override reconciliation, blocked state, backoff or release flags. |
| R-004 Isolate sidecar writes | Separate-store initialization, project-path rejection, wrong-store rejection and read-only byte comparison. |
| R-005 Report resources honestly | Unknown usage/duration remain null; unique observations are not labeled unique incidents. |
| R-006 Bound review and repair | Candidate output is unapproved; existing AES stage and remediation limits remain in the core. |
| R-007 Reject unsupported state | Input schema, duplicate JSON keys, size limit, checksums and store-version checks. |
| R-008 Establish live readiness | Not performed. Requires Phase 1–3 host evidence, including protected storage, current authority and writer fencing. |
| R-009 Establish model improvement | Not performed. Requires a populated, isolated evaluation suite and measured trials. |

This change is direct maintenance of AES, with source research and a bounded
code review. It is not a full AES squad run and carries no Auditor verdict.

## 10. Source and provenance register

- **S1:** OpenAI, [How OpenAI's Performance Factory keeps ChatGPT fast](https://openai.com/index/how-openai-performance-factory-keeps-chatgpt-fast/), published 2026-11-19; inspected 2026-12-08. Primary architectural inspiration. The supplied InfoQ link was not independently retrievable in this review.
- **S2:** [Pinned AES project instructions](https://github.com/AstroMyth101/AES/blob/adb1dddabe861900f1d8d5eee4c1b808edd1df40/AES-Codex/AGENTS.md) and [recovery README](https://github.com/AstroMyth101/AES/blob/adb1dddabe861900f1d8d5eee4c1b808edd1df40/AES-Codex/recovery/README.md).
- **S3:** [Pinned recovery host contract](https://github.com/AstroMyth101/AES/blob/adb1dddabe861900f1d8d5eee4c1b808edd1df40/AES-Codex/recovery/HOST_INTEGRATION.md). Application interfaces and outstanding capability requirements.
- **S4:** [Pinned role definitions](https://github.com/AstroMyth101/AES/tree/adb1dddabe861900f1d8d5eee4c1b808edd1df40/AES-Codex/.codex/agents). Configuration evidence only.
- **S5:** [Pinned recovery implementation](https://github.com/AstroMyth101/AES/blob/adb1dddabe861900f1d8d5eee4c1b808edd1df40/AES-Codex/recovery/aes_recovery.py) and [assignment generator](https://github.com/AstroMyth101/AES/blob/adb1dddabe861900f1d8d5eee4c1b808edd1df40/AES-Codex/work_dispatch.py).

Revision history: 0.1 — initial design and opt-in observation implementation,
2026-12-08. No live commissioning, release approval or benchmark improvement claimed.

