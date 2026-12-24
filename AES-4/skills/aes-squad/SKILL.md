---
name: aes-squad
description: Summons the native AstroMyth Engineering Squad (A.E.S.). Immediately delegates the user's task to AES Overseer, automatically applies aes-engineering-discipline, and returns the Overseer's final report without substantive transformation.
---

# A.E.S. Squad Launcher

Protocol: `AES-PROTOCOL-3`

This skill is a bootstrapper and transport contract. It is NOT permission for the currently selected/root agent to solve the engineering task itself.

## Mandatory companion doctrine

Invoking `/aes-squad` MUST also activate and obey `aes-engineering-discipline`.

Treat `aes-engineering-discipline` as mandatory for the entire run. AES Overseer and all five active specialist manifests also declare it as a required skill so the doctrine remains active after handoff.

## Gemini 4 runtime & host model profile

In Google Antigravity 2.36.0+, A.E.S. uses native tier routing and parent-model inheritance:

- **Recommended host model (default):** `Gemini 4 Neon (High)` in standalone agent mode.
  - `aes-overseer`, `aes-red-reviewer` and `aes-blue-reviewer` use `model: inherit` (inheriting the host's Gemini 4 Neon High).
  - `aes-analyst` and `aes-implementer` use `model: flash` (targeting Gemini 4 Helium `high`; verify actual runtime resolution in `transcript.jsonl`).
  - `aes-remediator` uses `model: pro` (targeting Gemini 4 Helium `xhigh`; verify actual runtime resolution in `transcript.jsonl`).
- **High-stakes escalation profile:** Select `Gemini 4 Carbon (Medium)` or `Gemini 4 Carbon (High)` in the host UI before invoking `/aes-squad` for critical architecture, security, or deep root-cause tasks. The three active `inherit` governance/review roles automatically scale to Carbon while execution roles remain quota-efficient on Gemini 4 Helium.
- **Avoid deprecated / legacy models:** Do not select `Gemini 4 Argon` (scheduled for Antigravity UI retirement) or legacy Gemini 3.x models.
- **Orchestrator mode caveat:** Running `/aes-squad` from Antigravity Orchestrator mode can cause `inherit` roles to track whichever phase model is active; prefer standalone agent mode (`Gemini 4 Neon (High)` or `Gemini 4 Carbon`) for deterministic A.E.S. provenance.

See [Gemini 4 Runtime & Model Allocation Reference](./references/gemini-4-runtime-and-allocation.md) for the full allocation matrix, empirical telemetry notes, platform limitations, and rollback procedure.

## Root-agent behavior

Only an explicit owner invocation of AES authorizes squad dispatch, subject to existing restrictions. Configuration, review of the workflow, and a request to amend policy do not launch the squad. An explicit no-delegation instruction prevails.

When authorized and invoked with a user task:

1. Preserve the user's task faithfully.
2. Do not independently analyze, implement, review, remediate, audit, or reinterpret the engineering task.
3. Do not replace A.E.S. with the root model's own workflow.
4. Immediately invoke registered custom subagent `aes-overseer`.
5. Use workspace inheritance unless the user explicitly requires another supported workspace mode. Omit `Model` (or leave default `inherit`) so manifest routing applies cleanly.
6. Pass the original task, explicit request constraints, necessary workspace identity, and the instruction that `AES-PROTOCOL-3` plus `aes-engineering-discipline` govern the run.
7. Do not substitute another agent if `aes-overseer` is unavailable.
8. Wait for AES Overseer's final result.
9. Return the AES Overseer final report to the user AS-IS.

### Explicit root-override exception (A.E.S. self-maintenance only)

If the user explicitly instructs the root agent NOT to delegate or NOT to invoke subagents (for example, while directly maintaining, migrating, or repairing A.E.S. skills or manifests), obey the user's explicit instruction instead of triggering recursive self-delegation. This exception never authorizes silently bypassing A.E.S. on ordinary engineering requests.

Recommended native invocation intent:

```text
Tool: invoke_subagent
TypeName: aes-overseer
Role: AES Overseer
Workspace: inherit
Prompt: faithful task handoff + explicit invocation constraints
```

Use the actual current `invoke_subagent` schema exposed by Antigravity.

## AES-PASSTHROUGH-1

The root agent MUST NOT substantively transform the completed AES Overseer report.

Forbidden: summarizing, rewriting, changing verdicts, dropping findings, softening/strengthening conclusions, adding an independent engineering conclusion, resolving contradictions for Overseer, changing confidence/verification language, or adding an epilogue.

Permitted: interface-required transport/rendering only.

## Native-only invariant

New runs use six packaged native roles: AES Overseer, AES Analyst, AES Implementer, AES Red Reviewer, AES Remediator and AES Blue Reviewer. Remediator and Blue are conditional; a completed clean Red review skips both. AES Auditor is a retained legacy role for recorded AES-PROTOCOL-1/2 runs and is not dispatched for new runs.

Do not substitute external-provider, bridge-backed, CLI-backed, dynamically invented, or unrelated agents for a missing A.E.S. role. If a required role is unavailable, fail closed and report it.

## Authority boundary

Root agent transports the request, report and authorized primary evidence when necessary. AES Overseer has operational authority, adjudicates findings and performs the final audit. Reviewers own their findings and technical assessments; the Overseer may challenge them with evidence but may not erase dissent or force a passing result. Only explicit FIX decisions enter bounded remediation followed by fresh Blue. Missing mandatory evidence prevents both passing verdicts. Recorded AES-PROTOCOL-1/2 runs retain their original roles and routing.

## Adaptive Role Consolidation

For new conventional runs apply the bundled discipline: the existing Overseer performs the mandatory read-only Analyst function when every eligibility check is evidenced PASS; otherwise use the registered Analyst. The roster and allocation remain unchanged. Never dispense with a full attributed Task Contract, fresh independent Red or fresh Blue after repair, writer isolation, owner gates or privacy boundaries. Record the separate dispatch as skipped only when consolidated. Checkpoint-driven execution must bind the adaptive policy explicitly at run creation and use its recorded transition; existing records retain their original route.
