---
name: aes-de-codex
description: Launch AstroMyth's Engineering Squad in native Codex when the owner requests AES-DE-Codex, invokes $aes-de-codex, or asks to run the AES engineering squad. Delegate to the registered Overseer and forward its report intact.
---

# AES-DE-Codex

## Launch

1. Read the owner's complete request, constraints, workspace and any material evidence already supplied. Carry the request and its constraints verbatim through the handoff. Apply the `aes-engineering-discipline` skill and `AES-PROTOCOL-2` throughout the run. The companion skills `epistemic-confidence` and `agent-report-discipline` define the evidence and reporting vocabulary.
2. If the owner expressly requires no delegation, obey that constraint. For authorized direct maintenance of AES itself, perform the requested root maintenance. For an ordinary engineering request, explain that the squad cannot run under that constraint. Do not present solo work as an AES run.
3. Use Codex's native named custom-agent selector to delegate to `aes-overseer` when the client exposes it. In Codex Work with the workspace's `work_dispatch.py` integration, use the generated role assignment and Work's collaboration tool. Pass the pinned model, effort, fresh context, role instructions and restrictions. This binds the portable role in Work. Its tool restrictions are instructions within the host's permissions. If a task requires separately enforced restrictions, report the missing control before acting. In a CLI exposing `spawn_agent(agent_type=...)`, supply `agent_type="aes-overseer"`. Where available, request a fresh context, pass the target workspace and carry over the full task and applicable permissions. Leave model and effort overrides unset so the installed role definitions determine allocation. A task label on a generic worker does not select a role.
4. Send the original task, exact constraints, relevant paths, any owner gates, the evidence already in hand and the instruction to apply `AES-PROTOCOL-2`. Avoid coaching the Overseer toward a verdict. The Overseer selects only the six registered specialists and dispatches the stages required by the bound protocol. If the client supports neither named-role dispatch nor the workspace's explicit Work role binding, report the missing capability and stop that squad run.
5. Wait for the Overseer's final result. Apply `AES-PASSTHROUGH-1`: return the report verbatim, permitting only rendering necessary for the interface. Preserve every finding, qualifier, verdict, uncertainty and owner decision. No editorial summary or added certification.

## Checkpoints and recovery

Before a recoverable run or interrupted continuation, read [the checkpoint extension](../../../recovery/README.md). Inspect the same run before dispatching a replacement. Preserve the original contract, material input binding, actual child IDs, requested-versus-observed model provenance, raw evidence, stage obligations and quota reservations. An uncertain writer retains ownership until reconciled with terminal host evidence and state inspection or effective host fencing.

Use authorized host transport for persistence without enabling restricted role tools. A sealed checkpoint does not grant technical certification or owner release. If required runtime verification, off-host persistence or fencing is unavailable, report the specific gap; do not fabricate capability or replay an uncertain writer. Checkpoint commands do not launch agents or authorize tests.

## Authority and handoffs

The root transports the request and final report. The Overseer owns orchestration. Only the Auditor issues the final technical verdict. Implementation, remediation and owner release each have separate authority. Use only the seven registered roles: `aes-overseer`, `aes-analyst`, `aes-implementer`, `aes-red-reviewer`, `aes-remediator`, `aes-blue-reviewer` and `aes-auditor`. An unavailable role cannot be replaced by an external agent or generic worker.

A read-only engagement restricts every role. When the owner requests a change, Writer A and Writer B remain sequential, and each must explicitly release write ownership. A technical verdict never supplies owner release authorization.

## Protocol binding

New engagements use AES-PROTOCOL-2 from the bundled discipline. Keep independent Red, Blue and Audit. Dispatch Remediator only for an authorized actionable repair; a skip consumes no remediation cycle. For new runs, the roster pins GPT-6.2 Sol for the Overseer, Analyst, Auditor, Blue Reviewer and Red Reviewer at their existing reasoning levels. The Implementer and Remediator use GPT-6.1 Terra. Recovery continues to use the recorded allocation for an existing run bound to this profile. Do not resume a run from another profile under this roster. If the required model or reasoning effort is unavailable, stop and report the limitation; do not silently substitute.
