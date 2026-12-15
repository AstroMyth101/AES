# S-AES

**S-Class AstroMyth Engineering Squad · 1.0.0 · S-AES-PROTOCOL-1**

S-AES is a standalone engineering formation led by a **GPT-6.3 Astra (Persistent)** Overseer. The Overseer controls the team, workflow, available specialist models and reasoning, tool use, implementation, integration and remediation within the authorized mission.

Independent assessors own their findings and technical assessments. The Overseer owns the operational response and delivery decision. The user retains the objective, permissions and explicit resource limits.

## Command model

| Area | S-AES behavior |
| --- | --- |
| Overseer | Required target: `gpt-6.3-astra` with `persistent` reasoning. |
| Team | Dynamically selected roles and available models; no fixed seven-agent roster. |
| Workflow | Chosen and revised by the Overseer as evidence changes. |
| Tools and implementation | The Overseer may inspect, run tools, implement, repair and integrate within existing authority. |
| Remediation | Adaptive attempts within one finite mission budget; no universal two-cycle ceiling. |
| Independent verification | Required for an independently verified completion; preserved findings and final-artifact evidence. |
| Parallel work | One writer per shared mutable resource, with isolated work and explicit integration ownership. |
| Recovery | Preserved contract, child IDs, ownership, evidence, action receipts and consumed budget. |
| Privacy | Bounded channels, approved identity and audience checks before external actions. |

Apply the six engineering principles: Intent Fidelity, Proportional Assurance, Production Priority, Independent Verification, Model Independence and Economic Efficiency. Make code easy to debug.

## Use the skill

Install or open the self-contained [s-aes skill](.agents/skills/s-aes/SKILL.md) and explicitly request S-AES:

> Use S-AES to complete the requested engineering change, preserve the existing behavior and provide independent verification.

The skill is named `s-aes`; it recognizes S-AES, SAES and S-AES-Codex. Questions, configuration and installation requests do not launch a mission. Generic AES requests continue to use their existing formation.

For Work hosts exposing compatible collaboration tools, prepare the dispatch arguments from this directory:

```bash
python3 work_dispatch.py --request-file /authorized/task.txt --workspace /authorized/project --context-file /authorized/context.txt
```

The context file is optional. Add `--read-only` for a read-only engagement. Python 3.8 or later is sufficient for the generator. Inputs must contain only task-local information authorized for the selected runtime.

The generator emits JSON and makes no agent call. The launcher must inspect current model availability, capabilities and authorization, then submit the result through the actual collaboration tool. The payload includes the Overseer doctrine, runtime guidance, records and task inputs. It uses a fresh context and pins the requested Overseer model and effort.

The `.codex/agents/s-aes-overseer.toml` definition supports clients that recognize that custom-agent format. Confirm the client's role discovery and `persistent` support before using it. The explicit Work binding works without registering a custom role. Preserve existing client configuration when installing; this package does not change other formations.

## What installation establishes

This package supplies instructions, a dispatch-argument generator, record templates and an optional native role definition. Installation does not prove a live Persistent mission has run, change the current conversation's model, grant tools, provide a sandbox, start background execution or make checkpoints durable. Record target, accepted request and observed execution separately. Report an unavailable mandatory target instead of silently substituting another model.

S-AES keeps its own runs and protocol. AES-Codex, AES-DE-Codex and their checkpoints remain unchanged; their workflow and remediation limits still apply to their own runs.

## Package map

- [Launcher skill](.agents/skills/s-aes/SKILL.md)
- [Overseer doctrine](.agents/skills/s-aes/references/overseer.md)
- [Runtime binding](.agents/skills/s-aes/references/runtime.md)
- [Run record templates](.agents/skills/s-aes/references/records.md)
- [Dispatch generator](.agents/skills/s-aes/scripts/prepare_dispatch.py)
- [Native role definition](.codex/agents/s-aes-overseer.toml)

## Validate locally

```bash
python3 tests/test_prepare_dispatch.py --script .agents/skills/s-aes/scripts/prepare_dispatch.py
```

The CLI tests exercise synthetic inputs, layout independence, exact dispatch fields, read-only propagation, validation errors and absence of file mutation. They make no model calls and do not establish live runtime availability or engineering performance.

## License

Copyright 2026 AstroMyth. Licensed under the repository's [Apache License 2.0](../LICENSE).

**Trust the process, not the model.**

