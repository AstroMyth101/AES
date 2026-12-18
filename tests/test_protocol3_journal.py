"""Synthetic end-to-end routing through the real journal; no model calls."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "AES-Codex/recovery"))
sys.path.insert(0, str(ROOT / "AES-Codex/recovery/tests"))
from aes_recovery import CURRENT_PROTOCOL, PROTOCOL, Journal, RecoveryError, canonical, digest
from support import Harness


class V3Harness(Harness):
    def __init__(self, **kwargs):
        super().__init__(protocol=CURRENT_PROTOCOL, **kwargs)

    def packet(self, envelope, *, review_status="COMPLETE", **kwargs):
        report, artifacts = super().packet(envelope, **kwargs)
        state = self.journal.read(self.run_id)
        stage = state["attempts"][envelope["attempt_id"]]["stage"]
        sha = digest(artifacts["primary_evidence"])
        if stage == "red" or stage.startswith("blue"):
            artifacts["review_summary"] = canonical({
                "status": review_status, "workspace_sha256": self.current()["workspace_sha256"],
                "evidence_refs": [sha]})
            artifacts["verification_ledger"] = canonical({"V-001": {
                "status": kwargs.get("verification", "Verified within scope"),
                "evidence": [sha], "basis": "Independent synthetic observation."}})
            key = "findings_ledger" if stage == "red" else "blue_review"
            record = json.loads(artifacts[key])
            findings = record if stage == "red" else record["new_findings"]
            for f in findings:
                f.update(confidence="High", evidence_state="Observed",
                         trigger="Supported synthetic input.", impact="Violates the fixture condition.",
                         evidence_refs=[sha])
            artifacts[key] = canonical(record)
        if stage.startswith("remediator"):
            matrix = json.loads(artifacts["resolution_matrix"])
            artifacts["resolution_matrix"] = canonical({key: matrix[key] for key in state["authorized_fix_ids"]})
        return report, artifacts

    def adjudicate(self, disposition="FIX", decisions=None):
        state = self.journal.read(self.run_id)
        if decisions is None:
            decisions = {key: {"disposition": disposition, "reason": "Scoped synthetic decision.",
                               "evidence_refs": f["evidence_refs"]}
                         for key, f in state["findings"].items() if state["closures"][key] != "CLOSED"}
        return self.journal.adjudicate(
            self.run_id, decisions=decisions, decision_ref="synthetic:overseer",
            current_context=self.current(), authority=self.authority, expected_revision=state["revision"])

    def finalize(self, verdict="PASS", **changes):
        state = self.journal.read(self.run_id)
        review = state["attempts"][state["sealed"][state["latest_review"]]]
        sha = review["artifacts"]["primary_evidence"]
        audit = {"verdict": verdict, "owner_release": "NOT GRANTED BY TECHNICAL AUDIT",
                 "verification": {"V-001": {"status": "Verified within scope", "evidence": [sha],
                                            "basis": "Examined independent synthetic evidence."}},
                 "finding_dispositions": state["decisions"], "scope": "Synthetic fixture",
                 "mutation_accounting": "Writer relinquished; state bound to revision.",
                 "residual_risk": "Synthetic test only.", "evidence_gaps": "Disclosed by review.",
                 "basis": "Primary artifacts and contract."}
        for group in ("required", "prohibited", "invariants"):
            audit[group] = {key: {"status": "SATISFIED", "evidence_sha256": sha} for key in self.contract[group]}
        audit.update(changes)
        return self.journal.finalize_audit(
            self.run_id, report=("FINAL VERDICT: " + verdict + "\n").encode(), audit_record=audit,
            current_context=self.current(), authority=self.authority, expected_revision=state["revision"])


class ProtocolThreeJournal(unittest.TestCase):
    def make(self, **kwargs):
        h = V3Harness(**kwargs)
        self.addCleanup(h.close)
        return h

    def red(self, h, **kwargs):
        h.to("red")
        h.complete(**kwargs)
        self.assertEqual(h.plan()["action"], "OVERSEER_ADJUDICATION")

    def test_clean_path_uses_three_specialists_and_existing_overseer_audit(self):
        h = self.make()
        self.red(h)
        with self.assertRaisesRegex(RecoveryError, "stage order"):
            h.prepare(stage="auditor")
        h.adjudicate()
        self.assertEqual(h.plan()["action"], "OVERSEER_AUDIT")
        self.assertEqual({s["stage"] for s in h.plan()["stage_skips"]}, {"remediator", "blue_initial"})
        before = h.journal.read(h.run_id)["budget"]["reserved"]
        h.finalize()
        after = h.journal.read(h.run_id)
        self.assertEqual(before, 3)
        self.assertEqual(after["budget"]["reserved"], before)
        self.assertEqual(after["technical_verdict"], "PASS")
        self.assertFalse(h.plan()["release_authorized"])

    def test_nonblocking_finding_does_not_automatically_start_remediation(self):
        h = self.make()
        self.red(h, findings=[{"severity": "Low", "blocking": False}])
        before = deepcopy(h.journal.read(h.run_id)["findings"])
        with self.assertRaisesRegex(RecoveryError, "stage order"):
            h.prepare(stage="remediator_1")
        h.adjudicate("DEFER")
        h.finalize("PASS WITH RESIDUAL RISK")
        self.assertEqual(h.journal.read(h.run_id)["findings"], before)
        self.assertEqual(h.plan()["remediation_cycles_started"], 0)

    def test_explicit_fix_requires_fresh_blue_then_overseer_closeout(self):
        h = self.make()
        self.red(h, findings=[{}])
        h.adjudicate()
        self.assertEqual(h.plan()["next_stage"], "remediator_1")
        h.complete()
        self.assertEqual(h.plan()["next_stage"], "blue_1")
        with self.assertRaisesRegex(RecoveryError, "not awaiting"):
            h.finalize()
        h.complete(closed=True)
        h.adjudicate()
        h.finalize()
        self.assertEqual(h.plan()["remediation_cycles_started"], 1)
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 5)

    def test_incomplete_empty_red_never_counts_as_clean_or_pass(self):
        for status in ("BLOCKED", "INCONCLUSIVE"):
            with self.subTest(status=status):
                h = self.make()
                self.red(h, review_status=status)
                route = h.adjudicate()
                self.assertEqual(route["action"], "INSUFFICIENT_EVIDENCE")
                self.assertEqual(h.plan()["stage_skips"], [])
                with self.assertRaisesRegex(RecoveryError, "completed independent review"):
                    h.finalize()
                h.finalize("INSUFFICIENT EVIDENCE")

    def test_missing_independent_verification_cannot_be_laundered_by_audit(self):
        h = self.make()
        self.red(h, verification="Blocked")
        h.adjudicate()
        with self.assertRaisesRegex(RecoveryError, "mandatory independent evidence"):
            h.finalize()
        h.finalize("INSUFFICIENT EVIDENCE")

    def test_revision_drift_invalidates_review_and_adjudication(self):
        h = self.make()
        self.red(h)
        (h.workspace / "fixture.txt").write_text("changed after review\n")
        with self.assertRaisesRegex(RecoveryError, "input drift"):
            h.adjudicate()
        self.assertEqual(h.plan()["action"], "BLOCKED_INPUT_DRIFT")

    def test_cycle_limit_records_honest_negative_result(self):
        h = self.make()
        h.contract["resource_budget"]["remediation_cycles"] = 0
        self.red(h, findings=[{}])
        self.assertEqual(h.adjudicate()["action"], "AUDIT")
        with self.assertRaises(RecoveryError):
            h.finalize()
        h.finalize("REMEDIATION REQUIRED")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 3)

    def test_repeated_repairs_stop_at_two_actual_cycles(self):
        h = self.make()
        self.red(h, findings=[{}])
        for cycle in (1, 2):
            h.adjudicate()
            h.complete()
            h.complete(closed=False)
            self.assertEqual(h.plan()["remediation_cycles_started"], cycle)
        route = h.adjudicate()
        self.assertEqual(route["action"], "AUDIT")
        h.finalize("REMEDIATION REQUIRED")

    def test_dismissal_preserves_original_finding_and_supporting_evidence(self):
        h = self.make()
        self.red(h, findings=[{}])
        finding = deepcopy(h.journal.read(h.run_id)["findings"])
        h.adjudicate("DISMISS")
        h.finalize()
        self.assertEqual(h.journal.read(h.run_id)["findings"], finding)
        self.assertTrue(h.journal.read(h.run_id)["decision_history"])

    def test_overseer_audit_requires_transferred_duties_and_matching_revision(self):
        h = self.make()
        self.red(h)
        h.adjudicate()
        with self.assertRaisesRegex(RecoveryError, "audit duty missing"):
            h.finalize(mutation_accounting="")
        with self.assertRaisesRegex(RecoveryError, "does not preserve"):
            h.finalize(finding_dispositions={"invented": {}})
        h.finalize()
        reopen = Journal(h.journal.path, clock=lambda: h.now[0])
        self.assertEqual(reopen.read(h.run_id), h.journal.read(h.run_id))

    def test_writer_revocation_records_failure_without_running_blue_unnecessarily(self):
        h = self.make()
        self.red(h, findings=[{}])
        h.adjudicate()
        h.authority["project_write"] = False
        state = h.journal.read(h.run_id)
        h.journal.skip_pending_remediation(h.run_id, current_context=h.current(), authority=h.authority,
                                          decision_ref="synthetic:revoked", expected_revision=state["revision"])
        self.assertEqual(h.plan()["next_stage"], "overseer_audit")
        h.finalize("REMEDIATION REQUIRED")

    def test_legacy_contract_rejects_new_coordinator_gate_names(self):
        h = Harness(protocol=PROTOCOL)
        self.addCleanup(h.close)
        h.contract["owner_gates"] = {"G-001": {"condition": "Must remain closed",
                                              "stages": ["overseer_audit"]}}
        envelope = h.prepare()
        h.capture(envelope)
        with self.assertRaisesRegex(RecoveryError, "invalid owner gate"):
            h.seal(envelope)

    def test_existing_overseer_closeout_does_not_require_new_agent_permission(self):
        h = self.make()
        self.red(h)
        h.adjudicate()
        h.authority["agent_runs"] = False
        self.assertEqual(h.plan()["action"], "OVERSEER_AUDIT")
        h.finalize()


if __name__ == "__main__":
    unittest.main()
