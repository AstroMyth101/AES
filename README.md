# AstroMyth Engineering Squad

AES-4 runs on Antigravity. AES-Codex and its economic variant, AES-DE-Codex, run on Codex with seven role definitions. **S-AES** is a standalone S-Class formation for a GPT-6.3 Astra Persistent Overseer with an adaptive specialist team.

The conventional platform packages include the `epistemic-confidence` and `agent-report-discipline` skills used by that revision of AES. S-AES includes its own self-contained doctrine, runtime binding and run records. Install the package for your host from this repository.

## AES-4 for Antigravity

Copy the seven directories from `AES-4/agents` into `~/.gemini/config/agents` and all four directories from `AES-4/skills` into `~/.gemini/config/skills`. Preserve any existing local customizations when installing. After reloading the agent definitions, invoke `/aes-squad` with your task. The bundled runtime reference describes the model tiers recorded for Antigravity 2.36.0.

## AES-Codex

For a workspace installation, open `AES-Codex` as the project directory. The portable runner reads the bundled skills from its own `.agents/skills` directory. The `.codex` directory contains the role definitions and nested delegation settings. The project instructions in `AGENTS.md` describe how the host selects the Overseer.

For Codex Work, `python -B work_dispatch.py` prepares the configured role roster. For a local Codex CLI and Python 3.11 or later, run the following command from `AES-Codex`, supplying the path to the project under review.

~~~powershell
python aes_codex.py --workspace <project-directory> --read-only "Review the current changes."
~~~

The full squad requires a host that supports the documented dispatch method, models and permissions. The engineering discipline can also be used independently.

## AES-DE-Codex (Downgraded Efficiency)

Open `AES-DE-Codex` as a separate workspace or invoke `$aes-de-codex` with its bundled definitions. The economic profile retains the original protocol and reasoning efforts, replacing Astra with Sol and Sol with Terra. It does not guarantee a particular quota saving or model availability under a given subscription.

For Work, select Sol for the parent and run `python -B work_dispatch.py` from that directory. For the local CLI, use:

~~~powershell
python aes_de_codex.py --workspace <project-directory> --read-only "Review the current changes."
~~~

Keep profile installations and recovery runs separate; do not silently substitute models or reuse checkpoints across profiles. See [recovery](AES-DE-Codex/recovery/README.md) for the variant's synthetic test procedure. Live runtime/model availability and independent certification remain unverified.

## S-AES — S-Class AstroMyth Engineering Squad

[S-AES](S-AES/README.md) gives the Overseer full operational command of staffing, workflow, available specialist models and reasoning, tools, integration and remediation within the authorized mission and shared resource budget. It preserves independent findings and acceptance evidence. Its required Overseer target is `gpt-6.3-astra` with `persistent` reasoning; runtime availability and observed execution are recorded separately.

Invoke `$s-aes` or explicitly request S-AES. The [self-contained skill](S-AES/.agents/skills/s-aes/SKILL.md) includes the launch instructions and a Work dispatch-argument generator. S-AES uses **S-AES-PROTOCOL-1**, without a fixed seven-agent roster or universal two-cycle remediation limit. AES-Codex and AES-DE-Codex remain separate and unchanged.

## Engineering protocol

New conventional AES engagements use **AES-PROTOCOL-2**: risk-proportionate pathways, explicit completion and resource bounds, no no-op Remediator dispatch, and independent Blue Review and Audit including on clean runs. Existing checkpoint records retain their original protocol.

## Checkpoints and recovery

AES-Codex includes an opt-in [checkpoint and recovery extension](AES-Codex/recovery/README.md) with a transactional local journal, preserved stage evidence and model provenance, interrupted-writer reconciliation, bounded attempts, and read-only recovery status. The existing assignment generator and configured roles are unchanged. Live runtime verification, off-host persistence and distributed writer fencing require the explicit host integration described with the extension.

## Coordination adoption proposal

The opt-in [coordination observations](AES-Codex/coordination/README.md) companion records local event hints, preserves recovery decisions in read-only advisory views, and surfaces recurring tool failures for triage. Its [adoption design](AES-Codex/coordination/ADOPTION.md) maps the Performance Factory reference architecture onto AES and defines the remaining host, durability, evaluation and reviewed-repair work. It is an offline reference implementation: no webhook service, agent dispatch, live recovery activation or autonomous repair is included.

## License

Copyright 2026 AstroMyth. Licensed under the [Apache License 2.0](LICENSE).

