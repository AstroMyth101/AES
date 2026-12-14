# AstroMyth Engineering Squad

AES-4 runs on Antigravity. AES-Codex runs on Codex. Each implementation includes its launcher, engineering discipline and seven role definitions.

Each platform package includes the `epistemic-confidence` and `agent-report-discipline` skills used by that revision of AES. Install the package for your host from this repository.

## AES-4 for Antigravity

Copy the seven directories from `AES-4/agents` into `~/.gemini/config/agents` and all four directories from `AES-4/skills` into `~/.gemini/config/skills`. Preserve any existing local customizations when installing. After reloading the agent definitions, invoke `/aes-squad` with your task. The bundled runtime reference describes the model tiers recorded for Antigravity 2.36.0.

## AES-Codex

For a workspace installation, open `AES-Codex` as the project directory. The portable runner reads the bundled skills from its own `.agents/skills` directory. The `.codex` directory contains the role definitions and nested delegation settings. The project instructions in `AGENTS.md` describe how the host selects the Overseer.

For Codex Work, `python -B work_dispatch.py` prepares the configured role roster. For a local Codex CLI and Python 3.11 or later, run the following command from `AES-Codex`, supplying the path to the project under review.

~~~powershell
python aes_codex.py --workspace <project-directory> --read-only "Review the current changes."
~~~

The full squad requires a host that supports the documented dispatch method, models and permissions. The engineering discipline can also be used independently.

## Engineering protocol

New AES engagements use **AES-PROTOCOL-2**: risk-proportionate pathways, explicit completion and resource bounds, no no-op Remediator dispatch, and independent Blue Review and Audit including on clean runs. Existing checkpoint records retain their original protocol.

## Checkpoints and recovery

AES-Codex includes an opt-in [checkpoint and recovery extension](AES-Codex/recovery/README.md) with a transactional local journal, preserved stage evidence and model provenance, interrupted-writer reconciliation, bounded attempts, and read-only recovery status. The existing assignment generator and configured roles are unchanged. Live runtime verification, off-host persistence and distributed writer fencing require the explicit host integration described with the extension.

## Coordination adoption proposal

The opt-in [coordination observations](AES-Codex/coordination/README.md) companion records local event hints, preserves recovery decisions in read-only advisory views, and surfaces recurring tool failures for triage. Its [adoption design](AES-Codex/coordination/ADOPTION.md) maps the Performance Factory reference architecture onto AES and defines the remaining host, durability, evaluation and reviewed-repair work. It is an offline reference implementation: no webhook service, agent dispatch, live recovery activation or autonomous repair is included.

## License

Copyright 2026 AstroMyth. Licensed under the [Apache License 2.0](LICENSE).
