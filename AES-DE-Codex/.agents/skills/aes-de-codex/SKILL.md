---
name: aes-de-codex
description: Launch AstroMyth's Engineering Squad in native Codex when the owner requests AES-DE-Codex, invokes $aes-de-codex, or explicitly selects the economic AES profile. Delegate to the registered Overseer and forward its report intact.
---

# AES-DE-Codex

## Profile selection

Launch only on explicit AES-DE-Codex selection; never substitute this economic profile for AES-Codex or a generic AES request. Keep recorded runs and model assignments separate.

## Launch

1. Read the owner's complete request, constraints, workspace and any material evidence already supplied. Carry the request and its constraints verbatim through the handoff. Apply the `aes-engineering-discipline` skill and `AES-PROTOCOL-3` throughout the run. The companion skills `epistemic-confidence` and `agent-report-discipline` define the evidence and reporting vocabulary.
2. If the owner expressly requires no delegation, obey that constraint. For authorized direct maintenance of AES itself, perform the requested root maintenance. For an ordinary engineering request, explain that the squad cannot run under that constraint. Do not present solo work as an AES run.
3. Use Codex's native named custom-agent selector to delegate to `aes-overseer` when the client exposes it. In Codex Work with the workspace's `work_dispatch.py` integration, use the generated role assignment and Work's collaboration tool. Pass the pinned model, effort, fresh context, role instructions and restrictions. This binds the portable role in Work. Its tool restrictions are instructions within the host's permissions. If a task requires separately enforced restrictions, report the missing control before acting. In a CLI exposing `spawn_agent(agent_type=...)`, supply `agent_type="aes-overseer"`. Where available, request a fresh context, pass the target workspace and carry over the full task and applicable permissions. Leave model and effort overrides unset so the installed role definitions determine allocation. A task label on a generic worker does not select a role.
4. Send the original task, exact constraints, relevant paths, any owner gates, the evidence already in hand and the instruction to apply `AES-PROTOCOL-3`. Avoid coaching the Overseer toward a verdict. The Overseer selects only the five registered specialists and dispatches the stages required by the bound protocol. If the client supports neither named-role dispatch nor the workspace's explicit Work role binding, report the missing capability and stop that squad run.
5. Wait for the Overseer's final result. Apply `AES-PASSTHROUGH-1`: return the report verbatim, permitting only rendering necessary for the interface. Preserve every finding, qualifier, verdict, uncertainty and owner decision. No editorial summary or added certification.

## Checkpoints and recovery

Before a recoverable run or interrupted continuation, read [the checkpoint extension](../../../recovery/README.md). Inspect the same run before dispatching a replacement. Preserve the original contract, material input binding, actual child IDs, requested-versus-observed model provenance, raw evidence, stage obligations and quota reservations. An uncertain writer retains ownership until reconciled with terminal host evidence and state inspection or effective host fencing.

Use authorized host transport for persistence without enabling restricted role tools. A sealed checkpoint does not grant technical certification or owner release. If required runtime verification, off-host persistence or fencing is unavailable, report the specific gap; do not fabricate capability or replay an uncertain writer. Checkpoint commands do not launch agents or authorize tests.

## Authority and handoffs

The root transports the request, primary evidence when needed, and final report. The existing Overseer owns orchestration, materiality adjudication and final audit. Active roles are `aes-overseer`, `aes-analyst`, `aes-implementer`, `aes-red-reviewer`, `aes-remediator` and `aes-blue-reviewer`. Remediator and Blue are conditional. `aes-auditor` is retained only for recorded AES-PROTOCOL-1/2 recovery. Do not dispatch it for new runs or replace a missing specialist with an unbound generic worker. Technical review remains separate from authorship; owner release remains separate from the technical verdict.

A read-only engagement restricts every role. When the owner requests a change, Writer A and Writer B remain sequential, and each must explicitly release write ownership. A technical verdict never supplies owner release authorization.

## Protocol binding

New engagements use AES-PROTOCOL-3 from the bundled discipline. Run independent Red, explicit Overseer adjudication and Overseer audit. A completed clean Red review skips Remediator and Blue; only authorized FIX decisions enter bounded repair followed by fresh independent Blue. Skips consume no remediation cycle. Missing review or mandatory evidence cannot qualify for a passing verdict. For new runs, the roster pins GPT-6.2 Sol for the Overseer, Analyst, Blue Reviewer and Red Reviewer at their existing reasoning levels. The Implementer and Remediator use GPT-6.1 Terra. Recovery continues to use the recorded protocol and allocation for an existing run bound to this profile. Do not resume a run from another profile under this roster. If the required model or reasoning effort is unavailable, stop and report the limitation; do not silently substitute.

## Adaptive Role Consolidation

For new conventional runs apply the bundled discipline: the existing Overseer performs the mandatory read-only Analyst function when every eligibility check is evidenced PASS; otherwise use the registered Analyst. The roster and allocation remain unchanged. Never dispense with a full attributed Task Contract, fresh independent Red or fresh Blue after repair, writer isolation, owner gates or privacy boundaries. Record the separate dispatch as skipped only when consolidated. Checkpoint-driven execution must bind the adaptive policy explicitly at run creation and use its recorded transition; existing records retain their original route.
