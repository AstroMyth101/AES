# A.E.S. Gemini 4 Runtime & Model Allocation Reference

**New-run protocol:** `AES-PROTOCOL-3`

The allocation below updates AES-4 execution tiers to target Gemini 4 Helium (replacing the retired execution model). Platform mechanics (manifest precedence, caching, and tool normalization) were originally verified on Antigravity `2.36.0`; live `.system_generated/logs/transcript.jsonl` probes have not yet been executed to verify exact Gemini 4 Helium tier-alias resolution on the current host. The legacy Auditor row is retained as historical allocation evidence; protocol-3 new runs use the existing Overseer for final audit and do not dispatch that role. Recheck host support before execution.
**Target Update Date:** 2026-12-22  
**Baseline Mechanics Runtime:** `2.36.0` (`LS_VERSION=hub-2.36.0`, `Antigravity.exe` `2.36.0.0`); **Helium Live Telemetry:** Unverified (run Section 4 probes before certifying)

---

## 1. Target Antigravity Subagent Model Resolution

Target tier-alias mapping for AES-4 (verify actual `"model"` strings from live `.system_generated/logs/transcript.jsonl` records per Section 4 before certification):

| Tier Alias (`agent.md` / `invoke_subagent`) | Target Runtime `"model"` (Parent = `gemini-4-neon-high`) | Model Family & Reasoning | Notes |
|---|---|---|---|
| `inherit` | `gemini-4-neon-high` | Inherits parent model & reasoning level | Scales automatically with host UI (`Neon High` default; `Carbon Medium/High` on escalation). |
| `pro` | Gemini 4 Helium (`xhigh`; runtime `"model"` ID unverified) | Gemini 4 Helium (`xhigh`) | Does **not** resolve to Gemini 4 Neon or Carbon; verify exact runtime `"model"` string via `transcript.jsonl`. |
| `flash` | Gemini 4 Helium (`high`; runtime `"model"` ID unverified) | Gemini 4 Helium (`high`) | Fast, quota-efficient Gemini 4 execution tier; verify exact runtime `"model"` string via `transcript.jsonl`. |
| `flash_lite` | `gemini-3.5-flash-lite` | Legacy Gemini 3.5 Flash-Lite | Not Gemini 4; excluded from A.E.S. |

### Key Platform Behaviors & Limitations
1. **No independent `thinking_level` / `reasoning_effort` frontmatter key:** Antigravity `2.36.0` custom agent manifests (`agent.md`) expose only abstract tier routing (`inherit`, `flash_lite`, `flash`, `pro`), not per-agent explicit model IDs or separate reasoning-effort fields.
2. **Manifest precedence:** A custom agent manifest with a pinned tier (`flash`, `pro`) takes precedence over caller `invoke_subagent` `Model` overrides (`inherit` and `flash_lite` were both ignored when invoking a `pro`-pinned custom agent).
3. **Manifest caching / hot-reload lifecycle:** Edited custom agent manifests under `~/.gemini/config/agents/*/agent.md` do **not** apply instantaneously on the immediate next turn (a probe ~53 seconds after final edits still saw cached manifests), but **do hot-reload asynchronously** inside a running Antigravity 2.36.0 session once the background watcher/refresh settles (~1–2 minutes, directly observed across all 7 A.E.S. roles). After modifying manifests, wait for reload or restart Antigravity and verify via primary `transcript.jsonl` `"model"` records before certifying.
4. **Native tool normalization (`2.36.0`):** Antigravity `2.36.0` uses `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task`, `invoke_subagent`, `manage_subagents`, and `send_message`. Standalone legacy tools `list_dir`, `find_by_name`, and `grep_search` no longer exist in `2.36.0`; `view_file`, `write_to_file`, `replace_file_content`, and `multi_replace_file_content` were legacy aliases.
5. **Gemini 4 Argon deprecation:** While `gemini-4-argon` remains active on the Gemini Developer API (no API shutdown date announced as of Nov 29, 2026), it is being rotated out of the Antigravity app model selector (~Nov 30, 2026). A.E.S. has zero dependency on Argon.

---

## 2. Target A.E.S. Gemini 4 Model Allocation Matrix

| Agent | Role | Previous `model:` | New `model:` | Target Runtime Model (Host = Neon High) | Reasoning Level | Rationale |
|---|---|---|---|---|---|---|
| `aes-overseer` | Commander & Orchestrator | `pro` | `inherit` | `gemini-4-neon-high` (or Carbon) | Parent (`high`) | Prevents silent downgrade to Helium XHigh; passes Neon/Carbon down inheritance chain to review/audit roles. |
| `aes-analyst` | Read-Only Contract Specialist | `flash` | `flash` | Gemini 4 Helium (`high`, unverified runtime ID) | `high` | Uses the flash tier to extract the task requirements and constraints. |
| `aes-implementer` | Writer A (Implementation) | `flash` | `flash` | Gemini 4 Helium (`high`, unverified runtime ID) | `high` | High tool-call volume; fast Gemini 4 Helium execution; creates genuine model diversity vs Neon Red Reviewer. |
| `aes-red-reviewer` | Read-Only Adversarial Review | `pro` | `inherit` | `gemini-4-neon-high` (or Carbon) | Parent (`high`) | Writer A uses Helium. The reviewer inherits the host model, so the two use different model families when the host is Neon or Carbon. |
| `aes-remediator` | Writer B (Remediation) | `flash` | `pro` | Gemini 4 Helium (`xhigh`, unverified runtime ID) | `xhigh` | Steps up reasoning depth (`xhigh`) over Writer A (`high`) to close Red findings while staying on Helium and preserving model diversity vs Neon Blue/Auditor. |
| `aes-blue-reviewer` | Read-Only Closure & Regression | `pro` | `inherit` | `gemini-4-neon-high` (or Carbon) | Parent (`high`) | Independent frontier closure/regression verification against Helium XHigh Writer B. |
| `aes-auditor` | Read-Only Final Certifier | `pro` | `inherit` | `gemini-4-neon-high` (or Carbon) | Parent (`high`) | Highest-consequence governance boundary; full frontier judgment on Neon High (or Carbon on escalation). |

---

## 3. Rollback Procedure

Restore the prior tagged or recorded revision of the AES agent manifests and skills from your own backup. Reload the host and verify the effective role configuration.

## 4. Future Model Migration Playbook

When a new Gemini generation or Antigravity runtime releases:
1. Run 4 minimal 1-line `research` subagent probes (`inherit`, `flash_lite`, `flash`, `pro`) and inspect `.system_generated/logs/transcript.jsonl` `"model"` fields (never rely on self-reported identities or outdated docs).
2. Check whether `agent.md` has added explicit model-ID or thinking-level fields.
3. Verify native tool-name compatibility and UTF-8 without BOM encoding on all manifests.
4. Update only the tier/model mapping and reference matrix without implicitly changing the bound run protocol, single-writer invariants, or audit verdict semantics.
5. Restart Antigravity and run the synthetic A.E.S. validation task with an intentional defect before recertifying.
