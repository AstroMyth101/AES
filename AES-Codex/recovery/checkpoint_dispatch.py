"""Read/prepare AES assignments without launching a model or modifying a repo.

Protocol-specific dispatcher pins preserve historical input identity.
This companion adds no model calls or permission grants.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
import re
from pathlib import Path
import sqlite3
import sys

from aes_recovery import (Journal, RecoveryError, STAGES, LEGACY_PROTOCOL, PROTOCOL, CURRENT_PROTOCOL, SUPPORTED_PROTOCOLS,
                          canonical, digest, object_digest, require)

PINNED_COMMIT = "264d1d27883ba07682b99124181bcf2527e63a0b"
PINNED_DISPATCH_GIT_BLOB = "6d5614f52268bb4b5336afddb7af5c8ce127aed8"
PROTOCOL3_DISPATCH_GIT_BLOB = "5b22c69aba7347403e1fcd806608c292ae39e0ac"


def load_bundle(bundle):
    """Read and bind all role/doctrine inputs; fail if dispatcher implementation changed.

    Future AES revisions require a new reviewed compatibility pin. Importing the
    inspected module does not call main(), subprocesses, or an agent API.
    """
    import hashlib
    bundle = Path(bundle).resolve(strict=True)
    dispatcher = bundle / "work_dispatch.py"
    raw = dispatcher.read_bytes()
    git_blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    doctrine_path = bundle / ".agents/skills/aes-engineering-discipline/SKILL.md"
    doctrine = doctrine_path.read_text(encoding="utf-8")
    protocols = re.findall(r"(?m)^Protocol: `(AES-PROTOCOL-[0-9]+)`[ \t]*$", doctrine)
    require(len(protocols) == 1 and protocols[0] in SUPPORTED_PROTOCOLS,
            "unrecognized bundled protocol")
    pin = PROTOCOL3_DISPATCH_GIT_BLOB if protocols[0] == CURRENT_PROTOCOL else PINNED_DISPATCH_GIT_BLOB
    require(git_blob == pin, "dispatcher changed; re-inspect before adopting this adapter")
    paths = [dispatcher, bundle / "AGENTS.md"]
    paths += [bundle / ".codex" / "agents" / (name + ".toml")
              for name in list(dict.fromkeys(STAGES.values())) + ["aes-overseer"]
              if name != "aes-auditor" or protocols[0] != CURRENT_PROTOCOL]
    paths += [bundle / ".agents" / "skills" / name / "SKILL.md"
              for name in ("aes-codex", "aes-engineering-discipline",
                           "epistemic-confidence", "agent-report-discipline")]
    if protocols[0] == CURRENT_PROTOCOL:
        paths += [bundle / "recovery" / name for name in
                  ("aes_recovery.py", "protocol3_policy.py", "checkpoint_dispatch.py")]
    manifest = []
    for p in sorted(paths):
        require(p.is_file() and not p.is_symlink(), "missing or aliased bundle input")
        manifest.append({"path": p.relative_to(bundle).as_posix(), "sha256": digest(p.read_bytes())})
    spec = importlib.util.spec_from_file_location("aes_readonly_upstream_dispatch", dispatcher)
    require(spec is not None and spec.loader is not None, "unable to load pinned generator")
    module = importlib.util.module_from_spec(spec)
    # Avoid .pyc mutation by compiling the verified in-memory bytes.
    exec(compile(raw, str(dispatcher), "exec"), module.__dict__)
    roster = {name: module.role_assignment(name) for name in module.ROLES}
    doctrine = (bundle / ".agents/skills/aes-engineering-discipline/SKILL.md").read_text()
    protocols = re.findall(r"(?m)^Protocol: `(AES-PROTOCOL-[0-9]+)`[ \t]*$", doctrine)
    require(len(protocols) == 1 and protocols[0] in SUPPORTED_PROTOCOLS,
            "unrecognized bundled protocol")
    return {"roster": roster, "doctrine": doctrine, "sha256": object_digest(manifest),
            "manifest": manifest, "protocol": protocols[0],
            "source_commit": PINNED_COMMIT if protocols[0] == LEGACY_PROTOCOL else None}


def bound_roster(bundle_record):
    """Include mandatory doctrine for fresh roles, including shell-disabled roles."""
    import copy
    roster = copy.deepcopy(bundle_record["roster"])
    for args in roster.values():
        args["message"] += f"\n\n{bundle_record['protocol']} (manifest-bound source)\n" + bundle_record["doctrine"]
    return roster


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    preview = commands.add_parser("preview", help="read pinned role definitions; no state write")
    preview.add_argument("--bundle", type=Path, required=True)
    preview.add_argument("--role", choices=["aes-overseer", *dict.fromkeys(STAGES.values())],
                         default="aes-overseer")
    status = commands.add_parser("status", help="read-only recovery decision")
    status.add_argument("--store", type=Path, required=True)
    status.add_argument("--run", required=True)
    status.add_argument("--context", type=Path, required=True)
    status.add_argument("--authority", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "preview":
            record = load_bundle(args.bundle)
            result = {"bundle_sha256": record["sha256"],
                      "source_commit": record["source_commit"],
                      "protocol": record["protocol"],
                      "dispatch_permitted_by_this_prototype": False,
                      "spawn_args": record["roster"].get(args.role)}
            require(result["spawn_args"] is not None, "role is retired in this protocol")
        else:
            result = Journal(args.store).plan(
                args.run, current_context=json.loads(args.context.read_text()),
                authority=json.loads(args.authority.read_text()))
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (RecoveryError, OSError, ValueError, sqlite3.DatabaseError) as exc:
        print(f"AES recovery blocked: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
