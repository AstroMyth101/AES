# AES-DE-Codex checkpoint and recovery extension

Status: owner-approved reference extension; AES-PROTOCOL-2 applied 2026-12-11.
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

From AES-DE-Codex, preview the unchanged configured assignment without launching it:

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

The original command remains available and unchanged:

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
| plan | Return a deterministic read-only next-action decision. |
| record_coordinator | Preserve Overseer provenance separately from specialist attempt accounting. |
| export_snapshot | Publish a consistent local snapshot in quarantine; establish no off-host durability claim. |

Use checkpoint_dispatch.load_bundle with the AES-DE-Codex directory to bind the
inspected dispatcher and current role/doctrine inputs. Use bound_roster to carry
the doctrine to fresh role contexts. The original dispatcher is pinned by its
Git blob identity; changing it requires an explicit compatibility review.

Keep the checkpoint operation behind the current host's authorization and receipt
verification. Retain the Overseer's existing orchestration authority and the
Auditor's technical authority. Do not enable shell/apps/plugins for restricted
roles to make the journal accessible.

Read [HOST_INTEGRATION.md](HOST_INTEGRATION.md) before connecting any live runtime
or external persistence. When durable recovery is required but the necessary host
capability is unavailable, report that specific block. Do not manufacture a
receipt, infer a stopped writer from a timeout, relaunch an uncertain attempt, or
silently continue while claiming durability.

## Preserved assurance and quota rules

A new run defaults to AES-PROTOCOL-2. Pass the protocol from `load_bundle`
when opening a new run for an explicitly pinned bundle. The journal binds the
original request, contracts, evidence and roster; a version selector never
updates an already-running journal.

V2 routing: Analyst → Implementer → Red → authorized actionable repair if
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
changed bundle context. To use V2 on subsequent work, start a separately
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
