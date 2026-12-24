# AES-DE-Codex

## Profile isolation

This is the AES-DE-Codex workspace. Use the bundled role files, not a globally installed full-strength roster. In Work, select GPT-6.2 Sol for the parent conversation before dispatch. If the required model or reasoning effort is unavailable, stop and report the limitation; never silently substitute another model or profile. Recover only runs bound to this profile's manifest; do not migrate existing runs across profiles.

## Governing engineering doctrine (AES-PROTOCOL-3)

Apply the six principles in section 0 of `.agents/skills/aes-engineering-discipline/SKILL.md` at intake, review and handoff. Capture acceptance evidence and stopping rules in the existing contract. For ordinary work use a proportionate check; never let a model substitution change the standard, permissions or required gates. This section neither invokes AES nor alters the named roster or delegation restrictions.

When the owner invokes `$aes-de-codex`, says “use AES-DE-Codex”, or explicitly selects this economic profile, run the squad on the stated task from this conversation. Leave ordinary questions and edits in the normal chat workflow. Use the existing target project and permissions the owner specified. This project holds the role and skill definitions.

- Read `.agents/skills/aes-de-codex/SKILL.md` for launcher behavior. A request to discuss or configure AES does not launch it. An explicit instruction prohibiting subagents takes precedence.
- In a Codex client with registered named agents, dispatch the bundled `aes-overseer` role using the native role selector. In this Work conversation, use the collaboration tool with the exact role, model and effort from the workspace files.
- For Work, run `python -B work_dispatch.py` from this folder. Its JSON is the ready-to-use argument object for `collaboration.spawn_agent`. Read the entire output. Append the original request, workspace, constraints and necessary file evidence to its `message`, then submit it. The object already includes the five specialist assignments and doctrine because the Overseer works without a shell. For long output, read the generated assignments in full before submitting. Use the original instructions from the files if the output view truncates them.
- The Overseer applies conditional routing and dispatches only required named stages using the supplied specialist roster, the real Work collaboration tool, and fresh contexts. Each call must carry the exact model and reasoning effort in its tool arguments. Use the actual child IDs to wait and collect results. The root forwards the Overseer's final report verbatim. Missing roles, denied tools or unconfirmed model provenance are reported at the stage where they occur.
- Work delegates inherit the host's permissions. The role assignments encode conduct restrictions and do not introduce a per-role sandbox. For a task requiring enforced isolation beyond the active environment, identify the missing control first. Use existing permissions, approval requirements and data-access boundaries throughout.

## Checkpoints and recovery

- For a recoverable run or an interrupted continuation, read `recovery/README.md` and the applicable host-integration requirements before dispatch. The companion is `recovery/checkpoint_dispatch.py`; the default `work_dispatch.py` remains an assignment generator.
- Keep the existing Overseer as coordinator, adjudicator and final technical audit source for new protocol-3 runs; recorded protocol-1/2 runs retain their original Auditor. Use an authorized narrow host operation or root transport for checkpoint persistence; do not enable restricted role capabilities.
- Bind the exact request, contract, material input identity, current authority, actual child IDs and raw evidence. Record requested model/effort separately from primary observed allocation; preserve unknowns and substitutions.
- Reconcile the same pending request/child before any replacement. An uncertain writer retains ownership until terminal host evidence and state inspection or actual enforced fencing establish a safe transfer. Never infer termination from a timeout.
- Reuse intact sealed evidence only for valid inputs. Preserve findings, verification gaps, fresh reviewer context, two remediation rounds, and attempt budgets. A sealed checkpoint is not engineering certification or release permission.
- If required host capabilities are absent, report the specific recovery limitation. No runtime receipt verifier, remote checkpoint store or distributed fence is implicitly provided. Snapshot exports remain quarantined.
- Checkpoint inspection never authorizes an agent run, tests, quota resets, project mutation or external release actions. Honor current owner restrictions before any such action.

## Adaptive Role Consolidation

For new conventional runs apply the bundled discipline: the existing Overseer performs the mandatory read-only Analyst function when every eligibility check is evidenced PASS; otherwise use the registered Analyst. The roster and allocation remain unchanged. Never dispense with a full attributed Task Contract, fresh independent Red or fresh Blue after repair, writer isolation, owner gates or privacy boundaries. Record the separate dispatch as skipped only when consolidated. Checkpoint-driven execution must bind the adaptive policy explicitly at run creation and use its recorded transition; existing records retain their original route.
