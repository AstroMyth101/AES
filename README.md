# AstroMyth Engineering Squad

Protocol 3 is approved and source rollout is underway. Offline checks cover local routing and historical compatibility; live host qualification has not been performed. Installed-profile status must be verified for each environment.

AES-4 runs on Antigravity. AES-Codex and its economic variant, AES-DE-Codex, run on Codex with six active roles under AES-PROTOCOL-3. The former Auditor definition is retained only for recorded legacy runs. **S-AES** is a standalone S-Class formation for a GPT-6.3 Astra Persistent Overseer with an adaptive specialist team.

The conventional platform packages include the `epistemic-confidence` and `agent-report-discipline` skills used by that revision of AES. S-AES includes its own self-contained doctrine, runtime binding and run records. Install the package for your host from this repository.

## AES-4 for Antigravity

Copy the six active role directories from `AES-4/agents` into `~/.gemini/config/agents` and all four directories from `AES-4/skills` into `~/.gemini/config/skills`. The active roles are Overseer, Analyst, Implementer, Red Reviewer, Remediator and Blue Reviewer. Keep the legacy `aes-auditor` definition with its original protocol only when resuming recorded older runs. Preserve any existing local customizations when installing. After reloading the agent definitions, invoke `/aes-squad` with your task. The bundled runtime reference targets Gemini 4 Helium for execution tiers alongside the platform mechanics recorded for Antigravity 2.36.0; live Helium telemetry remains unverified.

## AES-Codex

For a workspace installation, open `AES-Codex` as the project directory. The portable runner reads the bundled skills from its own `.agents/skills` directory. The `.codex` directory contains the role definitions and nested delegation settings. The project instructions in `AGENTS.md` describe how the host selects the Overseer.

For Codex Work, `python -B work_dispatch.py` prepares the configured role roster. For a local Codex CLI and Python 3.11 or later, run the following command from `AES-Codex`, supplying the path to the project under review.

~~~powershell
python aes_codex.py --workspace <project-directory> --read-only "Review the current changes."
~~~

The full squad requires a host that supports the documented dispatch method, models and permissions. The engineering discipline can also be used independently.

## AES-DE-Codex (Downgraded Efficiency)

Open `AES-DE-Codex` as a separate workspace or invoke `$aes-de-codex` with its bundled definitions. The economic profile shares the conventional protocol and retains its distinct reasoning/model allocation, replacing Astra with Sol and Sol with Terra. It does not guarantee a particular quota saving or model availability under a given subscription.

For Work, select Sol for the parent and run `python -B work_dispatch.py` from that directory. For the local CLI, use:

~~~powershell
python aes_de_codex.py --workspace <project-directory> --read-only "Review the current changes."
~~~

Keep profile installations and recovery runs separate; do not silently substitute models or reuse checkpoints across profiles. See [recovery](AES-DE-Codex/recovery/README.md) for the variant's synthetic test procedure. Live runtime/model availability and independent certification remain unverified.

## S-AES — S-Class AstroMyth Engineering Squad

[S-AES](S-AES/README.md) gives the Overseer full operational command of staffing, workflow, available specialist models and reasoning, tools, integration and remediation within the authorized mission and shared resource budget. It preserves independent findings and acceptance evidence. Its required Overseer target is `gpt-6.3-astra` with `persistent` reasoning; runtime availability and observed execution are recorded separately.

Invoke `$s-aes` or explicitly request S-AES. The [self-contained skill](S-AES/.agents/skills/s-aes/SKILL.md) includes the launch instructions and a Work dispatch-argument generator. S-AES uses **S-AES-PROTOCOL-1**, without a fixed seven-agent roster or universal two-cycle remediation limit. AES-Codex and AES-DE-Codex remain distinct conventional profiles. S-AES shares the materiality discipline while preserving its own adaptive protocol.

## Engineering protocol

New conventional engagements use **AES-PROTOCOL-3**. The existing Overseer adjudicates findings and performs final audit; it does not spawn a separate Auditor. A completed Red review with zero findings skips Remediator and Blue. An authorized FIX decision enters bounded repair followed by fresh independent Blue. Incomplete review or missing mandatory evidence cannot produce a pass.

The [protocol-3 operation and migration guide](docs/PROTOCOL-3.md) describes the decision branches, evidence requirements and the approved no-FIX policy for nonblocking findings. The Analyst function is mandatory; new conventional runs consolidate it into the existing read-only Overseer only when the documented eligibility checks all pass. Otherwise dispatch the separate Analyst. Existing bound runs retain their original routing. Existing AES-PROTOCOL-1/2 checkpoint records keep their original protocol, allocation, evidence and routing.

## Checkpoints and recovery

AES-Codex includes an opt-in [checkpoint and recovery extension](AES-Codex/recovery/README.md) with a transactional local journal, preserved stage evidence and model provenance, interrupted-writer reconciliation, bounded attempts, and read-only recovery status. The assignment generator binds the active profile; recovery must use the protocol and exact bundle recorded for an existing run. Live runtime verification, off-host persistence and distributed writer fencing require the explicit host integration described with the extension.

## Coordination adoption proposal

The opt-in [coordination observations](AES-Codex/coordination/README.md) companion records local event hints, preserves recovery decisions in read-only advisory views, and surfaces recurring tool failures for triage. Its [adoption design](AES-Codex/coordination/ADOPTION.md) maps the Performance Factory reference architecture onto AES and defines the remaining host, durability, evaluation and reviewed-repair work. It is an offline reference implementation: no webhook service, agent dispatch, live recovery activation or autonomous repair is included.

## Offline validation

With Python 3.11 or later, run `python -B scripts/check.py` from the repository root. It checks shared bundle consistency, role configuration syntax, protocol-3 routing, historical recovery behavior, coordination and S-AES dispatch. It makes no model calls and does not certify a live host.

The Offline checks workflow runs on pull requests, pushes to main and tags. A new revision of the same pull request cancels the previous check. For a branch without a pull request, run the command above locally or start Offline checks manually in Actions.

The pure policy lives in `core/policy.py`. After changing shared source, run `python -B scripts/sync_profile_code.py`; the check command detects drift in the generated portable bundles. Historical fixtures are excluded from generation.

## License

Copyright 2026 AstroMyth. Licensed under the [Apache License 2.0](LICENSE).

