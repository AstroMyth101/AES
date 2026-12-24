# Host integration contract — no live connector included

Status: protocol-3 integration contract; protocol-1/2 histories retain their recorded semantics. All interface names below are **application interfaces to implement**, not claims that Codex Cloud or ChatGPT Work exposes them today. Prior evidence is retained; current verification is synthetic only.

## 1. Preserve AES authority

The existing Overseer remains the sole AES operational coordinator. The root
transports the request, approved checkpoint operations, and final report. The
existing Overseer performs the final audit in protocol 3. Recorded protocol-1/2 runs retain the separate Auditor. Neither checkpoint code
nor root transport acquires engineering or release authority.

The current Overseer and Analyst have shell access disabled. Do not enable their
shell, apps, plugins, or permission-request tools to make persistence work.
Instead, a trusted host service or root transport performs narrow checkpoint
operations at the Overseer's request, within already authorized artifact
locations. If that integration cannot be provided, report checkpoint persistence
as unavailable. Conversation-only memory remains the existing behavior.

The reference modules are packaged in the recovery directory beside the existing AES-DE-Codex launcher infrastructure. The generator and CLI retain their entry points; new bundles use six-role AES-PROTOCOL-3. Select recovery explicitly through an authorized host integration. The project and launcher instructions point to this contract.

## 2. Required host capabilities

| Proposed interface | Required meaning | When unavailable |
|---|---|---|
| authorize_current(action, scope, run) | Check the live owner/policy/host permissions and any actual gate evidence | Do not perform that action |
| snapshot_workspace(scope) | Quiescent material state, repository identity, HEAD/index/worktree/untracked material, dependency and environment identities, and unrelated changes | Do not certify evidence reuse |
| durable_publish(snapshot, expected_version, epoch) | Private immutable object plus conditional manifest update; return authenticated receipt and readable version | Do not dispatch or advance to another role |
| dispatch_once(request_id, exact_assignment, scope) | One host-authorized attempt with original role, model, effort, fresh context and restrictions; preserve raw result | Never replace this with a speculative model/API bridge |
| lookup_request(request_id, optional_child_id) | Authoritative status or explicit inability to determine whether the request was accepted | Keep unknown launches blocked |
| allocation_evidence(child_id) | Provider/runtime metadata with field semantics and original evidence reference | Leave model and/or effort unknown |
| quiesce_writer(child_id, epoch) | Prove terminal execution or enforce revocation/isolation so an old worker cannot write | Retain ownership; do not launch a replacement writer |
| publish_status(run) | Read-only operational status, not an altered technical report | Return the available status in the current interaction |

Host APIs that expose only a conversation ID, configuration file, selected model
label, or agent self-description do not necessarily expose actual allocation.
The adapter must distinguish what each field proves. Do not import AES-4's
Antigravity transcript conventions into Codex without verifying the Codex host.

The prototype's receipt_verifier callback must validate receipt origin, request
and child binding, terminal-state semantics, and the provenance of any allocation
fields. It must not merely accept a dictionary's source or evidence_kind labels.
Preserve the raw primary tool result and its field extraction path in the receipt.
A callback that always returns True is not a production verifier.

## 3. Commit and dispatch protocol

1. Re-read current authority and material input identity. Check the owner request,
   contract, source/role/doctrine identity, permissions, stage prerequisites,
   current workspace ownership, budgets, and persistent backoff.
2. For protocol 3, handle OVERSEER_ADJUDICATION with Journal.adjudicate and
   OVERSEER_AUDIT with Journal.finalize_audit through this same trusted transport.
   These are existing-coordinator operations, not new agent dispatches. Verify
   source authority, current revision and artifact binding; retain the record.
   If a V2 or V3 repair has been definitively denied before any attempt reservation,
   and independent review remains authorized, the host may verify the denial
   decision and call Journal.skip_pending_remediation with current context,
   authority, revision and decision reference. Durably publish that recorded
   transition before asking for the next role. Never use it for an active or
   previously attempted writer, an unknown launch, or a merely missing gate.
   Otherwise, ask Journal.prepare for the exact next role. It atomically reserves the stage
   attempt and workspace claim and records DISPATCH_INTENT, including the stable
   request ID, configured model/effort, and exact handoff.
3. Export a consistent snapshot and publish the new intent off-host. Verify the
   remote version/digest. The local file's existence is insufficient.
4. Recheck the live permission boundary and fencing epoch immediately before
   sending the exact assignment through the supported native host. Send once.
   If the response is lost, do not infer that the request failed.
5. Record the actual returned child ID and the raw host acknowledgement using
   Journal.acknowledge. Persist that checkpoint remotely.
6. Query the same child as needed. Respect service Retry-After and bounded host
   polling; do not spend a model call to check a status that a tool can report.
7. When the host confirms termination/completion, capture the unaltered report,
   machine-readable packet artifacts, primary evidence, and a quiescent resulting
   workspace identity in one local transaction.
8. Validate the checkpoint envelope and required artifacts. Writers additionally
   need explicit write-ownership relinquishment and state inspection. Seal the
   evidence envelope; preserve failed/partial checks and contradictions.
9. Publish that sealed checkpoint remotely before dispatching another role.
   A remote publication failure stops progression. Do not silently switch to
   local-only recovery while claiming remote durability.
10. At the end, retain the exact raw audit report and verdict from the existing
    Overseer for protocol 3, or the recorded Auditor for protocols 1/2. Forward the
    actual Overseer report under AES-PASSTHROUGH-1. Owner acceptance, release,
    publication, external messages, and payment remain separate actions.

The commit-to-dispatch gap cannot be closed by SQLite alone: the database and
remote model provider do not share a transaction. Provider request-id
idempotency can reduce ambiguity only if the host actually documents and
implements it. This proposal makes no exactly-once execution claim.

## 4. Durable remote manifest

Use one private, authorized persistence namespace per project/controller
authority. An immutable snapshot object should be identified by SHA-256 and a
monotonic checkpoint revision. Maintain a separately authenticated, conditional
manifest pointer with at least:

~~~json
{
  "schema": 1,
  "run_id": "<stable owner-task run>",
  "checkpoint_revision": "<monotonic revision>",
  "event_tip_sha256": "<hash-chain tip>",
  "snapshot_sha256": "<exported bytes>",
  "object_version": "<provider version or immutable object ID>",
  "previous_manifest_version": "<CAS precondition>",
  "fencing_epoch": "<current coordinator generation>",
  "task_contract_sha256": "<accepted contract>",
  "authorization_scope_ref": "<original scoped authority>",
  "pending_attempts": ["<stable request IDs>"],
  "publication_receipt": "<primary store evidence>"
}
~~~

The placeholders are interface definitions, not real receipts. Do not put tokens,
credentials, financial history, or employer/site data into a public Git repository
as a convenient checkpoint store. No new hosting service is selected or
commissioned by this proposal. Select from a location the owner has actually
authorized and validate its conditional-write and retention behavior.

Publishing has its own ambiguous-response case. If an upload or manifest update
times out, look up the same immutable key/version and verify the bytes before
retrying it. Do not convert a storage timeout into another agent start.

## 5. Recovery after loss of a host

1. Fetch the **latest authenticated remote manifest**, not merely a plausible
   older snapshot. Verify its revision, object version, digest, scope, and event
   chain. An old but internally consistent database can still be stale.
2. Inspect the snapshot in quarantine. The supplied export marks it snapshot-only;
   the prototype exposes no method to clear that protection.
3. Reacquire the single authoritative coordinator generation using a conditional
   write. Reconcile every pending launch with the provider. Account for the old
   coordinator and all writer-capable children.
4. A lease timeout is not proof that a previous writer stopped. Either obtain
   terminal evidence and inspect its workspace, or enforce a real fence through
   revoked execution rights, an isolated per-attempt worktree/sandbox, or a write
   proxy that checks the current generation. A numeric token in an LLM prompt
   does not fence filesystem writes.
5. Rebuild the material workspace identity, including partial authorized writes
   and unrelated pre-existing work. Never automatically reset or clean it to a
   historical commit.
6. Reuse sealed artifacts only if their binding remains valid for the next
   decision. Reconcile the same interrupted stage before retrying it. Preserve
   run identity, exact protocol and bundle, finding IDs, skipped-stage history,
   actual remediation cycles, dispatch reservations, and all actual model
   observations. For legacy records with no protocol marker, use V1 without
   rewriting historical state or replacing attached evidence.
7. Activate a replacement controller only through the real host's verified
   restoration path. This activation is deliberately outside the reference
   prototype. If latest revision, termination, or fencing cannot be established,
   stay blocked and report the exact missing fact.

For same-host recovery, reopening the current journal is sufficient for its
local state machine. If SQLite needs to recover a hot rollback journal, that is
an authorized control-plane storage operation; a strictly read-only connection
may fail closed until storage recovery can be performed. Never delete a journal
file to force a database open.

## 6. Account-wide quota integration

The code accounts for **specialist dispatch reservations** per run: defaults are
10 total, at most 2 per stage, with persisted exponential retry delay starting
at 60 seconds and capped at 3,600 seconds. A failed or uncertain start retains
its reservation. V2 enforces contract caps where smaller, including elapsed
time and the 0–2 actual cycle cap. A clean run uses five specialist stages. A
Historical V2 Red-clean run in which initial Blue finds a defect and two real repair cycles
follow uses nine stages. An interrupted stage can consume multiple attempts
but does not create more cycles. No-op skips consume neither.

This is not a token-cost estimate and does not enforce the account's subscription
quota. The host must account for Overseer launches/restarts, parent work, other
runs, token/cost reservations, observed actual usage, and service limits. Keep
unknown usage unknown. Do not reset the budget by creating a new run ID for the
same interrupted task. No automatic banked-reset use or paid top-up is proposed.

A suitable live policy would reserve capacity for all remaining mandatory
reviews before releasing a writer; pause expensive new work below the owner's
actual reserve; continue read-only status/reconciliation; obey Retry-After; and
stop on exhausted budget without substituting a cheaper model.

## 7. Operational capability requirements

A live host integration must establish the following capabilities:
conditional off-host writes; latest-manifest selection; old-writer fencing;
request/child reconciliation; real model metadata semantics; preservation of
read-only and storage scopes; account-wide budget controls; an end-to-end
interruption/restore with a harmless project; and unaltered technical-report
transport. Application of the reference extension does not establish those capabilities. The owner waived additional tests for application; no live or paid validation was performed, and no independent technical verdict is claimed. Do not launch validation agents or tests without a new instruction authorizing them.

### Adaptive analysis transport

For new opt-in Protocol 3 records, handle OVERSEER_ANALYSIS locally with the
existing Overseer, never by submitting a specialist intent. The trusted host
adapter must bind the actual coordinator identity, allocation and exact decision
digest to its receipt and verify that binding through its receipt verifier.
The coordinator transport must record the decision before either writer can be
prepared, persist the journal through the existing authorized mechanism, and
re-read after interruption instead of replaying a child. See README for the
payload and hold behavior. Do not widen shell, connector or publication access;
a missing verifier, identity, evidence, or isolation capability is a blocker.
