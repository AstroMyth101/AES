"""Contract and scheduling tests against real journal code, synthetic host only."""
from pathlib import Path
import subprocess
import sys
import unittest

from aes_recovery import Journal, PROTOCOL, RecoveryError
from support import Harness


class ProtocolTwo(unittest.TestCase):
    def make(self, **kw):
        h = Harness(protocol=PROTOCOL, **kw)
        self.addCleanup(h.close)
        return h

    def test_clean_runs_blue_and_audit_without_no_op_writer(self):
        h = self.make()
        h.to("red")
        h.complete()
        self.assertEqual(h.plan()["remediation_cycles_started"], 0)
        self.assertEqual(h.plan()["next_stage"], "blue_initial")
        self.assertEqual(h.plan()["remediation_skips"][0]["reason"], "NO ACTIONABLE FINDINGS")
        with self.assertRaisesRegex(RecoveryError, "stage order"):
            h.prepare(stage="auditor")
        h.complete()
        h.complete()
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 5)
        self.assertEqual(h.plan()["action"], "COMPLETE_EVIDENCE_CHAIN_UNRELEASED")
        self.assertFalse(h.plan()["release_authorized"])

    def test_blue_discovery_retains_both_real_cycles_and_no_third(self):
        h = self.make()
        h.to("blue_initial")
        h.complete(new_findings=[{}])
        stages = []
        for _ in range(4):
            stages.append(h.plan()["next_stage"])
            h.complete(closed=False)
            h.journal = Journal(h.journal.path, clock=lambda: h.now[0])
        self.assertEqual(stages, ["remediator_1", "blue_1", "remediator_2", "blue_2"])
        self.assertEqual(h.plan()["next_stage"], "auditor")
        self.assertEqual(h.plan()["remediation_cycles_started"], 2)
        h.complete(verdict="REMEDIATION REQUIRED")

    def test_authority_and_non_actionable_blockers_never_dispatch_writer(self):
        for reason in ("readonly", "finding-scope", "owner-gate", "zero-cycle-budget"):
            with self.subTest(reason=reason):
                h = self.make()
                if reason == "owner-gate":
                    h.contract["owner_gates"] = {"G-001":{"condition":"Owner approval required",
                                                        "stages":["remediator_1"]}}
                if reason == "zero-cycle-budget":
                    h.contract["resource_budget"]["remediation_cycles"] = 0
                if reason == "readonly":
                    h.authority["project_write"] = False
                h.to("red")
                h.complete(findings=[{"repair_in_scope": reason != "finding-scope"}])
                self.assertEqual(h.plan()["next_stage"], "blue_initial")
                h.complete(closed=False)
                self.assertEqual(h.plan()["next_stage"], "auditor")
                h.complete(verdict="REMEDIATION REQUIRED")
                self.assertEqual(h.plan()["remediation_cycles_started"], 0)

    def test_interrupted_same_cycle_not_a_second_cycle(self):
        h = self.make(retry_delay=0)
        h.to("red")
        h.complete(findings=[{}])
        e = h.prepare()
        self.assertEqual(h.plan()["remediation_cycles_started"], 0)
        h.reconcile(e, status="failed")
        self.assertEqual(h.plan()["remediation_cycles_started"], 1)
        self.assertEqual(h.plan()["next_stage"], "remediator_1")
        r = h.complete()
        self.assertNotEqual(e["attempt_id"], r["attempt_id"])
        self.assertEqual(h.plan()["remediation_cycles_started"], 1)
        h.complete(closed=True)
        h.complete()

    def test_contract_rejects_missing_fields_and_high_risk_lightweight(self):
        for k in ("completion_criteria","resource_budget","risk_rationale","escalation_conditions","assurance_pathway"):
            with self.subTest(field=k):
                h = self.make()
                h.contract.pop(k)
                e = h.prepare()
                h.capture(e)
                with self.assertRaises(RecoveryError):
                    h.seal(e)
        h = self.make()
        h.contract["risk_class"] = "HIGH"
        e = h.prepare()
        h.capture(e)
        with self.assertRaisesRegex(RecoveryError, "pathway"):
            h.seal(e)

    def test_contract_budget_never_reduces_mandatory_assurance(self):
        h = self.make()
        h.contract["resource_budget"]["max_attempts"] = 4
        h.to("blue_initial")
        h.complete()
        self.assertEqual(h.plan()["next_stage"], "auditor")
        self.assertEqual(h.plan()["action"], "BLOCKED_BUDGET")
        self.assertFalse(h.plan()["release_authorized"])
        h = self.make()
        h.complete()
        h.now[0] += h.contract["resource_budget"]["elapsed_seconds"]
        self.assertEqual(h.plan()["action"], "BLOCKED_BUDGET")
        with self.assertRaisesRegex(RecoveryError, "elapsed"):
            h.prepare()

    def test_legacy_journal_after_red_is_not_rewritten_or_reinterpreted(self):
        h = Harness()
        self.addCleanup(h.close)
        h.to("red")
        h.complete()
        before = h.journal.read(h.run_id)
        reopen = Journal(h.journal.path, clock=lambda: h.now[0])
        self.assertEqual(reopen.read(h.run_id), before)
        self.assertNotIn("protocol", before)
        self.assertEqual(h.plan()["next_stage"], "remediator_1")
        h.complete()
        h.complete()
        h.complete()
        self.assertEqual(h.plan()["action"], "COMPLETE_EVIDENCE_CHAIN_UNRELEASED")
        self.assertEqual(h.journal.read(h.run_id)["sealed"]["red"], before["sealed"]["red"])

    def test_bundled_dispatch_payload_without_dispatch(self):
        h = self.make()
        aes = Path(__file__).resolve().parents[2]
        import json
        output = subprocess.check_output([sys.executable, "-B", str(aes/"work_dispatch.py")], text=True)
        payload = json.loads(output)
        self.assertIn(PROTOCOL, payload["message"])
        self.assertIn("Dispatch Remediator only for actionable findings",payload["message"])
        self.assertEqual(payload["model"],h.bundle["roster"]["aes-overseer"]["model"])
        self.assertEqual(h.bundle["protocol"],PROTOCOL)
        self.assertIsNone(h.bundle["source_commit"])
