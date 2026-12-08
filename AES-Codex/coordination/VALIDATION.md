# Validation record

Status: verified within the local synthetic scope below. This record is not an
AES Auditor verdict, a live-host certification or a release authorization.

## Observed execution

- Date: 2026-12-08; exact UTC timestamp in the machine-readable summary.
- Runtime: Python 3.12.16, SQLite 3.53.1, Linux.
- Command: `python3 -B -m unittest discover -s tests -v`, from this directory.
- Result: **22 tests passed**, exit code 0. The final recorded run took 0.167 seconds.
- The documented synthetic CLI lifecycle completed seven successful invocations:
  initialize, ingest, replay, plan, summarize, mark handled and summarize again.
- All four example/template JSON files parsed successfully. The evaluation
  templates remain empty and explicitly marked `template_only`.

Primary local execution outputs are retained as [test results](evidence/test-results.txt),
[CLI results](evidence/cli-results.json) and a [summary with source and evidence hashes](evidence/test-summary.json).

## Covered failure modes

The checks exercise replay deduplication before and after handling, conflicting
delivery identities, concurrent duplicate insertion, cross-run/source/child
mismatches, preserved writer and unknown-launch reconciliation, blocked and
backoff states, no authority from positive status or owner hints, synthetic/host
label preservation, unknown resource metrics, failure-candidate thresholds,
read-only byte preservation, immutable handling records, malformed and oversized
inputs, duplicate JSON keys, project-local/wrong-store protection, corruption,
failure-index tampering, clock anomalies and explicit provider fan-out.

One integration check imports the unchanged recovery core, creates a temporary
synthetic journal, reserves an Analyst intent, and observes its actual
`RECONCILE_UNKNOWN_LAUNCH` decision. Passing that decision through the companion
preserves the pending attempt and leaves the recovery database bytes and reserved
attempt count unchanged. No agent is launched by that check.

## Targeted maintenance review

A separate read-only reviewer identified two moderate findings after the initial
18-test implementation. The sole writer corrected them, and the reviewer
inspected the fixes and corresponding checks without executing tests.

| Finding | Correction | Review outcome |
| --- | --- | --- |
| Supplied recovery evidence mode was lost in advisory output. | Preserve `recovery_evidence_mode` while keeping source/freshness verification false. | Closed by targeted static inspection. |
| Summaries bypassed the record-integrity checks used by planning. | Stream shared hash/schema/index validation inside the same read transaction as aggregation. | Closed by targeted static inspection. |

Related changes standardized finite-clock checks, excluded future receipt times
from summary windows, retained provider delivery references for per-run fan-out,
and documented output limits separately from database scanning work. The final
22-test run includes the resulting focused checks.

The reviewer did not supply an AES technical verdict. Its findings and closure
assessment are separate from the writer's observed test execution.

## Preserved baseline

The source baseline is
`AstroMyth101/AES@adb1dddabe861900f1d8d5eee4c1b808edd1df40`.
The installed recovery core and all seven role files matched their pinned Git
blob identities before this work. The patch adds `AES-Codex/coordination/` and
one navigation section in the root README. It does not modify the role roster,
model/effort selections, `work_dispatch.py`, `aes_codex.py`, project instructions,
installed skills, recovery schema or recovery implementation.

The existing recovery suite's 49-test result remains historical and unchanged.
It was not rerun here. The new integration check described above calls that core
on a new synthetic fixture; it is not a rerun of the historical test suite.

## Limits

The checks do not validate live event signatures, supported execution-host APIs,
real model allocation, Git-aware material snapshots, off-host persistence,
restoration, distributed writer fencing, account quota enforcement or model
quality. No live AES run, deployment, automated repair or paid API evaluation
was performed. Those capabilities require the staged evidence described in the
[adoption design](ADOPTION.md) and existing recovery host contract.

The observation database is local caller-controlled metadata. Hashes and
immutable-row triggers are not authentication against a privileged storage
writer. The implementation makes no exactly-once remote execution guarantee.
