"""Run only local synthetic tests and record their observed results."""
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import sqlite3
import sys
import time
import unittest


def main():
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(root / "tests"))
    evidence = root / "evidence"
    evidence.mkdir(exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    timer = time.perf_counter()
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    text = io.StringIO()
    result = unittest.TextTestRunner(stream=text, verbosity=2).run(suite)
    duration = time.perf_counter() - timer
    output = text.getvalue()
    (evidence / "protocol-2-test-results.txt").write_text(output, encoding="utf-8")
    hashes = {}
    for path in sorted(root.rglob("*.py")):
        hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    summary = {
        "evidence_kind": "observed local synthetic execution",
        "started_utc": started, "duration_seconds": duration,
        "python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
        "platform": platform.platform(), "command": "python3 -B run_checks.py",
        "tests_run": result.testsRun, "failures": len(result.failures),
        "errors": len(result.errors), "skipped": len(result.skipped),
        "successful": result.wasSuccessful(), "code_sha256": hashes,
        "paid_agent_runs": 0, "live_codex_runs": 0,
        "independent_AES_review": "Not Performed",
        "cloud_restore_test": "Not Performed",
        "test_log_sha256": hashlib.sha256(output.encode()).hexdigest()}
    (evidence / "protocol-2-test-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(output)
    print(json.dumps({k: v for k, v in summary.items() if k != "code_sha256"}, indent=2))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
