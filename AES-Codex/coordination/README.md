# AES-Codex coordination observations

Version 0.1 reference implementation, proposed for review. This opt-in companion
records local event hints and explains a supplied recovery decision. It does not
run AES, schedule a background service, connect a webhook, call an API, change a
project, or modify a recovery journal.

The [adoption design](ADOPTION.md) explains the full architecture and remaining
host work. [Evaluation preparation](evaluation/README.md) covers future model and
workflow comparisons. These helpers are separate from the unchanged launchers,
role definitions and checkpoint extension.

## What is available

| Capability | Current behavior |
| --- | --- |
| Local event inbox | Transactional SQLite insertion, stable delivery identity, replay deduplication and conflicting-delivery rejection. |
| Scope filtering | Run and source identity matching; terminal hints also require matching attempt and child IDs. |
| Advisory planning | Preserves blocked, backoff and reconciliation decisions supplied by the recovery planner. Every result remains unauthorized for dispatch or release. |
| Read-only summaries | Counts unique observations and unhandled hints; reports unknown tokens, cost and stage duration as null. |
| Recurring failure triage | Groups structured tool/permission failures. Defaults: at least three unique delivery reports across two runs in seven days. Produces candidates, never repairs. |
| Evaluation preparation | Empty input/oracle templates and a controlled comparison procedure. No completed benchmark or model-quality score. |

An event's source name, timestamp, child ID or resource reference is a claim.
This module has no source authentication mechanism. `source_verified` and all
authorization flags remain false. SHA-256 checks detect accidental changes to
selected local records; they do not authenticate the source or protect against
a privileged writer replacing the database.

## Local demonstration

Requires Python 3.11 or newer and its standard library. From this directory,
choose an existing private directory outside the target project for the store.
The store must be a new path; initialization refuses to overwrite a file.
These examples use shell variables; replace the paths for your host.

```sh
AES_EVENT_STORE=/private/existing-directory/aes-observations.sqlite
AES_TARGET_PROJECT=/absolute/path/to/target-project
python3 -B coordination.py init --store "$AES_EVENT_STORE" --project "$AES_TARGET_PROJECT"
python3 -B coordination.py ingest --store "$AES_EVENT_STORE" --event examples/event.json
python3 -B coordination.py plan --store "$AES_EVENT_STORE" --run synthetic-demo --status examples/recovery-status.json --source-identity synthetic-revision-a
python3 -B coordination.py summary --store "$AES_EVENT_STORE"
```

The example inputs are synthetic. Ingesting the same event again returns the
same event ID with `inserted: false`. Changing its payload while retaining the
source and delivery ID fails rather than silently retargeting it.

For a real observation, obtain a current status through the existing
`recovery/checkpoint_dispatch.py status` command using the trusted host's current
context and authority. The `plan` command imports that JSON as unverified input;
it cannot establish its origin or freshness. The event's `source_identity` must
be the same opaque identity used by that current context. Do not invent a new
identity format or use a branch name when the host's identity is a commit binding.

## Handling an observation

After separately checking the authoritative source and recording the resulting
status/evidence, a host operator may record that an event was handled:

```sh
python3 -B coordination.py handled --store "$AES_EVENT_STORE" --event-id 1 --observation-ref synthetic:status-observation-1
```

The sample reference is synthetic. In live integration, use an actual private
observation reference. This command records the caller's assertion of handling;
it does not authenticate the reference, acknowledge an agent, release a writer,
or advance the recovery journal. Identical repeated handling is idempotent;
rewriting the reference fails. A handled delivery replay stays handled.

Record handling only after the authoritative refresh has been persisted. If the
refresh/handling boundary is interrupted, another read-only refresh is safe.
Never interpret that retry as permission to submit another agent request.

## Operational boundaries

- Keep private observations outside public repositories. Only narrow metadata
  fields are accepted; raw logs, review text and credential fields are excluded.
  A permitted string can still contain sensitive data: the caller must redact it.
- Source namespaces must be stable and distinguish provider installations or
  hosts whose delivery identifiers might overlap. A delivery ID is unique within
  its source namespace across all runs.
- For one provider event delivered to several subscribed runs, a host must derive
  a distinct stable envelope delivery ID per run and retain the original in the
  optional `provider_delivery_id`. Reusing one envelope ID across runs is a
  collision. Neither identifier authenticates the provider.
- Source matching is an opaque equality check, not proof that a commit is current.
  Host event validation must establish repository, task, subscription, attempt,
  permissions and freshness before acting.
- At most 1,000 unhandled records are shown per run. `backlog_truncated: true`
  requires explicit backlog handling; the projection never authorizes work.
  This bounds returned output, not scanning work across handled history.
- Counts represent unique delivery reports, not necessarily unique incidents.
  Several alerts may describe one failure. Candidate triage must deduplicate
  related incidents before drawing conclusions or creating repair work.
- Summaries cover local receipt time, not the untrusted source timestamp. They
  stream record validation and aggregate within one read transaction, excluding
  receipt times later than the current local clock. They are bulk queries, not
  constant-time dashboards. No retention or
  compaction service is supplied. Use bounded scopes and plan storage limits
  before persistent service operation.
- Read-only views use SQLite read-only connections. Ingest and handling commands
  write only the separate observation database. Concurrent writers use SQLite
  transactions with a five-second lock timeout; a lock error is reported.
- The project-location guard and file permissions are convenience protections,
  not sandboxing against adversarial filesystem changes. Production ownership,
  parent-directory permissions and event transport belong to the host.
- A local database persists only while that disk does. This companion adds no
  off-host restore, distributed fence, authenticated runtime receipt or account
  quota enforcement. Follow the existing recovery host contract for those.

## Verification

Run only the new module's synthetic checks from this directory:

```sh
python3 -B -m unittest discover -s tests -v
```

The integration check creates a temporary synthetic recovery journal and calls
the existing planner. It does not run the historical recovery test suite, launch
a specialist or invoke a model. [Validation evidence](VALIDATION.md) states the
observed results and remaining limits. A local check is not an AES Auditor verdict.

## Rollback

Stop using this companion and retain its private database for inspection. The
existing AES launcher and recovery journal do not depend on it. No migration of
their schema or installed role/skill definitions is required by this proposal.

