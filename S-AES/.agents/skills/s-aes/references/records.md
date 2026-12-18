# Proportionate run records

Contents: [Contract](#mission-contract) · [Runtime](#runtime-and-dispatch-record) · [Handoff](#specialist-handoff) · [Evidence](#finding-and-evidence-entry) · [Checkpoint](#checkpoint-and-resume-record) · [Report](#completion-report)

Use these templates within the mission's existing authorized record. Combine sections when practical; do not create parallel ledgers or expose private records in a public repository. Keep requirement and finding IDs stable throughout a run.

## Mission contract

```text
RUN / PROTOCOL / CONTRACT VERSION
Objective:
Required outcomes R-001...:
Prohibited actions P-001...:
Preserved invariants I-001...:
Scope and target workspace/artifact revision:
Acceptance evidence V-001... -> requirement/invariant:
Risk and assurance rationale:
Already-authorized actions and release scope:
Actual owner decisions still needed, if any:
Audience, visibility, allowed data and attribution:
Approved channels and unresolved disclosure checks:
Owner/host hard limits and their authority/source:
Finite planning envelope: time; total dispatches/attempts; active agents;
  observable compute/spend allocation; verification/recovery reservation:
Planning revisions, rationale and cumulative consumption:
Budget basis and unmeasurable dimensions:
Escalation and stopping conditions:
Known unknowns:
```

## Runtime and dispatch record

```text
Required Overseer: gpt-6.3-astra / persistent
Availability: supported | unavailable | unknown
Availability source and time:
Requested model / effort / context:
Dispatch receipt and real child ID:
Observed execution model / effort and primary source, or unknown:
Relevant capabilities, permission and concurrency limits:
Root-as-Overseer, nested dispatch or root transport arrangement:
Allocation changes and rationale:
```

## Specialist handoff

```text
Assignment / role / parent / actual child ID:
Objective and exact relevant constraints:
Input preconditions and neutral primary artifacts:
Artifact revision / evidence references:
Owned mutation scope and integration owner, or read-only:
Allowed tools, authorization and data boundary:
Model/effort requested and rationale:
Allocated time/dispatch/attempt budget; nested delegation allowance:
Required output and acceptance criteria:
Stop conditions and next communication:
On completion: results, evidence, mutations, open findings,
  consumed/reserved resources and explicit writer release:
```

## Finding and evidence entry

```text
Stable finding ID / severity:
Exposure / realistic trigger and safeguards:
Confidence and evidence-strength rationale:
Materiality / smallest correction and added complexity:
Overseer decision FIX | DEFER | DISMISS | INVESTIGATE | BLOCK and rationale:
Requirement or invariant:
Artifact revision / environment:
Primary observation, check and result:
Evidence state and coverage limits:
Impact and closure evidence required:
Disposition and authority for any accepted risk:
Remediation attempt / changed hypothesis / budget allocation:
Independent recheck and resulting classification:
Contrary evidence and unresolved questions:
```

## Checkpoint and resume record

```text
Run / protocol / contract version / authorized private destination:
Objective, hard constraints and existing authority:
Runtime target, observations and capability gaps:
Artifact revisions and relevant baseline changes:
Real active/completed child IDs and last observed state:
Writer/resource ownership, including uncertain operations:
Completed work, primary evidence and open findings:
Budget consumed, reserved, remaining and accounting uncertainty:
Last confirmed action receipt and any uncertain external effects:
Next evidence-producing action and safe continuation condition:
On resume: actual state inspected, actions/children reconciled,
  affected evidence revalidated and ownership transfer established:
```

## Completion report

```text
Delivery state:
Independent technical verdict, assessor and assessed revision:
Result / artifact links:
What changed and why:
Requirements and actual verification evidence:
Remaining findings, risk and coverage limitations:
Mutation accounting and outstanding child/operation state:
Budget used / remaining / unknown:
Requested vs observed runtime provenance:
Release action authorized / performed / verified, or specific gate:
Next action only if completion remains blocked or paused:
```

