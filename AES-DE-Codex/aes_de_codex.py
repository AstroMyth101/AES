"""Run AES-DE-Codex with its bundled agent definitions. Python 3.11 or later."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

ROLES = (
    "aes-overseer", "aes-analyst", "aes-implementer", "aes-red-reviewer",
    "aes-remediator", "aes-blue-reviewer", "aes-auditor",
)
BUNDLE = Path(__file__).resolve().parent
SKILLS = BUNDLE / ".agents" / "skills"


def launch_instructions():
    launcher = (SKILLS / "aes-de-codex" / "SKILL.md").read_text(encoding="utf-8")
    discipline = (SKILLS / "aes-engineering-discipline" / "SKILL.md").read_text(encoding="utf-8")
    references = [SKILLS / skill / "SKILL.md" for skill in ("epistemic-confidence", "agent-report-discipline")]
    for path in references:
        if not path.is_file():
            raise FileNotFoundError(f"Missing bundled AES skill: {path}")
    return "\n\n".join([launcher, discipline,
        "Supporting skills available on demand. Supply these absolute paths in task handoffs:",
        *(str(path) for path in references)])


def codex_command():
    if os.name != "nt":
        executable = shutil.which("codex")
        if executable:
            return [executable]
    else:
        binary = shutil.which("codex.exe")
        if binary:
            return [binary]
        # Use the npm launcher's JavaScript entry point directly. User prompts
        # never pass through cmd.exe, even if they contain shell metacharacters.
        shim = shutil.which("codex.cmd")
        node = shutil.which("node.exe")
        if shim and node:
            entry = Path(shim).parent / "node_modules/@openai/codex/bin/codex.js"
            if entry.is_file():
                return [node, str(entry)]
    raise ValueError("Install the Codex CLI or put its executable on PATH.")


def agent_options(directory):
    options = ["-c", "agents.enabled=true", "-c", "agents.max_depth=2"]
    for name in ROLES:
        path = directory / (name + ".toml")
        role = tomllib.loads(path.read_text(encoding="utf-8"))
        if role.get("name") != name or not role.get("description") or not role.get("developer_instructions"):
            raise ValueError(f"Incomplete or mismatched agent definition: {path.name}")
        # Absolute files bind this invocation to this release, independently of
        # the user's home and without installing roles into the target project.
        options.extend(["-c", f"agents.{name}.config_file={json.dumps(path.resolve().as_posix(), ensure_ascii=False)}"])
    return options


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", nargs="?", help="Owner's verbatim engineering request")
    parser.add_argument("--task-file", type=Path, help="Read the task from a UTF-8 file")
    parser.add_argument("--workspace", type=Path, default=Path.cwd(), help="Project Codex should work in")
    parser.add_argument("--read-only", action="store_true", help="Select Codex's read-only filesystem sandbox for the whole run")
    args = parser.parse_args()
    if not args.workspace.is_dir():
        parser.error("workspace must be an existing directory")
    if (args.task is None) == (args.task_file is None):
        parser.error("provide exactly one task or --task-file")
    try:
        base = codex_command()
        options = agent_options(BUNDLE / ".codex" / "agents")
        workspace = args.workspace.resolve()
        task = args.task if args.task is not None else args.task_file.read_text(encoding="utf-8-sig")
        if not task.strip():
            parser.error("task cannot be empty")
        invocation = base + options + ["exec", "-m", "gpt-6.2-sol", "--cd", str(workspace)]
        if args.read_only:
            invocation += ["--sandbox", "read-only"]
        header = launch_instructions() + "\n"

        if args.read_only:
            header += "This run is read-only. Inspect and report evidence. All roles must preserve state.\n"
        payload = (header + "\nOWNER REQUEST\n" + task).encode("utf-8")
        return subprocess.run(invocation + ["-"], cwd=workspace, input=payload).returncode
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"AES-DE-Codex: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
