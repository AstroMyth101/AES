# AES-Codex checkpoint and recovery extension

Status: owner-approved reference extension, applied 2026-12-08. Host integration
is explicit and remains separate from the unchanged AES assignment generator.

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

From AES-Codex, preview the unchanged configured assignment without launching it:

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
| plan | Return a deterministic read-only next-action decision. |
| record_coordinator | Preserve Overseer provenance separately from specialist attempt accounting. |
| export_snapshot | Publish a consistent local snapshot in quarantine; establish no off-host durability claim. |

Use checkpoint_dispatch.load_bundle with the AES-Codex directory to bind the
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

The extension keeps Analyst → Implementer → Red → Remediator #1 → Blue #1 →
optional Remediator #2/Blue #2 → Auditor. Zero findings still require the first
Remediator and Blue stages. Missing mandatory evidence blocks positive audit
acceptance, and owner release remains separate.

Defaults: 10 specialist reservations per run, 2 attempts per stage, and retry
delay starting at 60 seconds with exponential growth capped at 3,600 seconds.
Unknown/failed launches retain their reservation. These are local attempt
ceilings, not account-wide token/cost limits; the host must also account for the
Overseer, parent work, and other runs. Never reset the run ID to evade a budget.

Material input drift blocks automatic reuse. The regular-file snapshot helper is
for quiescent fixtures; it rejects Git workspaces, links and unsupported entries.
Operational Git-aware snapshots and real old-writer exclusion belong to the host.

## Evidence and adoption record

The owner approved the proposal and directed application without further tests.
The original 49-test synthetic run is retained under evidence/ with its source
hashes; it was not rerun during application. The two reference Python modules,
test runner and existing synthetic test sources were copied unchanged.

The historical run exercised process interruption, duplicate delivery,
concurrency, ownership, provenance, permissions, budgets, stage obligations,
corruption and quarantined export on Python 3.12.16 / SQLite 3.53.1 / Linux.
It is not evidence of live Codex allocation, off-host restore, production fencing,
or independent AES Red/Blue/Auditor certification.

The existing tests and pinned fixtures remain available for a future authorized
test task. Do not run them merely because a recovery command is requested. If
testing is later authorized, run the following from this recovery directory:

~~~sh
python3 -B run_checks.py
~~~

The fixtures are original Apache-2.0 AES source, with their license retained.
