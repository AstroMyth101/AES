"""Generate shared code into portable profile bundles, or verify it with --check.

This is a build-time copy, never a runtime dependency on a sibling profile.
Historical fixtures and stored evidence are deliberately excluded.
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [
    ("core/policy.py", "AES-Codex/recovery/protocol3_policy.py"),
    ("core/policy.py", "AES-DE-Codex/recovery/protocol3_policy.py"),
    ("AES-Codex/recovery/aes_recovery.py", "AES-DE-Codex/recovery/aes_recovery.py"),
    ("AES-Codex/work_dispatch.py", "AES-DE-Codex/work_dispatch.py"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    changed = []
    for source, target in PAIRS:
        expected = (ROOT / source).read_bytes()
        destination = ROOT / target
        if not destination.is_file() or destination.read_bytes() != expected:
            changed.append(target)
            if not args.check:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(expected)
    if args.check and changed:
        print("Generated code drift: " + ", ".join(changed))
        return 1
    print("Shared code verified" if args.check else f"Generated {len(changed)} shared files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
