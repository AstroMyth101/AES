# AES-DE-Codex checkpoint and recovery extension

Status: approved protocol-3 implementation for new runs; historical protocol-1/2 behavior retained. Live host qualification remains outstanding.
Host integration remains explicit and separate from the assignment transport.

## Available capabilities

- Transactional SQLite stage journals with immutable, content-addressed evidence
  and a hash-chained history.
- Original request/contract retention; exact requested role/model/effort;
  separately attributed runtime allocation observations.
- Sequential stage ownership, retained uncertain-writer claims, and reconciliation
  of partial mutations without automatic rollback.
- Reuse of sealed evidence when its material input binding remains valid.
- Per-run and per-stage specialist attempt limits, persistent backoff, and the
  existing two-round remediation limit.
- Read-only assignment previews/status and consistent quarantined snapshot export.

The Python modules do not launch, resume, terminate or pay for an agent, mutate
a target project, or authorize a release. A host-mode runtime receipt requires
an explicit trusted receipt verifier. No live verifier, remote-storage driver,
or distributed writer fence is supplied by this reference extension.

## Entry points

From AES-DE-Codex, preview the configured assignment without launching it:

~~~sh
python3 -B recovery/checkpoint_dispatch.py preview --bundle . --role aes-blue-reviewer
~~~

For an existing journal, obtain a read-only recovery decision:

~~~sh
python3 -B recovery/checkpoint_dispatch.py status \
  --store /authorized/external-state/journal.sqlite \
  --run RUN_ID \
  --context /authorized/current-context.json \
  --authority /authorized/current-authority.json
~~~

The context and authority objects must come from the current trusted host. A
permissive JSON file is not an authorization grant or proof of runtime identity.
Neither command dispatches an agent.

The original entry point remains available; new bundles omit the standalone Auditor:

~~~sh
python3 -B work_dispatch.py
~~~

That command generates assignments. It does not itself create a checkpoint or
make future work remotely recoverable.

## Integration API

The host imports Journal from aes_recovery.py. Its lifecycle methods are:

| Method | Purpose |
|---|---|
| create | Create an explicitly authorized store outside protected project roots. |
| new_run | Bind the exact request, material inputs, authority ceiling, roster and budgets. |
| prepare | Reserve and persist a stage intent before any separately authorized dispatch. |
| acknowledge | Record the real host child ID and primary receipt. |
| capture | Atomically retain terminal output, artifacts and resulting context. |
| seal | Validate the evidence envelope and ownership prerequisites; it does not certify engineering success. |
| reconcile_terminal | Account for a proven terminated/interrupted attempt and its mutations before a same-stage retry. |
| skip_pending_remediation | Record an explicitly denied, never-attempted V2 repair without consuming a cycle or dropping independent review. |
| adjudicate | Record the existing Overseer's finding decisions; choose repair or closeout without spawning an agent. |
| finalize_audit | Validate and preserve the existing Overseer's final report and audit duties without a specialist attempt. |
| plan | Return a deterministic read-only next-action decision. |
| record_coordinator | Preserve Overseer provenance separately from specialist attempt accounting. |
| export_snapshot | Publish a consistent local snapshot in quarantine; establish no off-host durability claim. |

Use checkpoint_dispatch.load_bundle with the AES-DE-Codex directory to bind the
inspected dispatcher and current role/doctrine inputs. Use bound_roster to carry
the doctrine to fresh role contexts. The original dispatcher is pinned by its
Git blob identity; changing it requires an explicit compatibility review.

Keep the checkpoint operation behind the current host's authorization and receipt
verification. For protocol 3 the existing Overseer owns orchestration and final audit;
protocol-1/2 runs retain their recorded Auditor authority. Do not enable shell/apps/plugins for restricted
roles to make the journal accessible.

Read [HOST_INTEGRATION.md](HOST_INTEGRATION.md) before connecting any live runtime
or external persistence. When durable recovery is required but the necessary host
capability is unavailable, report that specific block. Do not manufacture a
receipt, infer a stopped writer from a timeout, relaunch an uncertain attempt, or
silently continue while claiming durability.

## Protocol 3 review and closeout

New runs use six configured roles, with two specialist dispatches on an eligible
consolidated clean path (Implementer and Red), or three on the separate path
(Analyst, Implementer and Red). The existing Overseer adjudicates and audits;
no second Overseer or standalone Auditor is launched for closeout.

Red and Blue provide a review_summary with status COMPLETE, BLOCKED or
INCONCLUSIVE, workspace_sha256 and evidence_refs, plus a verification_ledger
accounting for every V obligation. An empty ledger alone is not a clean review.
Completed reports can disclose missing evidence; such evidence still prevents PASS.

After sealing Red or Blue, plan returns OVERSEER_ADJUDICATION. Call adjudicate
with decisions for every open finding, an attributable decision_ref,
current_context, current authority and expected_revision. Each decision contains
disposition (FIX, DEFER, DISMISS, INVESTIGATE or BLOCK), reason and evidence_refs.
Only explicit FIX IDs may be assigned to the Remediator. Actual repair always
routes to fresh independent Blue. An incomplete report or investigation leads
to closeout with an evidence gap; it cannot be presented as a clean pass.

When plan returns OVERSEER_AUDIT, the same Overseer calls finalize_audit through
bounded host transport. Supply report bytes, audit_record, current_context,
authority and expected_revision. Optional evidence contains additional primary
bytes whose digests the audit references. The record retains all existing audit
obligations and adds scope, mutation_accounting, residual_risk, evidence_gaps,
basis and the exact finding_dispositions. Finalization consumes no child attempt.
A technical verdict still grants no owner release authority.

The small routing policy is maintained in core/policy.py at repository root and
copied into each portable bundle by scripts/sync_profile_code.py. The standard
recovery engine and Work assignment generator are also generated into the economic
profile. Use --check to detect drift; historical fixture bytes are never regenerated.
Prompt restrictions and JSON validation are not live host isolation or proof that
a reviewer's claim is true. A trusted host adapter remains required for live recovery.

## Preserved assurance and quota rules

A new run defaults to AES-PROTOCOL-3. Pass the protocol from `load_bundle`
when opening a new run for an explicitly pinned bundle. The journal binds the
original request, contracts, evidence and roster; a version selector never
updates an already-running journal.

Historical V2 routing: Analyst → Implementer → Red → authorized actionable repair if
needed → independent Blue → Auditor, with fresh Blue after each actual repair.
After clean Red, `blue_initial` can discover a blocker and still reach
`remediator_1` then `remediator_2` if the contract permits. A skipped stage
records a reason and consumes no specialist attempt, ownership, or cycle.
Cycle accounting counts distinct numbered stages with a confirmed started child;
retrying the same reconciled stage is another attempt, not a new cycle. A
reservation without a verified start is not proof of a cycle and cannot be
blindly retried. `plan` exposes these distinctions. Auditor requires sealed Red,
at least one sealed independent Blue and a sealed Blue after each started repair.
Owner release remains separate.

If write permission is definitively revoked or an applicable repair gate is explicitly
denied after routing but before any attempt reservation, `plan` can expose
`undispatched_repair_skip_available` while still reporting `BLOCKED_PERMISSION`.
An authorized host may call `Journal.skip_pending_remediation` with the current
context and authority, current revision, and a reference to the verified denial
decision. The transaction retains the findings, reservations, sealed evidence and
owner gates; it records the skip and advances to initial Blue or to Audit when
the applicable independent Blue has already sealed. It does not dispatch anyone.
A missing gate is not a denial; a previously reserved attempt (including an
interrupted one) is ineligible and must follow existing reconciliation rules.
The host must verify the denial and separately authorize subsequent dispatches.

Stored records without a protocol marker are legacy V1. Keep their immutable
receipts and route unchanged (including the original first Remediator stage);
do not relabel an old run, convert its stages, or reuse its evidence under
changed bundle context. To use V3 on subsequent work, start a separately
authorized run using the new bundle. SQLite schema and historical hashes are
unchanged.

Contract V2 adds `assurance_pathway`, `risk_rationale`, `completion_criteria`
(C-* condition plus linked V-* IDs), `resource_budget` (attempts, per-stage
attempts, elapsed seconds, actual remediation cycles, and compute scope), and
`escalation_conditions`. The reference journal enforces the smaller of host and
contract attempt caps, elapsed ceiling, and cycle cap. The host enforces
provider/token/cost scopes and recognizes escalation facts. Missing mandatory
evidence or exhausted resources never become an audit pass.

Defaults: 10 specialist reservations per run, 2 attempts per stage, and retry
delay starting at 60 seconds with exponential growth capped at 3,600 seconds.
Unknown/failed launches retain their reservation. These are local attempt
ceilings, not account-wide token/cost limits; the host must also account for the
Overseer, parent work, and other runs. Never reset the run ID to evade a budget.

Material input drift blocks automatic reuse. The regular-file snapshot helper is
for quiescent fixtures; it rejects Git workspaces, links and unsupported entries.
Operational Git-aware snapshots and real old-writer exclusion belong to the host.

## Evidence and adoption record

Historical evidence belongs to the original AES-Codex package and is not evidence of this derived profile. Run the synthetic suite below to generate fresh results for AES-DE-Codex. Synthetic tests do not prove live host dispatch, off-host restore, production fencing or independent agent certification.

To rerun the synthetic suite without launching agents:

~~~sh
python3 -B run_checks.py
~~~

The synthetic legacy fixtures are adapted from Apache-2.0 AES source, with their license retained. They test legacy protocol compatibility with the derived profile roster; they are not original historical run records.

## Adaptive analysis opt-in (new Protocol 3 runs)

The updated coordinator explicitly passes `analysis_policy="adaptive-v1"` to
`Journal.new_run` only for a new, manifest-bound Protocol 3 run. Calls omitting it
retain the existing separate Analyst behavior; Protocol 1/2 reject the opt-in.
Never change a stored run's policy or load it under a different bound bundle.

`plan` returns `OVERSEER_ANALYSIS`. This is a coordinator action, not a child
dispatch. Through the existing authorized checkpoint transport call
`resolve_analysis(run_id, checks=..., contract=..., receipt=...,
current_context=..., authority=..., expected_revision=..., evidence=...)`.
Use the exact keys in `ANALYSIS_CHECKS`; each row is
`{"status":"PASS|FAIL|UNKNOWN","basis":"reason","evidence_refs":["sha256"]}`.
Every PASS must cite actual evidence (supply bytes via evidence); negative or
unknown checks require a reason. The journal checks structure and binding, not
the truth or sufficiency of the assessment. The seven checks correspond to the
bundled doctrine. An owner-required separate Analyst makes
`no_specialist_or_separate_author_required` FAIL. Any non-PASS routes to Analyst
with contract=None. All PASS requires a valid LOW/LIGHTWEIGHT contract, no known
unknowns, open analyst gates and explicit `privacy_boundary` with nonempty
destination_visibility, audience, permitted_content, approved_attribution,
connector_limits and unresolved_checks=[].

The receipt must be from the actual existing Overseer (running or completed),
with actual coordinator request/agent IDs, requested versus observed runtime
allocation and `analysis_binding_sha256` equal to object_digest of the following
mapping (canonical JSON as implemented by the journal):

```python
{
    "run_id": run_id, "revision": expected_revision,
    "request_ref": state["request_ref"], "context": current_context,
    "authority": authority, "checks": checks, "contract": contract,
}
```

A live receipt verifier must independently attest the role, runtime identity,
decision binding and actual allocation, not accept a coordinator-generated JSON
label as proof. Missing verifier blocks host acceptance; mismatch blocks, and
unknown allocation is retained unless mandatory allocation requires it to block.
A synthetic receipt only qualifies the synthetic test domain.

The atomic transition preserves the checks, contract bytes/hash, primary evidence
refs, actual coordinator receipt and provenance. Consolidation records a skipped
Analyst dispatch (not sealed or passed), reserves zero child attempts, and routes
to Implementer. Separate analysis routes to the actual Analyst; the accepted
contract is sealed by the existing Analyst path. The roster and model pins are
unchanged. Red and post-repair Blue remain independent fresh children; reusing
a coordinator or prior child identity cannot seal independent review. Reopening
the database returns the recorded route, not permission to replay; stale
revisions, changed inputs, unauthorized writes and other workspace claims block.

Recheck before dispatch. If disqualifying evidence appears after acceptance,
stop affected work. For unchanged bound inputs, reconcile active ownership first
then call `hold_adaptive_analysis` with attributable reason, evidence bytes,
current authority/context and revision; further dispatch and audit are blocked.
Changed material inputs already block on drift. The current journal does not
support in-place contract revisions: preserve old evidence, budget consumed and
remaining limits; obtain any necessary owner authorization and link a new
separate-analysis run using remaining authority/budget. Do not reset caps or
quietly relabel a run. No algorithm here can prove a host's independent execution,
and neither a route nor an audit grants release authority.

For adaptive-policy runs the final structured audit must explicitly retain the
recorded `analysis_route` and `analysis_decision_ref`; these attest attribution,
not independent engineering review.
