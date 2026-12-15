"""CLI integration tests for the portable S-AES dispatch generator."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SOURCE_SCRIPT = None
REFERENCE_NAMES = ("overseer.md", "runtime.md", "records.md")
PRIVATE_VALUE = "sensitive-example-value-do-not-echo"
TASK_MARKER = "## Task input (JSON)\n\n"


class DispatchTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(
            prefix="dispatch-fixture-", dir=Path(__file__).resolve().parent,
        )
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.script = self.make_package(self.root / "relocated-package")
        self.workspace = self.root / "project"
        self.workspace.mkdir()
        (self.workspace / "existing.txt").write_text("Keep this content.\n", encoding="utf-8")
        self.cwd = self.root / "unrelated-directory"
        self.cwd.mkdir()
        self.request = self.root / "request.txt"
        self.request_text = 'Review "controller.cpp".\r\nمراجعة فقط.\r\n'
        self.request.write_bytes(self.request_text.encode("utf-8"))
        self.context = self.root / "context.txt"
        self.context_text = "Budget: 12 tool calls.\nEvidence: supplied trace.\n"
        self.context.write_text(self.context_text, encoding="utf-8")

    def make_package(self, package):
        (package / "scripts").mkdir(parents=True)
        (package / "references").mkdir()
        script = package / "scripts" / "prepare_dispatch.py"
        shutil.copyfile(SOURCE_SCRIPT, script)
        for name in REFERENCE_NAMES:
            (package / "references" / name).write_text(
                f"Fixture guidance from {name}.\n", encoding="utf-8",
            )
        return script

    def base_args(self):
        return ["--request-file", str(self.request), "--workspace", str(self.workspace)]

    def run_cli(self, arguments=None, script=None):
        return subprocess.run(
            [sys.executable, "-B", str(script or self.script),
             *(self.base_args() if arguments is None else arguments)],
            cwd=self.cwd, capture_output=True, text=True, encoding="utf-8", timeout=5,
        )

    def success(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        payload = json.loads(result.stdout)
        self.assertEqual(set(payload), {
            "task_name", "fork_turns", "model", "reasoning_effort", "message",
        })
        self.assertEqual(payload["task_name"], "s_aes_overseer")
        self.assertEqual(payload["fork_turns"], "none")
        self.assertEqual(payload["model"], "gpt-6.3-astra")
        self.assertEqual(payload["reasoning_effort"], "persistent")
        task_input = json.loads(payload["message"].rsplit(TASK_MARKER, 1)[1])
        return payload, task_input

    def error(self, result, label=None):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("error:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn(PRIVATE_VALUE, result.stderr)
        self.assertNotIn(str(self.root), result.stderr)
        self.assertNotIn(self.request_text, result.stderr)
        if label:
            self.assertIn(label, result.stderr)

    def snapshot(self):
        return {
            str(path.relative_to(self.root)): path.read_bytes() if path.is_file() else None
            for path in self.root.rglob("*")
        }

    def test_complete_payload_preserves_inputs_and_files(self):
        before = self.snapshot()
        result = self.run_cli(self.base_args() + ["--context-file", str(self.context)])
        payload, task_input = self.success(result)
        self.assertEqual(task_input, {
            "workspace": str(self.workspace.resolve()),
            "request": self.request_text,
            "context": self.context_text,
            "read_only": False,
        })
        for name in REFERENCE_NAMES:
            self.assertIn(f"Fixture guidance from {name}.\n", payload["message"])
        self.assertIn("already assigned S-AES Overseer", payload["message"])
        self.assertIn("Do not recursively spawn another Overseer", payload["message"])
        self.assertEqual(self.snapshot(), before)

    def test_runtime_limitations_are_explicit(self):
        payload, _ = self.success(self.run_cli())
        prose = " ".join(payload["message"].split())
        for limitation in (
            "DOES NOT launch agents", "select or verify the actual runtime",
            "establish capabilities or provenance", "grant permission", "sandbox roles",
            "schedule background work", "supply checkpoint durability",
            "runtime preflight through actual host tools before dispatch",
        ):
            with self.subTest(limitation=limitation):
                self.assertIn(limitation, prose)

    def test_read_only_and_context_are_propagated(self):
        payload, task_input = self.success(self.run_cli(
            self.base_args() + ["--context-file", str(self.context), "--read-only"],
        ))
        self.assertTrue(task_input["read_only"])
        self.assertEqual(task_input["context"], self.context_text)
        self.assertIn("Do not mutate project files or project state", payload["message"])
        self.assertIn("every delegated role", payload["message"])

    def test_context_is_optional(self):
        payload, task_input = self.success(self.run_cli())
        self.assertIsNone(task_input["context"])
        self.assertFalse(task_input["read_only"])
        self.assertNotIn("Read-only task:", payload["message"])

    def test_package_layout_and_current_directory_are_independent(self):
        repository_script = self.make_package(self.root / "repo" / ".agents" / "skills" / "s-aes")
        for script in (self.script, repository_script):
            with self.subTest(layout=str(script.relative_to(self.root))):
                _, task_input = self.success(self.run_cli(
                    ["--request-file", "../request.txt", "--workspace", "../project"],
                    script=script,
                ))
                self.assertEqual(task_input["request"], self.request_text)
                self.assertEqual(task_input["workspace"], str(self.workspace.resolve()))

    def test_required_and_malformed_arguments_are_redacted(self):
        variants = (
            [], ["--workspace", str(self.workspace)],
            ["--request-file", str(self.request)], ["--workspace"],
            self.base_args() + ["--unknown", PRIVATE_VALUE],
            self.base_args() + ["--read-only=" + PRIVATE_VALUE],
            ["--req", PRIVATE_VALUE, "--workspace", str(self.workspace)],
        )
        for arguments in variants:
            with self.subTest(arguments=arguments):
                result = self.run_cli(arguments)
                self.error(result)
                self.assertIn("--help", result.stderr)

    def test_request_file_must_exist_and_be_regular(self):
        for path in (self.root / PRIVATE_VALUE, self.workspace):
            with self.subTest(kind="missing" if not path.exists() else "directory"):
                result = self.run_cli(self.base_args() + ["--request-file", str(path)])
                self.error(result, "--request-file")
                self.assertIn("existing regular file", result.stderr)

    def test_request_file_must_contain_utf8_text(self):
        for index, content in enumerate((b"", b" \t\r\n", b"\xef\xbb\xbf", b"\xff")):
            with self.subTest(content=repr(content)):
                path = self.root / f"invalid-request-{index}.txt"
                path.write_bytes(content)
                result = self.run_cli(self.base_args() + ["--request-file", str(path)])
                self.error(result, "--request-file")
                self.assertIn("UTF-8", result.stderr)

    def test_context_file_is_validated_when_supplied(self):
        missing = self.root / PRIVATE_VALUE
        empty = self.root / "empty-context.txt"
        empty.write_text(" \n\t", encoding="utf-8")
        invalid = self.root / "invalid-context.txt"
        invalid.write_bytes(b"\xff")
        for path in (missing, empty, invalid, self.workspace):
            with self.subTest(path=path.name):
                result = self.run_cli(self.base_args() + ["--context-file", str(path)])
                self.error(result, "--context-file")

    def test_workspace_must_exist_and_be_a_directory(self):
        for value in (str(self.root / PRIVATE_VALUE), str(self.request), "", "   "):
            with self.subTest(value=value):
                result = self.run_cli(self.base_args() + ["--workspace", value])
                self.error(result, "--workspace")

    def test_empty_input_paths_are_actionable(self):
        for option in ("--request-file", "--context-file"):
            with self.subTest(option=option):
                result = self.run_cli(self.base_args() + [option, ""])
                self.error(result, option)
                self.assertIn("non-empty path", result.stderr)

    def test_missing_and_invalid_bundle_references_fail(self):
        for index, name in enumerate(REFERENCE_NAMES):
            for kind in ("missing", "empty", "invalid-utf8"):
                with self.subTest(reference=name, kind=kind):
                    script = self.make_package(self.root / f"bundle-{index}-{kind}")
                    reference = script.parent.parent / "references" / name
                    if kind == "missing":
                        reference.unlink()
                    else:
                        reference.write_bytes(b"" if kind == "empty" else b"\xff")
                    result = self.run_cli(script=script)
                    self.error(result, f"references/{name}")
                    if kind == "missing":
                        self.assertIn("restore the complete S-AES skill bundle", result.stderr)

    def test_help_is_available_without_reading_inputs(self):
        result = self.run_cli(["--help"])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        for option in ("--request-file", "--workspace", "--context-file", "--read-only"):
            self.assertIn(option, result.stdout)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", required=True, type=Path)
    arguments = parser.parse_args()
    SOURCE_SCRIPT = arguments.script.resolve(strict=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DispatchTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
