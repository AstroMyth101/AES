# Runtime binding

## Target and limits

Select `gpt-6.3-astra` with `persistent` reasoning for the Overseer. Read the host's current supported model and effort list at launch. This package carries a target configuration; it does not make every Codex client support that target or add a missing capability.

Maintain separate fields for availability, requested allocation, dispatch acceptance and observed execution. A runtime-provided model/mode observation can confirm actual execution; the model's own claim cannot. If only the target and accepted dispatch are available, report actual execution as unverified. Observed fallback to another model or mode blocks further dependent S-AES execution until corrected or the user authorizes a changed configuration. Preserve completed work.

Inspect only interfaces needed for the task. Record relevant capabilities as `confirmed`, `unavailable` or `unknown`: model/effort selection; fresh contexts; child and nested dispatch; concurrency; tools; permissions; artifact storage; cancellation and status inspection; independent verification environments; and measurable resource usage. Do not require irrelevant capabilities merely to fill a form.

Persistent mode does not by itself promise unlimited context, uninterrupted wall-clock execution, durable storage, recovery, background scheduling, tool availability or quota savings. Check each required capability independently. Configure no unrequested automation.

## Work collaboration binding

When the host exposes `collaboration.spawn_agent` with model and reasoning selectors, the launcher submits:

```json
{
  "task_name": "s_aes_overseer",
  "fork_turns": "none",
  "model": "gpt-6.3-astra",
  "reasoning_effort": "persistent",
  "message": "Complete Overseer doctrine and authorized task-local handoff"
}
```

Replace the message with the actual bundled doctrine and task. Use the real returned child ID to observe, coordinate and collect results. Do not use a placeholder or invent a tool receipt. This is an explicit binding of the portable role to a supported generic worker, not a claim that a named custom role is registered.

An already confirmed Persistent Astra root may take the Overseer role directly. Otherwise the launcher transports the task and results; the delegated Overseer commands the team. If nested dispatch is unavailable but the root can spawn specialists, the root may execute the Overseer's explicit dispatch instructions and relay raw results. Record that transport arrangement, keep the Overseer in command and maintain one budget. If neither path can provide independent workers, report the limitation accurately.

The optional `scripts/prepare_dispatch.py` emits the binding with bundled references and supplied task/context. It reads local input and emits JSON; it makes no model call and writes no checkpoint. Inspect its complete output privately before dispatch. It does not verify capability claims in a context file. Missing runtime preflight cannot be repaired by generating JSON.

Assign each specialist an actual available model and effort, a fresh context where supported, a unique task name, clear role, bounded task and scope, relevant source/evidence, authorization and privacy boundary, permitted tools, stopping conditions and shared-budget allocation. Explicit model/effort settings with `fork_turns: "none"` avoid accidental inheritance when using this binding. Inherit only when the allocation is intended and confirmed. Do not assume a fresh worker inherits the conversation or the skill.

Specialist allocations are selected by the Overseer. Analysis, construction, review, domain expertise and acceptance are functions it may combine or split. Preserve independence where a function assesses its own authorship. Pick from current capabilities and owner constraints; no fixed legacy roster is required.

## Named-role clients

If a client genuinely supports installed custom agent definitions, use the bundled `s-aes-overseer` role through that client's documented selector. The repository definition pins the same target and directs the role to this package's doctrine. Confirm that the client recognizes the role and mode before dispatch.

Do not assume a Work task name registers a CLI role, or that installing this personal skill also installs a custom agent into every device or project. The skill's explicit Work binding can operate without a registered named role. Clients with different configuration schemas need a documented adapter; never guess a configuration key or silently substitute another model.

## Permissions and isolation

Role instructions constrain conduct within the host's permissions. They do not create a security sandbox, revoke inherited tools or enforce process-level isolation. If a task requires enforced isolation, inspect whether the host actually provides it and block the dependent action when absent. Use authorized alternatives only within the existing boundary.

Capacity is a shared pool: count the launcher, Overseer and every active descendant. A four-slot host leaves at most two simultaneous specialists when the launcher and delegated Overseer occupy the other slots. Actual capacity may differ; read it live. Do not start redundant workers just to fill slots. Reconcile a writer's terminal state before reclaiming its scope.

For context compaction or host interruption, follow the checkpoint procedure in the doctrine. A cancelled request may have succeeded externally; inspect its receipt and destination before retry. Save no private run data in this public package.

