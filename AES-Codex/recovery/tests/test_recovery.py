"""Behavioral fault/contract tests. All agents and receipts are synthetic."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import unittest

from aes_recovery import Journal, RecoveryError, canonical, digest, object_digest, snapshot_directory
from checkpoint_dispatch import load_bundle
from support import Harness, FIXTURE, ORIGINAL_REQUEST, SUCCESS_NARRATIVE


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.addCleanup(self.h.close)

    def assertBlocked(self, fn, text=None):
        with self.assertRaises(RecoveryError) as caught:
            fn()
        if text:
            self.assertIn(text, str(caught.exception))

    def test_complete_pipeline_reopens_and_preserves_exact_audit_report(self):
        h = self.h
        stages = []
        while h.journal.read(h.run_id)["next_stage"]:
            stage = h.journal.read(h.run_id)["next_stage"]
            stages.append(stage)
            e = h.complete()
            h.journal = Journal(h.journal.path, clock=lambda: h.now[0])
            if stage == "auditor":
                a = h.journal.read(h.run_id)["attempts"][e["attempt_id"]]
                self.assertEqual(h.journal.evidence(a["report_ref"]),
                                 b"SYNTHETIC ROLE OUTPUT\nFINAL VERDICT: PASS\n")
        self.assertEqual(stages, ["analyst", "implementer", "red",
                                 "remediator_1", "blue_1", "auditor"])
        self.assertEqual(h.plan()["action"], "COMPLETE_EVIDENCE_CHAIN_UNRELEASED")
        self.assertFalse(h.plan()["release_authorized"])
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 6)

    def test_contract_missing_prevents_implementation(self):
        self.assertBlocked(lambda: self.h.prepare(stage="implementer"), "stage order")
        e = self.h.prepare()
        report, artifacts = self.h.packet(e)
        del artifacts["task_contract"]
        self.h.journal.capture(self.h.run_id, e["attempt_id"], e["fencing_token"],
                              receipt=self.h.receipt(e), report=report, artifacts=artifacts,
                              context_after=self.h.current(), authority=self.h.authority)
        self.assertBlocked(lambda: self.h.seal(e), "incomplete")
        self.assertEqual(self.h.plan()["action"], "VERIFY_CAPTURED_OUTPUT")

    def test_invalid_contract_stays_captured_and_does_not_open_writer(self):
        self.h.contract["required"] = {}
        e = self.h.prepare()
        self.h.capture(e)
        self.assertBlocked(lambda: self.h.seal(e), "missing required")
        self.assertBlocked(lambda: self.h.prepare(stage="implementer"))

    def test_duplicate_intent_is_idempotent_and_not_another_dispatch(self):
        h = self.h
        e = h.prepare(operation_id="same-operation")
        duplicate = h.prepare(stage="analyst", operation_id="same-operation")
        self.assertEqual(e["attempt_id"], duplicate["attempt_id"])
        self.assertTrue(duplicate["replay"])
        self.assertFalse(duplicate["dispatch_permitted_by_this_prototype"])
        self.assertEqual(h.journal.read(h.run_id)["budget"]["reserved"], 1)
        self.assertBlocked(lambda: h.prepare(stage="red", operation_id="same-operation"),
                           "different request")

    def test_intent_without_ack_never_retries_blindly(self):
        h = self.h
        h.prepare()
        h.now[0] += 10 ** 6
        self.assertEqual(h.plan()["action"], "RECONCILE_UNKNOWN_LAUNCH")
        self.assertBlocked(lambda: h.prepare(), "owns")

    def test_running_child_is_queried_by_actual_id(self):
        h = self.h
        e = h.prepare()
        receipt = h.receipt(e, status="running")
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], receipt, h.authority)
        revision = h.journal.read(h.run_id)["revision"]
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], receipt, h.authority)
        self.assertEqual(h.journal.read(h.run_id)["revision"], revision)
        self.assertEqual(h.plan()["action"], "QUERY_EXISTING_CHILD")
        self.assertEqual(h.plan()["agent_id"], receipt["agent_id"])

    def test_received_output_is_verified_without_relaunch(self):
        h = self.h
        e = h.prepare()
        h.capture(e)
        h.journal = Journal(h.journal.path, clock=lambda: h.now[0])
        self.assertEqual(h.plan()["action"], "VERIFY_CAPTURED_OUTPUT")
        h.seal(e)
        self.assertEqual(h.plan()["next_stage"], "implementer")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 1)

    def test_duplicate_completion_same_bytes_is_idempotent_conflict_is_rejected(self):
        h = self.h
        e = h.prepare()
        report, artifacts = h.capture(e)
        before = h.journal.read(h.run_id)["revision"]
        h.journal.capture(h.run_id, e["attempt_id"], e["fencing_token"],
                          receipt=h.receipt(e), report=report, artifacts=artifacts,
                          context_after=h.current(), authority=h.authority)
        self.assertEqual(h.journal.read(h.run_id)["revision"], before)
        self.assertBlocked(lambda: h.journal.capture(
            h.run_id, e["attempt_id"], e["fencing_token"], receipt=h.receipt(e),
            report=report + b"changed", artifacts=artifacts,
            context_after=h.current(), authority=h.authority), "conflicting")
        self.assertEqual(h.journal.read(h.run_id)["revision"], before)

    def test_wrong_request_or_child_receipt_cannot_complete(self):
        h = self.h
        e = h.prepare()
        running = h.receipt(e, status="running")
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], running, h.authority)
        report, artifacts = h.packet(e)
        for field, value in (("request_id", "another-request"), ("agent_id", "another-child")):
            with self.subTest(field=field):
                receipt = h.receipt(e)
                receipt[field] = value
                self.assertBlocked(lambda: h.journal.capture(
                    h.run_id, e["attempt_id"], e["fencing_token"],
                    receipt=receipt, report=report, artifacts=artifacts,
                    context_after=h.current(), authority=h.authority))

    def test_late_callbacks_and_seal_are_idempotent_without_fresh_verification(self):
        h = self.h
        e = h.prepare()
        running = h.receipt(e, status="running")
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], running, h.authority)
        report, artifacts = h.capture(e)
        context_after = h.current()
        h.seal(e)
        revision = h.journal.read(h.run_id)["revision"]
        result = h.journal.capture(
            h.run_id, e["attempt_id"], e["fencing_token"], receipt=h.receipt(e),
            report=report, artifacts=artifacts, context_after=context_after, authority=h.authority)
        self.assertTrue(result["already_sealed"])
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], running, h.authority)
        repeated = h.journal.seal(h.run_id, e["attempt_id"], e["fencing_token"],
                                  current_context=h.current(), authority=h.authority)
        self.assertFalse(repeated["fresh_context_verified"])
        self.assertEqual(h.journal.read(h.run_id)["revision"], revision)
        self.assertBlocked(lambda: h.journal.capture(
            h.run_id, e["attempt_id"], e["fencing_token"], receipt=h.receipt(e),
            report=report + b"changed", artifacts=artifacts,
            context_after=context_after, authority=h.authority), "conflicting callback")

    def test_configuration_and_self_report_do_not_establish_actual_model(self):
        h = self.h
        e = h.prepare()
        receipt = h.receipt(e, status="running", evidence_kind="self_report")
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], receipt, h.authority)
        a = h.journal.read(h.run_id)["attempts"][e["attempt_id"]]
        self.assertEqual(a["requested"]["model"], "gpt-6.2-astra")
        self.assertIsNone(a["observations"][0]["observed_model"])
        self.assertIsNone(a["observations"][0]["observed_reasoning_effort"])
        self.assertEqual(h.journal.evidence(a["receipts"][0]), canonical(receipt))

    def test_unexpected_actual_model_is_preserved_and_blocks_automation(self):
        h = self.h
        e = h.prepare()
        receipt = h.receipt(e, status="running", model="synthetic-unexpected-model")
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], receipt, h.authority)
        self.assertEqual(h.plan()["action"], "BLOCKED_PROVENANCE_MISMATCH")
        a = h.journal.read(h.run_id)["attempts"][e["attempt_id"]]
        self.assertEqual(a["observations"][0]["observed_model"], "synthetic-unexpected-model")
        self.assertEqual(a["requested"]["model"], "gpt-6.2-astra")

    def test_unknown_allocation_is_blocked_only_when_contract_policy_requires_it(self):
        h = Harness(require_allocation=True)
        self.addCleanup(h.close)
        e = h.prepare()
        report, artifacts = h.packet(e)
        h.journal.capture(h.run_id, e["attempt_id"], e["fencing_token"],
                          receipt=h.receipt(e, evidence_kind="configuration"),
                          report=report, artifacts=artifacts,
                          context_after=h.current(), authority=h.authority)
        self.assertBlocked(lambda: h.seal(e), "allocation is unknown")
        h2 = self.h
        e2 = h2.prepare()
        report, artifacts = h2.packet(e2)
        h2.journal.capture(h2.run_id, e2["attempt_id"], e2["fencing_token"],
                           receipt=h2.receipt(e2, evidence_kind="unavailable"),
                           report=report, artifacts=artifacts,
                           context_after=h2.current(), authority=h2.authority)
        h2.seal(e2)
        self.assertEqual(h2.plan()["next_stage"], "implementer")
        a = h2.journal.read(h2.run_id)["attempts"][e2["attempt_id"]]
        self.assertIsNone(a["observations"][0]["observed_model"])

    def test_coordinator_provenance_is_separate_and_can_block_on_substitution(self):
        h = self.h
        receipt = {"source": "synthetic_host", "request_id": "synthetic-coordinator-1",
                   "agent_id": "synthetic-overseer-child", "status": "running",
                   "allocation": {"evidence_kind": "synthetic_runtime",
                                  "model": "synthetic-other-model", "reasoning_effort": "high"}}
        h.journal.record_coordinator(h.run_id, receipt=receipt, authority=h.authority)
        state = h.journal.read(h.run_id)
        self.assertEqual(state["budget"]["reserved"], 0)
        self.assertEqual(len(state["coordinator_observations"]), 1)
        self.assertEqual(h.plan()["action"], "BLOCKED_PROVENANCE_MISMATCH")

    def test_writer_intent_never_expires_and_blocks_other_runs(self):
        h = self.h
        h.to("implementer")
        h.prepare()
        h.now[0] += 10 ** 8
        self.assertEqual(h.plan()["action"], "RECONCILE_WRITER")
        other = h.new_run()
        self.assertBlocked(lambda: h.journal.prepare(
            other, stage="analyst", operation_id="other-op", context=h.current(),
            authority=h.authority), "owned by another run")

    def test_writer_release_requires_terminal_host_and_raw_release_statement(self):
        h = self.h
        h.to("implementer")
        e = h.prepare()
        report, artifacts = h.packet(e)
        self.assertBlocked(lambda: h.journal.capture(
            h.run_id, e["attempt_id"], e["fencing_token"],
            receipt=h.receipt(e, status="running"), report=report, artifacts=artifacts,
            context_after=h.current(), authority=h.authority), "host state")
        h.journal.capture(h.run_id, e["attempt_id"], e["fencing_token"],
                          receipt=h.receipt(e), report=b"SYNTHETIC: ownership unknown",
                          artifacts=artifacts, context_after=h.current(), authority=h.authority)
        self.assertBlocked(lambda: h.seal(e), "relinquish")
        self.assertIsNotNone(h.journal.read(h.run_id)["active"])

    def test_interrupted_writer_partial_diff_is_preserved_in_same_stage_retry(self):
        h = self.h
        h.to("implementer")
        e = h.prepare()
        (h.workspace / "fixture.txt").write_text("partial authorized synthetic change\n")
        h.reconcile(e, changes=["fixture.txt"])
        self.assertEqual(h.plan()["action"], "WAIT_BACKOFF")
        h.now[0] += 60
        retry = h.prepare()
        self.assertNotEqual(retry["attempt_id"], e["attempt_id"])
        self.assertIn("INTERRUPTION INSPECTION", retry["spawn_args"]["message"])
        self.assertIn("fixture.txt", retry["spawn_args"]["message"])
        self.assertEqual((h.workspace / "fixture.txt").read_text(),
                         "partial authorized synthetic change\n")
        self.assertEqual(retry["spawn_args"]["model"], e["spawn_args"]["model"])
        self.assertEqual(retry["spawn_args"]["reasoning_effort"], e["spawn_args"]["reasoning_effort"])
        self.assertBlocked(lambda: h.journal.acknowledge(
            h.run_id, e["attempt_id"], e["fencing_token"],
            h.receipt(e, status="running"), h.authority), "stale")

    def test_running_is_not_terminal_and_not_started_cannot_rewrite_an_ack(self):
        h = self.h
        e = h.prepare()
        receipt = h.receipt(e, status="running")
        h.journal.acknowledge(h.run_id, e["attempt_id"], e["fencing_token"], receipt, h.authority)
        self.assertBlocked(lambda: h.reconcile(e, status="running"), "host state")
        self.assertBlocked(lambda: h.reconcile(e, status="not_started"), "acknowledged child")

    def test_material_context_drift_blocks_reuse(self):
        h = self.h
        h.complete()
        for key in ("bundle_sha256", "environment_sha256", "source_identity"):
            with self.subTest(key=key):
                context = h.current()
                context[key] = "changed" if key == "source_identity" else "f" * 64
                p = h.journal.plan(h.run_id, current_context=context, authority=h.authority)
                self.assertEqual(p["action"], "BLOCKED_INPUT_DRIFT")
        (h.workspace / "untracked.txt").write_text("new material input")
        self.assertEqual(h.plan()["action"], "BLOCKED_INPUT_DRIFT")
        self.assertBlocked(lambda: h.prepare(), "drift")
        self.assertIn("analyst", h.journal.read(h.run_id)["sealed"])

    def test_workspace_change_after_output_cannot_be_sealed(self):
        h = self.h
        e = h.prepare()
        h.capture(e)
        (h.workspace / "fixture.txt").write_text("unexpected concurrent change")
        self.assertBlocked(lambda: h.seal(e), "post-output")

    def test_read_only_authority_does_not_prevent_authorized_checkpoint_storage(self):
        h = self.h
        h.authority["project_write"] = False
        h.complete()
        self.assertBlocked(lambda: h.prepare(write_intent=True), "mutation not authorized")
        e = h.prepare(write_intent=False)
        h.capture(e)
        h.seal(e)
        self.assertEqual(h.plan()["next_stage"], "red")

    def test_current_revocation_and_scope_change_block_new_dispatch(self):
        h = self.h
        h.authority["agent_runs"] = False
        self.assertEqual(h.plan()["action"], "BLOCKED_PERMISSION")
        self.assertBlocked(lambda: h.prepare(), "not authorized")
        h.authority["agent_runs"] = True
        h.authority["scope_ref"] = "unrelated-owner-decision"
        self.assertBlocked(lambda: h.prepare(), "scope changed")

    def test_checkpoint_permission_cannot_be_inferred_from_project_access(self):
        h = self.h
        h.authority["checkpoint_write"] = False
        self.assertBlocked(lambda: h.prepare(), "checkpoint")
        self.assertBlocked(lambda: Journal.create(
            h.root / "unauthorized.sqlite", storage_authorized=False), "not authorized")
        self.assertFalse((h.root / "unauthorized.sqlite").exists())

    def test_recorded_permission_does_not_open_current_owner_gate(self):
        h = self.h
        h.contract["owner_gates"] = {
            "G-001": {"stages": ["implementer"], "condition": "Synthetic owner gate"}}
        h.complete()
        self.assertEqual(h.plan()["action"], "BLOCKED_PERMISSION")
        self.assertBlocked(lambda: h.prepare(), "owner gate")
        h.authority["gates"]["G-001"] = True
        e = h.prepare()
        self.assertFalse(e["dispatch_permitted_by_this_prototype"])

    def test_red_handoff_omits_success_narrative_but_preserves_contract_and_evidence(self):
        h = self.h
        h.to("red")
        e = h.prepare()
        message = e["spawn_args"]["message"]
        self.assertNotIn(SUCCESS_NARRATIVE, message)
        self.assertIn(ORIGINAL_REQUEST, message)
        self.assertIn(canonical(h.contract).decode(), message)
        self.assertIn("ATTRIBUTED EVIDENCE implementer/primary_evidence", message)
        self.assertIn("MODEL PROVENANCE", message)
        self.assertEqual(e["spawn_args"]["fork_turns"], "none")

    def test_two_remediation_cycles_then_audit_even_when_blockers_remain(self):
        h = self.h
        h.to("red")
        h.complete(findings=[{}])
        h.complete()
        h.complete(closed=False)
        self.assertEqual(h.plan()["next_stage"], "remediator_2")
        h.complete()
        h.complete(closed=False)
        self.assertEqual(h.plan()["next_stage"], "auditor")
        self.assertBlocked(lambda: h.prepare(stage="remediator_3"), "stage order")
        h.complete(verdict="REMEDIATION REQUIRED")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 8)

    def test_scope_bar_skips_second_repair_but_not_auditor(self):
        h = self.h
        h.to("red")
        h.complete(findings=[{}])
        h.complete()
        h.complete(closed=False, further_repair=False)
        self.assertEqual(h.plan()["next_stage"], "auditor")

    def test_new_blue_finding_has_new_immutable_id(self):
        h = self.h
        h.to("blue_1")
        h.complete(new_findings=[{}], closed=False)
        state = h.journal.read(h.run_id)
        self.assertIn("EA-F001", state["findings"])
        self.assertEqual(state["closures"]["EA-F001"], "STILL OPEN")
        self.assertEqual(state["next_stage"], "remediator_2")

    def test_missing_finding_closure_is_not_silently_dropped(self):
        h = self.h
        h.to("red")
        h.complete(findings=[{}])
        h.complete()
        e = h.prepare()
        report, artifacts = h.packet(e)
        blue = json.loads(artifacts["blue_review"])
        blue["closures"] = {}
        artifacts["blue_review"] = canonical(blue)
        h.journal.capture(h.run_id, e["attempt_id"], e["fencing_token"],
                          receipt=h.receipt(e), report=report, artifacts=artifacts,
                          context_after=h.current(), authority=h.authority)
        self.assertBlocked(lambda: h.seal(e), "every existing finding")

    def test_accepted_risk_needs_a_matching_current_owner_receipt(self):
        h = self.h
        h.to("red")
        h.complete(findings=[{}])
        e = h.prepare()
        report, artifacts = h.packet(e)
        matrix = json.loads(artifacts["resolution_matrix"])
        matrix["EA-F001"].update(disposition="ACCEPTED RISK",
                                 owner_authorization_ref="imagined-approval")
        artifacts["resolution_matrix"] = canonical(matrix)
        h.journal.capture(h.run_id, e["attempt_id"], e["fencing_token"],
                          receipt=h.receipt(e), report=report, artifacts=artifacts,
                          context_after=h.current(), authority=h.authority)
        self.assertBlocked(lambda: h.seal(e), "actual owner decision")

    def test_pass_requires_mandatory_evidence_and_cannot_launder_partial(self):
        h = self.h
        h.to("auditor")
        e = h.prepare()
        h.capture(e, verification="Partial", verdict="PASS WITH RESIDUAL RISK")
        self.assertBlocked(lambda: h.seal(e), "mandatory evidence")
        self.assertEqual(h.plan()["action"], "VERIFY_CAPTURED_OUTPUT")

    def test_unresolved_critical_finding_requires_halt(self):
        h = self.h
        h.to("red")
        h.complete(findings=[{"severity": "Critical"}])
        h.complete()
        h.complete(closed=False, further_repair=False)
        e = h.prepare()
        h.capture(e, verdict="INSUFFICIENT EVIDENCE")
        self.assertBlocked(lambda: h.seal(e), "requires HALT")

    def test_structured_verdict_cannot_replace_or_hide_raw_verdict(self):
        h = self.h
        h.to("auditor")
        e = h.prepare()
        report, artifacts = h.packet(e)
        report = report.replace(b"FINAL VERDICT: PASS", b"FINAL VERDICT: INSUFFICIENT EVIDENCE")
        h.journal.capture(h.run_id, e["attempt_id"], e["fencing_token"],
                          receipt=h.receipt(e), report=report, artifacts=artifacts,
                          context_after=h.current(), authority=h.authority)
        self.assertBlocked(lambda: h.seal(e), "verdicts")

    def test_quota_reservations_and_backoff_survive_reopen_without_refund(self):
        h = Harness(max_attempts=2, max_stage_attempts=2, retry_delay=60)
        self.addCleanup(h.close)
        first = h.prepare()
        h.reconcile(first, status="not_started")
        h.journal = Journal(h.journal.path, clock=lambda: h.now[0])
        self.assertEqual(h.plan()["action"], "WAIT_BACKOFF")
        self.assertBlocked(lambda: h.prepare(), "backoff")
        h.now[0] += 60
        second = h.prepare()
        self.assertEqual(second["spawn_args"], first["spawn_args"] |
                         {"message": second["spawn_args"]["message"]})
        h.reconcile(second, status="not_started")
        self.assertEqual(h.plan()["action"], "BLOCKED_BUDGET")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 2)
        self.assertBlocked(lambda: h.prepare(), "backoff")
        h.now[0] += 120
        self.assertBlocked(lambda: h.prepare(), "budget")

    def test_concurrent_reservations_only_one_wins(self):
        h = self.h
        revision = h.journal.read(h.run_id)["revision"]
        def contender(number):
            try:
                return h.journal.prepare(
                    h.run_id, stage="analyst", operation_id=f"contender-{number}",
                    context=h.current(), authority=h.authority, expected_revision=revision)
            except RecoveryError as exc:
                return str(exc)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(contender, [1, 2]))
        self.assertEqual(sum(isinstance(r, dict) for r in results), 1)
        self.assertEqual(h.journal.read(h.run_id)["budget"]["reserved"], 1)

    def test_corrupt_artifact_blocks_recovery_and_api_artifacts_are_immutable(self):
        h = self.h
        e = h.complete()
        state = h.journal.read(h.run_id)
        sha = state["attempts"][e["attempt_id"]]["report_ref"]
        with sqlite3.connect(h.journal.path) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE blobs SET data=? WHERE sha=?", (b"tampered", sha))
            db.execute("DROP TRIGGER blobs_no_update")
            db.execute("UPDATE blobs SET data=? WHERE sha=?", (b"tampered", sha))
        self.assertBlocked(lambda: h.plan(), "corrupt")

    def test_materialized_state_tampering_and_unknown_schema_fail_closed(self):
        h = self.h
        with sqlite3.connect(h.journal.path) as db:
            state = json.loads(db.execute("SELECT body FROM runs").fetchone()[0])
            state["next_stage"] = "auditor"
            db.execute("UPDATE runs SET body=?", (canonical(state).decode(),))
        self.assertBlocked(lambda: h.plan(), "committed history")
        with sqlite3.connect(h.journal.path) as db:
            db.execute("PRAGMA user_version=999")
        self.assertBlocked(lambda: h.plan(), "unsupported")

    def test_artifact_traversal_and_synthetic_receipt_on_host_run_are_rejected(self):
        h = self.h
        e = h.prepare()
        report, artifacts = h.packet(e)
        artifacts["../escape"] = b"invalid path"
        self.assertBlocked(lambda: h.journal.capture(
            h.run_id, e["attempt_id"], e["fencing_token"], receipt=h.receipt(e),
            report=report, artifacts=artifacts, context_after=h.current(),
            authority=h.authority), "artifact name")
        host_run = h.journal.new_run(
            request=ORIGINAL_REQUEST, context=h.context, authority=h.authority,
            roster=h.bundle["roster"], mode="host", protocol=h.protocol)
        h.reconcile(e, status="not_started")
        host_e = h.journal.prepare(host_run, stage="analyst", operation_id="host-op",
                                   context=h.current(), authority=h.authority)
        self.assertBlocked(lambda: h.journal.acknowledge(
            host_run, host_e["attempt_id"], host_e["fencing_token"],
            h.receipt(host_e, status="running"), h.authority), "trust domain")

    def test_runtime_label_without_a_real_host_verifier_is_not_authoritative(self):
        h = self.h
        host_run = h.journal.new_run(
            request=ORIGINAL_REQUEST, context=h.context, authority=h.authority,
            roster=h.bundle["roster"], mode="host", protocol=h.protocol)
        e = h.journal.prepare(host_run, stage="analyst", operation_id="host-label",
                              context=h.current(), authority=h.authority)
        receipt = h.receipt(e, status="running")
        receipt["source"] = "runtime_host"
        receipt["allocation"]["evidence_kind"] = "runtime_metadata"
        self.assertBlocked(lambda: h.journal.acknowledge(
            host_run, e["attempt_id"], e["fencing_token"], receipt, h.authority),
                           "verifier is not installed")
        denying_adapter = Journal(h.journal.path, receipt_verifier=lambda raw, request_id: False)
        self.assertBlocked(lambda: denying_adapter.acknowledge(
            host_run, e["attempt_id"], e["fencing_token"], receipt, h.authority), "not verified")

    def test_export_rechecks_storage_authority_and_protected_project_boundary(self):
        h = self.h
        self.assertBlocked(lambda: h.journal.export_snapshot(
            h.root / "no-authority.sqlite", storage_authorized=False), "not authorized")
        self.assertBlocked(lambda: h.journal.export_snapshot(
            h.workspace / "forbidden.sqlite", storage_authorized=True), "outside")
        self.assertFalse((h.workspace / "forbidden.sqlite").exists())

    def test_per_stage_attempt_cap_is_separate_from_total_budget(self):
        h = Harness(max_attempts=10, max_stage_attempts=1, retry_delay=0)
        self.addCleanup(h.close)
        e = h.prepare()
        h.reconcile(e, status="not_started")
        self.assertEqual(h.plan()["action"], "BLOCKED_BUDGET")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 1)
        self.assertBlocked(lambda: h.prepare(), "stage attempt budget")

    def test_zero_finding_remediation_cannot_mutate_or_be_skipped(self):
        h = self.h
        h.to("remediator_1")
        self.assertBlocked(lambda: h.prepare(stage="blue_1"), "stage order")
        e = h.prepare()
        (h.workspace / "fixture.txt").write_text("unsolicited synthetic change")
        h.capture(e, changes=["fixture.txt"])
        self.assertBlocked(lambda: h.seal(e), "zero findings")

    def test_claim_tampering_blocks_active_writer_recovery(self):
        h = self.h
        h.to("implementer")
        h.prepare()
        with sqlite3.connect(h.journal.path) as db:
            db.execute("DELETE FROM claims")
        self.assertBlocked(lambda: h.plan(), "ownership claim")

    def test_snapshot_export_is_consistent_quarantined_and_preserves_all_evidence(self):
        h = self.h
        h.to("implementer")
        e = h.prepare()
        snapshot = h.root / "snapshot.sqlite"
        receipt = h.journal.export_snapshot(snapshot, storage_authorized=True)
        self.assertEqual(receipt["sha256"], digest(snapshot.read_bytes()))
        copy = Journal(snapshot, clock=lambda: h.now[0])
        self.assertEqual(copy.read(h.run_id), h.journal.read(h.run_id))
        self.assertEqual(copy.plan(h.run_id, current_context=h.current(),
                                   authority=h.authority)["action"], "QUARANTINED_SNAPSHOT")
        self.assertBlocked(lambda: copy.prepare(
            h.run_id, stage="implementer", operation_id="copy-op",
            context=h.current(), authority=h.authority), "quarantined")
        self.assertEqual(copy.read(h.run_id)["active"], e["attempt_id"])
        self.assertBlocked(lambda: h.journal.export_snapshot(snapshot, storage_authorized=True),
                           "already exists")

    def test_status_is_read_only_and_does_not_touch_checkpoint_bytes(self):
        h = self.h
        h.complete()
        before = digest(h.journal.path.read_bytes())
        files = sorted(x.name for x in h.journal.path.parent.iterdir())
        h.plan()
        h.journal.read(h.run_id)
        self.assertEqual(digest(h.journal.path.read_bytes()), before)
        self.assertEqual(sorted(x.name for x in h.journal.path.parent.iterdir()), files)

    def test_store_inside_project_and_aliased_snapshot_are_rejected(self):
        h = self.h
        self.assertBlocked(lambda: Journal.create(
            h.workspace / "journal.sqlite", storage_authorized=True,
            protected_roots=[h.workspace]), "outside")
        (h.workspace / "alias.txt").symlink_to(h.workspace / "fixture.txt")
        self.assertBlocked(lambda: snapshot_directory(h.workspace), "symlinks")

    def test_process_exit_before_commit_rolls_back_entire_intent(self):
        h = self.h
        code = """
import json, os, sys
from aes_recovery import Journal
j=Journal(sys.argv[1])
original=j._save
def interrupted(db,state,kind):
    original(db,state,kind)
    os._exit(71)
j._save=interrupted
j.prepare(sys.argv[2],stage='analyst',operation_id='crash-before-commit',
          context=json.loads(sys.argv[3]),authority=json.loads(sys.argv[4]))
"""
        result = subprocess.run([sys.executable, "-B", "-c", code, str(h.journal.path),
                                 h.run_id, canonical(h.current()).decode(),
                                 canonical(h.authority).decode()],
                                cwd=Path(__file__).resolve().parent.parent,
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 71, result.stderr.decode())
        state = h.journal.read(h.run_id)
        self.assertEqual(state["budget"]["reserved"], 0)
        self.assertIsNone(state["active"])
        self.assertEqual(h.plan()["action"], "PREPARE_NEXT_STAGE")

    def test_process_exit_after_commit_preserves_unknown_launch_without_replay(self):
        h = self.h
        code = """
import json, os, sys
from aes_recovery import Journal
j=Journal(sys.argv[1])
j.prepare(sys.argv[2],stage='analyst',operation_id='crash-after-commit',
          context=json.loads(sys.argv[3]),authority=json.loads(sys.argv[4]))
os._exit(72)
"""
        result = subprocess.run([sys.executable, "-B", "-c", code, str(h.journal.path),
                                 h.run_id, canonical(h.current()).decode(),
                                 canonical(h.authority).decode()],
                                cwd=Path(__file__).resolve().parent.parent,
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 72, result.stderr.decode())
        self.assertEqual(h.plan()["action"], "RECONCILE_UNKNOWN_LAUNCH")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 1)

    def test_original_generator_and_every_role_assignment_remain_compatible(self):
        before = {str(p): digest(p.read_bytes()) for p in FIXTURE.rglob("*") if p.is_file()}
        result = subprocess.run([sys.executable, "-B", str(FIXTURE / "work_dispatch.py")],
                                capture_output=True, check=True, timeout=15)
        original = json.loads(result.stdout)
        bundle = load_bundle(FIXTURE)
        overseer = bundle["roster"]["aes-overseer"]
        for key in ("task_name", "fork_turns", "model", "reasoning_effort"):
            self.assertEqual(original[key], overseer[key])
        self.assertTrue(original["message"].startswith(overseer["message"]))
        specialists = json.loads(original["message"].split("\n\nSpecialist roster\n", 1)[1])
        self.assertEqual(specialists, {k: v for k, v in bundle["roster"].items()
                                      if k != "aes-overseer"})
        self.assertIn("shell_tool", overseer["message"])
        self.assertEqual(bundle["roster"]["aes-blue-reviewer"]["model"], "gpt-6.2-astra")
        after = {str(p): digest(p.read_bytes()) for p in FIXTURE.rglob("*") if p.is_file()}
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main(verbosity=2)
