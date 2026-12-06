"""Prepare AES role assignments for the native Work collaboration tool. No model call."""
import json
from pathlib import Path
import tomllib

BUNDLE = Path(__file__).resolve().parent
ROLES = ("aes-overseer", "aes-analyst", "aes-implementer", "aes-red-reviewer",
         "aes-remediator", "aes-blue-reviewer", "aes-auditor")


def role_assignment(name):
    source = BUNDLE / ".codex" / "agents" / f"{name}.toml"
    with source.open("rb") as stream:
        role = tomllib.load(stream)
    if role["name"] != name or not role["developer_instructions"].strip():
        raise ValueError(f"Invalid AES role specification in {source.name}")
    disabled = [key for key, value in role.get("features", {}).items() if value is False]
    instructions = role["developer_instructions"].strip()
    if disabled:
        instructions += ("\nWork role restrictions: abstain from these capabilities for the "
                         "whole assignment: " + ", ".join(disabled) + ". If a needed read "
                         "is unavailable, request the evidence from the coordinator.")
    return {
        "task_name": name.replace("-", "_"),
        "fork_turns": "none",
        "model": role["model"],
        "reasoning_effort": role["model_reasoning_effort"],
        "message": instructions,
    }


def main():
    assignments = {name: role_assignment(name) for name in ROLES}
    overseer = assignments.pop("aes-overseer")
    skill_root = BUNDLE / ".agents" / "skills"
    doctrine = (skill_root / "aes-engineering-discipline" / "SKILL.md").read_text(encoding="utf-8")
    references = [skill_root / name / "SKILL.md" for name in ("epistemic-confidence", "agent-report-discipline")]
    for path in references:
        if not path.is_file():
            raise FileNotFoundError(f"Missing bundled AES skill: {path}")
    overseer["message"] += (
        "\n\nThis is a Codex Work run. For each stage call collaboration.spawn_agent with the "
        "corresponding arguments from the following roster. Append the owner's verbatim "
        "request, contract and stage-specific handoff to that role's message. Preserve "
        "model, reasoning_effort and fresh context. Use the real child ID to wait for the "
        "report. Role restrictions in Work are instructions within the parent permission "
        "boundary. Report an unmet requirement if the engagement requires stronger isolation. "
        "Never substitute a different role, model, or permission after a tool rejection. "
        "For a stage with no shell access, pass primary evidence in the handoff. "
        "Forward the material portions of the doctrine each stage needs.\n\n"
        + doctrine + "\n\nBundled companion skill paths for handoffs:\n" + "\n".join(map(str, references))
        + "\n\nSpecialist roster\n" + json.dumps(assignments, ensure_ascii=False)
    )
    print(json.dumps(overseer, ensure_ascii=True))


if __name__ == "__main__":
    main()
