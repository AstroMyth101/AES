"""Run offline AES checks with the standard library; no agent or provider calls."""
import json
from pathlib import Path
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def main():
    for path in sorted(ROOT.glob("AES-*/.codex/agents/*.toml")):
        with path.open("rb") as stream:
            tomllib.load(stream)
    checks = [
        ("Shared bundle consistency", ROOT, ["scripts/sync_profile_code.py", "--check"]),
        ("Protocol 3 policy and journal", ROOT, ["-m", "unittest", "discover", "-s", "tests"]),
        ("Standard legacy recovery", ROOT / "AES-Codex/recovery",
         ["-m", "unittest", "discover", "-s", "tests"]),
        ("Economic legacy recovery", ROOT / "AES-DE-Codex/recovery",
         ["-m", "unittest", "discover", "-s", "tests"]),
        ("Coordination", ROOT / "AES-Codex/coordination",
         ["-m", "unittest", "discover", "-s", "tests"]),
        ("S-AES dispatch", ROOT / "S-AES",
         ["tests/test_prepare_dispatch.py", "--script", ".agents/skills/s-aes/scripts/prepare_dispatch.py"]),
    ]
    results = []
    for name, directory, arguments in checks:
        print(f"\n{name}", flush=True)
        result = subprocess.run([sys.executable, "-B", *arguments], cwd=directory)
        results.append({"check": name, "exit_code": result.returncode})
    print("\nOffline check results: " + json.dumps(results), flush=True)
    return 1 if any(row["exit_code"] for row in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
