"""Synthetic checks of the new observation adapter; no agents or network."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / "coordination.py"
sys.path.insert(0, str(MODULE.parent))
from coordination import CoordinationError, Inbox, advise, read_json


def event(number=1, **changes):
    return {"schema": 1, "source": "synthetic:fixture", "delivery_id": f"delivery-{number}",
            "run_id": "run-a", "kind": "ci_completed", "source_identity": "commit-a",
            "occurred_at": "2026-12-08T12:00:00Z", "resource_ref": "synthetic:check-a"} | changes


def status(action="PREPARE_NEXT_STAGE", **changes):
    return {"run_id": "run-a", "revision": 2, "mode": "synthetic", "action": action,
            "release_authorized": False, "dispatch_permitted_by_this_prototype": False} | changes


class CoordinationChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="aes-coordination-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.store = Inbox.create(self.root / "events.sqlite", project_root=self.project,
                                  clock=lambda: 1807272000)

    def plan(self, current=None):
        return advise(self.store, run_id="run-a", recovery_status=current or status(),
                      source_identity="commit-a")

    def test_replayed_delivery_is_one_observation_even_after_handling(self):
        first = self.store.ingest(event())
        self.assertTrue(first["inserted"])
        self.assertFalse(self.store.ingest(dict(reversed(list(event().items()))))["inserted"])
        self.store.mark_handled(first["event_id"], "synthetic:status-2")
        self.assertFalse(self.store.ingest(event())["inserted"])
        self.assertEqual(self.store.pending("run-a")["events"], [])
        self.assertEqual(self.store.summary()["unique_event_counts"], {"ci_completed": 1})

    def test_same_delivery_cannot_be_retargeted_or_changed(self):
        self.store.ingest(event())
        for change in ({"run_id": "run-b"}, {"source_identity": "commit-b"},
                       {"kind": "owner_decision"}):
            with self.assertRaisesRegex(CoordinationError, "collision"):
                self.store.ingest(event(**change))
        self.assertEqual(len(self.store.pending("run-a")["events"]), 1)

    def test_concurrent_duplicate_delivery_has_one_winner(self):
        def insert(_):
            return Inbox(self.store.path).ingest(event())["inserted"]
        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(insert, range(8)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(len(self.store.pending("run-a")["events"]), 1)

    def test_events_cannot_release_an_uncertain_writer_or_unknown_launch(self):
        self.store.ingest(event(kind="agent_terminal", child_id="child-a", attempt_id="attempt-a"))
        self.store.ingest(event(2, kind="owner_decision"))
        for action in ("RECONCILE_WRITER", "RECONCILE_UNKNOWN_LAUNCH", "QUERY_EXISTING_CHILD"):
            result = self.plan(status(action, agent_id="child-a", attempt_id="attempt-a"))
            self.assertEqual(result["advisory_action"], action)
            self.assertEqual(result["matching_hint_ids"], [1, 2])
            self.assertFalse(result["dispatch_authorized"])
            self.assertFalse(result["project_write_authorized"])
            self.assertFalse(result["release_authorized"])

    def test_scope_and_child_mismatch_are_kept_out_of_matching_hints(self):
        self.store.ingest(event(source_identity="commit-old"))
        self.store.ingest(event(2, kind="agent_terminal", child_id="child-other", attempt_id="attempt-a"))
        self.store.ingest(event(3, kind="agent_terminal", child_id="child-a", attempt_id="attempt-old"))
        self.store.ingest(event(4, run_id="other-run"))
        result = self.plan(status("QUERY_EXISTING_CHILD", agent_id="child-a", attempt_id="attempt-a"))
        self.assertEqual(result["stale_source_hint_ids"], [1])
        self.assertEqual(result["mismatched_child_hint_ids"], [2, 3])
        self.assertEqual(result["matching_hint_ids"], [])

    def test_blocked_quarantined_and_backoff_statuses_stay_blocked(self):
        self.store.ingest(event(kind="owner_decision"))
        for action in ("BLOCKED_PERMISSION", "BLOCKED_BUDGET", "BLOCKED_INPUT_DRIFT",
                       "BLOCKED_PROVENANCE_MISMATCH", "QUARANTINED_SNAPSHOT",
                       "BLOCKED_ANALYSIS_ESCALATION"):
            self.assertEqual(self.plan(status(action))["advisory_action"], "KEEP_BLOCKED")
        result = self.plan(status("WAIT_BACKOFF", not_before=1807272060))
        self.assertEqual(result["advisory_action"], "WAIT_FOR_RECOVERY_BACKOFF")
        self.assertEqual(result["not_before"], 1807272060)

    def test_positive_status_does_not_supply_dispatch_or_release(self):
        for action in ("PREPARE_NEXT_STAGE", "VERIFY_CAPTURED_OUTPUT",
                       "COMPLETE_EVIDENCE_CHAIN_UNRELEASED", "OVERSEER_ANALYSIS",
                       "OVERSEER_ADJUDICATION", "OVERSEER_AUDIT"):
            result = self.plan(status(action))
            self.assertFalse(result["dispatch_authorized"])
            self.assertFalse(result["release_authorized"])
            self.assertFalse(result["status_origin_and_freshness_verified"])
            self.assertTrue(result["must_refresh_current_host_status"])

    def test_advice_preserves_supplied_evidence_mode_without_authenticating_it(self):
        for mode in ("synthetic", "host"):
            result = self.plan(status(mode=mode))
            self.assertEqual(result["recovery_evidence_mode"], mode)
            self.assertFalse(result["status_origin_and_freshness_verified"])
            self.assertFalse(result["dispatch_authorized"])

    def test_unknown_mismatched_or_authorizing_status_is_rejected(self):
        for change in ({"run_id": "wrong"}, {"revision": True}, {"revision": -1},
                       {"action": "NEW_ACTION"}, {"mode": "trusted-because-i-said-so"},
                       {"release_authorized": True}, {"dispatch_permitted_by_this_prototype": True}):
            with self.assertRaises(CoordinationError):
                self.plan(status(**change))

    def test_no_source_authentication_or_usage_is_invented(self):
        observed = self.store.ingest(event())
        self.assertFalse(observed["source_verified"])
        summary = self.store.summary()
        self.assertIsNone(summary["observed_tokens"])
        self.assertIsNone(summary["observed_cost"])
        self.assertIsNone(summary["observed_stage_duration_seconds"])
        self.assertFalse(summary["event_source_verified"])

    def test_repair_candidates_need_distinct_deliveries_and_multiple_runs(self):
        failure = {"kind": "permission_denied", "tool": "synthetic_profiler", "error_code": "DENIED"}
        self.store.ingest(event(**failure))
        self.store.ingest(event(**failure))
        self.store.ingest(event(2, **failure))
        self.assertEqual(self.store.summary()["repair_candidates"], [])
        self.store.ingest(event(3, run_id="run-b", **failure))
        candidate = self.store.summary()["repair_candidates"][0]
        self.assertEqual((candidate["events"], candidate["runs"]), (3, 2))
        self.assertEqual(candidate["status"], "NEEDS_TRIAGE")
        self.assertFalse(candidate["repair_authorized"])
        self.assertEqual(self.store.summary(run_id="run-a")["repair_candidates"], [])

    def test_read_only_queries_preserve_database_bytes_and_directory(self):
        self.store.ingest(event())
        before = hashlib.sha256(self.store.path.read_bytes()).hexdigest()
        files = sorted(p.name for p in self.root.iterdir())
        self.plan()
        self.store.pending("run-a")
        self.store.summary()
        self.assertEqual(hashlib.sha256(self.store.path.read_bytes()).hexdigest(), before)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), files)

    def test_handling_is_idempotent_but_cannot_be_rewritten(self):
        event_id = self.store.ingest(event())["event_id"]
        self.assertTrue(self.store.mark_handled(event_id, "synthetic:status-2")["recorded"])
        self.assertFalse(self.store.mark_handled(event_id, "synthetic:status-2")["recorded"])
        with self.assertRaisesRegex(CoordinationError, "conflicting"):
            self.store.mark_handled(event_id, "synthetic:status-3")
        with self.assertRaisesRegex(CoordinationError, "unknown"):
            self.store.mark_handled(999, "synthetic:missing")

    def test_unexpected_fields_and_invalid_terminal_or_time_inputs_rejected(self):
        cases = [{"api_key": "synthetic-secret"}, {"source_verified": True},
                 {"schema": True}, {"kind": "execute_command"},
                 {"occurred_at": "2026-12-08T12:00:00"},
                 {"occurred_at": "2026-19-08T12:00:00Z"},
                 {"kind": "agent_terminal"}, {"kind": "tool_failed"}]
        for change in cases:
            with self.assertRaises(CoordinationError):
                self.store.ingest(event(**change))

    def test_duplicate_json_keys_and_oversized_inputs_rejected(self):
        source = self.root / "input.json"
        source.write_text('{"run_id":"a","run_id":"b"}')
        with self.assertRaisesRegex(CoordinationError, "duplicate"):
            read_json(source)
        source.write_text('{"value":NaN}')
        with self.assertRaisesRegex(CoordinationError, "non-finite"):
            read_json(source)
        source.write_bytes(b" " * 65537)
        with self.assertRaisesRegex(CoordinationError, "64 KiB"):
            read_json(source)

    def test_existing_project_local_and_wrong_databases_are_not_overwritten(self):
        before = self.store.path.read_bytes()
        with self.assertRaises(FileExistsError):
            Inbox.create(self.store.path, project_root=self.project)
        self.assertEqual(self.store.path.read_bytes(), before)
        with self.assertRaisesRegex(CoordinationError, "outside"):
            Inbox.create(self.project / "bad.sqlite", project_root=self.project)
        wrong = self.root / "other.sqlite"
        with sqlite3.connect(wrong) as db:
            db.execute("CREATE TABLE unrelated(value)")
        with self.assertRaisesRegex(CoordinationError, "not an AES"):
            Inbox(wrong).pending("run-a")

    def test_corruption_and_unknown_schema_fail_closed(self):
        self.store.ingest(event())
        with sqlite3.connect(self.store.path) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE observations SET body='{}'")
            db.execute("DROP TRIGGER observations_no_update")
            db.execute("UPDATE observations SET body='{}'")
        with self.assertRaisesRegex(CoordinationError, "checksum"):
            self.plan()
        with self.assertRaisesRegex(CoordinationError, "checksum"):
            self.store.summary()
        with sqlite3.connect(self.store.path) as db:
            db.execute("PRAGMA user_version=999")
        with self.assertRaisesRegex(CoordinationError, "unsupported"):
            self.store.summary()

    def test_summaries_reject_tampered_failure_indexes(self):
        for column in ("tool", "error_code"):
            store = Inbox.create(self.root / f"{column}.sqlite", project_root=self.project)
            store.ingest(event(kind="tool_failed", tool="fixture_tool", error_code="TIMEOUT"))
            with sqlite3.connect(store.path) as db:
                db.execute("DROP TRIGGER observations_no_update")
                db.execute(f"UPDATE observations SET {column}='different'")
            with self.assertRaisesRegex(CoordinationError, "index mismatch"):
                store.summary()
            with self.assertRaisesRegex(CoordinationError, "index mismatch"):
                store.pending("run-a")

    def test_nonfinite_clocks_fail_and_backward_clock_excludes_future_receipts(self):
        event_id = self.store.ingest(event())["event_id"]
        bad = Inbox(self.store.path, clock=lambda: float("nan"))
        for operation in (lambda: bad.ingest(event(2)), lambda: bad.summary(),
                          lambda: bad.mark_handled(event_id, "synthetic:status")):
            with self.assertRaisesRegex(CoordinationError, "clock"):
                operation()
        earlier = Inbox(self.store.path, clock=lambda: 1807271999)
        self.assertEqual(earlier.summary()["unique_event_counts"], {})
        self.assertEqual(len(earlier.pending("run-a")["events"]), 1)

    def test_provider_fanout_uses_distinct_stable_envelope_ids(self):
        first = event(provider_delivery_id="provider-1", delivery_id="provider-1:run-a")
        second = event(provider_delivery_id="provider-1", delivery_id="provider-1:run-b", run_id="run-b")
        self.assertTrue(self.store.ingest(first)["inserted"])
        self.assertTrue(self.store.ingest(second)["inserted"])
        self.assertFalse(self.store.ingest(first)["inserted"])
        self.assertEqual(len(self.store.pending("run-a")["events"]), 1)
        self.assertEqual(len(self.store.pending("run-b")["events"]), 1)

    def test_actual_recovery_planner_unknown_launch_remains_unresolved(self):
        path = MODULE.parent.parent / "recovery" / "aes_recovery.py"
        spec = importlib.util.spec_from_file_location("recovery_integration", path)
        recovery = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(recovery)
        context = {"workspace_id": "fixture", "source_identity": "commit-a",
                   "workspace_sha256": "1" * 64, "bundle_sha256": "2" * 64,
                   "environment_sha256": "3" * 64}
        authority = {"checkpoint_write": True, "agent_runs": True,
                     "project_write": False, "scope_ref": "synthetic:scope", "gates": {}}
        roster = {role: {"task_name": role.replace("-", "_"), "fork_turns": "none",
                         "model": "synthetic-model", "reasoning_effort": "synthetic-effort",
                         "message": "Synthetic fixture. No agent is launched."}
                  for role in set(recovery.STAGES.values()) | {"aes-overseer"}}
        journal = recovery.Journal.create(self.root / "recovery.sqlite", storage_authorized=True,
                                          protected_roots=[self.project])
        run_id = journal.new_run(request="Synthetic coordination integration check", context=context,
                                 authority=authority, roster=roster, mode="synthetic",
                                 protocol=recovery.PROTOCOL)
        journal.prepare(run_id, stage="analyst", operation_id="synthetic-intent",
                        context=context, authority=authority)
        self.store.ingest(event(run_id=run_id, kind="owner_decision"))
        current = journal.plan(run_id, current_context=context, authority=authority)
        before = journal.path.read_bytes()
        result = advise(self.store, run_id=run_id, recovery_status=current, source_identity="commit-a")
        self.assertEqual(result["advisory_action"], "RECONCILE_UNKNOWN_LAUNCH")
        self.assertFalse(result["dispatch_authorized"])
        self.assertEqual(journal.path.read_bytes(), before)
        self.assertEqual(journal.read(run_id)["budget"]["reserved"], 1)

    def test_cli_invalid_event_fails_without_new_observation(self):
        source = self.root / "bad-event.json"
        source.write_text(json.dumps(event(kind="run-shell-command")))
        result = subprocess.run([sys.executable, "-B", str(MODULE), "ingest", "--store",
                                 str(self.store.path), "--event", str(source)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 1)
        self.assertIn("unsupported event kind", result.stderr)
        self.assertEqual(self.store.summary()["unique_event_counts"], {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
