---
name: s-aes
description: Run S-AES, the standalone S-Class AstroMyth Engineering Squad, with a GPT-6.3 Astra Persistent Overseer exercising full operational command over an adaptive specialist team. Use when the user explicitly invokes S-AES, SAES, S-AES-Codex, @s-aes or $s-aes for an engineering task. Support discussion and maintenance without launching a squad; do not replace AES-Codex or AES-DE-Codex or select this formation for a generic AES request.
---

# S-AES

**S-Class AstroMyth Engineering Squad · Version 1.0.0 · S-AES-PROTOCOL-1**

Give the Overseer full operational control of the authorized mission: choose the team, methods, order of work, tools, model allocation, parallelism, implementation strategy, verification depth and remediation. Preserve the user's objective, permissions, explicit limits and evidence integrity.

Use this package independently. Keep AES-Codex, AES-DE-Codex and their recorded runs unchanged. S-AES does not inherit their fixed roster, stage sequence, coordinator-only tool restrictions or universal two-cycle remediation ceiling. Apply its own doctrine below, the six shared engineering principles, and all applicable host and user requirements.

## 1. Identify the requested operation

- For a question, comparison, installation or maintenance request, do that work without launching an engineering mission.
- For an explicit S-AES execution request, launch under existing authorization. Resolve routine implementation choices autonomously. Ask only for a material missing decision, permission, increase beyond an owner-imposed hard resource limit or unavailable mandatory runtime configuration. A host limit requires a supported authorized configuration change; approval alone cannot remove it.
- For a resume, locate the existing run and reconcile its state before creating agents or repeating actions. Keep its original protocol, evidence, budgets and authority.
- Honor a prohibition on delegation. Useful direct work may continue if authorized; describe it accurately and do not claim an independently verified S-AES team run.

## 2. Establish the runtime before dispatch

Read [runtime binding](references/runtime.md). Inspect the current host's model catalogue, dispatch schema, tools, permission boundary and concurrency limits through supported interfaces. Do not inspect credentials or private sessions.

Require this Overseer target:

| Field | Required value |
| --- | --- |
| Model | `gpt-6.3-astra` — GPT-6.3 Astra |
| Reasoning / mode selector | `persistent` |
| Work dispatch context | `fork_turns: "none"` with an explicit, minimized handoff |
| Role | S-AES Overseer |

The model identifier and selector are a configuration target, not evidence of execution. Record availability, requested configuration and actual runtime observations separately. A selector accepted by a dispatch tool establishes an accepted request; it does not independently prove the model that executed it. Preserve unknowns and record any substitution. Do not infer persistence from a long answer, a role name, self-identification or a saved file.

If the required target is unavailable, stop only the dependent S-AES launch and finish useful authorized preparation. Obtain direction before substituting the mandatory Overseer model or mode. A missing optional convenience script is not a runtime blocker: use the documented native binding when supported.

## 3. Bind the Overseer

Read [Overseer doctrine](references/overseer.md) and [run records](references/records.md) in full. Convey them with the task-local handoff to the actual Overseer.

If reliable host metadata confirms the current agent already runs the required model and mode, it may serve as Overseer directly. Otherwise use an available native role selector with the installed S-AES role, or the explicit Work binding in the runtime reference. Do not present a generic task label as a registered role.

For Work, the optional argument generator is:

```bash
python3 scripts/prepare_dispatch.py --request-file /authorized/task.txt --workspace /authorized/project --context-file /authorized/context.txt
```

Run it relative to this skill directory, or use its resolved absolute path. The context file is optional; supply all material constraints, permission boundaries, runtime observations and evidence by another supported handoff if it is omitted. Add `--read-only` when the user requested a read-only engagement. The generator only prepares JSON; submit it through the real collaboration tool after inspection. It does not launch agents or verify the host.

Pass the original objective, exact material requirements, existing authorization, relevant workspace and artifact revisions, disclosure boundaries, available capabilities, current restrictions and known evidence. Send only context the recipient needs. Use a fresh context and preserve critical input preconditions; avoid leaking unrelated conversation or prior success narratives.

## 4. Execute with delegated command

The assigned Overseer owns the mission and follows the doctrine. It may create, combine, replace, recall and redirect specialist roles, including analyst, implementer, reviewer, domain expert, tester, release engineer and independent acceptance assessor. These are functions, not a mandatory seven-agent roster.

The Overseer may inspect, run tools, implement, repair and integrate when efficient and authorized. Any work it authors still requires independent assessment. Give reviewers neutral requirements and primary artifacts. Preserve their findings; let the Overseer control the response and delivery decision.

Choose specialist models and reasoning from the currently available, authorized catalogue. Give the Overseer discretion to reallocate them within the shared budget, with no invented model identities, unavailable levels or silent changes to owner-pinned assignments. Account for all descendants and retries.

Remain engaged until the acceptance conditions are met or a real stopping condition applies. Keep the user informed about meaningful progress and decisions. Persistence does not authorize infinite retries, unapproved background jobs, quota resets, unsupported tools or bypassing a denied action.

## 5. Close and report

Collect actual child results and independent acceptance evidence. Distinguish delivery state, technical assessment, runtime provenance and release authorization. Do not translate a blocker or missing mandatory evidence into a pass.

Report concisely: delivered result and links, important decisions, observed verification, remaining limitations, runtime target versus observed execution, and any specific next action. Preserve source findings and technical meaning when preparing a privacy-safe report for its intended audience.

**Trust the process, not the model.**

