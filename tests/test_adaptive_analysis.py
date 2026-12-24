"""Offline adaptive role routing; receipts, actors and evidence are synthetic."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from test_protocol3_journal import V3Harness
from aes_recovery import (ADAPTIVE_ANALYSIS, ANALYSIS_CHECKS, PRIVACY_FIELDS,
                          LEGACY_PROTOCOL, PROTOCOL, Journal, RecoveryError,
                          canonical, digest, object_digest)
from support import Harness, SUCCESS_NARRATIVE


class AdaptiveHarness(V3Harness):
    def finalize(self, verdict="PASS", **changes):
        state = self.journal.read(self.run_id)
        changes.setdefault("analysis_route", state["analysis_route"])
        changes.setdefault("analysis_decision_ref", state["analysis_decision_ref"])
        return super().finalize(verdict, **changes)


class AdaptiveAnalysis(unittest.TestCase):
    def make(self, **kw):
        h = AdaptiveHarness(analysis_policy=ADAPTIVE_ANALYSIS, **kw)
        self.addCleanup(h.close)
        h.contract["privacy_boundary"] = dict.fromkeys(PRIVACY_FIELDS, "Synthetic private fixture only")
        h.contract["privacy_boundary"]["unresolved_checks"] = []
        return h

    def payload(self, h, *, failed=None, status="UNKNOWN", contract=True):
        state = h.journal.read(h.run_id)
        evidence = b"Synthetic fixture: bounded read-only analysis evidence; no real agent."
        checks = {name: {"status": "PASS", "basis": "Explicit fixture observation",
                         "evidence_refs": [digest(evidence)]} for name in ANALYSIS_CHECKS}
        if failed:
            checks[failed] = {"status": status, "basis": "Synthetic disqualifier", "evidence_refs": []}
        c = deepcopy(h.contract) if contract else None
        binding = object_digest({"run_id": h.run_id, "revision": state["revision"],
                                 "request_ref": state["request_ref"], "context": h.current(),
                                 "authority": h.authority, "checks": checks, "contract": c})
        roster = h.bundle["roster"]["aes-overseer"]
        receipt = {"source": "synthetic_host", "request_id": "synthetic-coordinator-request",
                   "agent_id": "synthetic-overseer", "status": "running",
                   "analysis_binding_sha256": binding,
                   "allocation": {"evidence_kind": "synthetic_runtime", "model": roster["model"],
                                  "reasoning_effort": roster["reasoning_effort"]}}
        return {"checks": checks, "contract": c, "receipt": receipt, "current_context": h.current(),
                "authority": h.authority, "expected_revision": state["revision"], "evidence": [evidence]}

    def resolve(self, h, **kw):
        return h.journal.resolve_analysis(h.run_id, **self.payload(h, **kw))

    def rejected(self, h, packet, message):
        before = h.journal.read(h.run_id)
        with self.assertRaisesRegex(RecoveryError, message):
            h.journal.resolve_analysis(h.run_id, **packet)
        self.assertEqual(h.journal.read(h.run_id), before)

    def test_consolidated_clean_chain_and_neutral_handoff(self):
        h = self.make(require_allocation=True)
        self.assertEqual(h.plan()["action"], "OVERSEER_ANALYSIS")
        with self.assertRaisesRegex(RecoveryError, "stage order"):
            h.prepare(stage="analyst")
        with self.assertRaisesRegex(RecoveryError, "stage order"):
            h.prepare(stage="overseer_analysis")
        with self.assertRaisesRegex(RecoveryError, "stage order"):
            h.prepare(stage="implementer")
        self.resolve(h)
        state = h.journal.read(h.run_id)
        self.assertEqual(h.plan()["stage_skips"][0]["stage"], "analyst")
        self.assertEqual(state["sealed"], {})
        self.assertEqual(state["attempts"], {})
        self.assertEqual(state["budget"]["reserved"], 0)
        record = json.loads(h.journal.evidence(state["analysis_decision_ref"]))
        self.assertEqual(record["route"], "OVERSEER_CONSOLIDATED")
        self.assertEqual(record["coordinator"]["agent_id"], "synthetic-overseer")
        self.assertEqual(h.journal.evidence(state["contract_ref"]), canonical(h.contract))
        reopened = Journal(h.journal.path, clock=lambda: h.now[0])
        self.assertEqual(reopened.read(h.run_id), state)
        self.assertEqual(h.plan()["next_stage"], "implementer")
        with self.assertRaisesRegex(RecoveryError, "not awaiting"):
            self.resolve(h)
        h.complete()
        with self.assertRaisesRegex(RecoveryError, "not awaiting"):
            h.journal.finalize_audit(h.run_id, report=b"invalid premature audit", audit_record={},
                                     current_context=h.current(), authority=h.authority,
                                     expected_revision=h.journal.read(h.run_id)["revision"])
        red = h.prepare()
        self.assertIn("OVERSEER_CONSOLIDATED", red["spawn_args"]["message"])
        self.assertNotIn(SUCCESS_NARRATIVE, red["spawn_args"]["message"])
        h.capture(red)
        h.seal(red)
        h.adjudicate()
        with self.assertRaisesRegex(RecoveryError, "analysis provenance"):
            h.finalize(analysis_route="SEPARATE_ANALYST")
        h.finalize()
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 2)
        self.assertNotIn("analyst", h.plan()["sealed_stages"])
        self.assertEqual(h.plan()["action"], "COMPLETE_EVIDENCE_CHAIN_UNRELEASED")
        self.assertFalse(h.plan()["release_authorized"])

    def test_every_disqualifier_routes_to_real_analyst(self):
        for check in ANALYSIS_CHECKS:
            for status in ("FAIL", "UNKNOWN"):
                with self.subTest(check=check, status=status):
                    h = self.make()
                    self.resolve(h, failed=check, status=status, contract=False)
                    self.assertEqual(h.plan()["analysis_route"], "SEPARATE_ANALYST")
                    self.assertEqual(h.plan()["next_stage"], "analyst")
                    self.assertEqual(h.plan()["stage_skips"], [])
                    state = h.journal.read(h.run_id)
                    self.assertIsNone(state["contract_ref"])
                    self.assertEqual(state["budget"]["reserved"], 0)
                    with self.assertRaisesRegex(RecoveryError, "stage order"):
                        h.prepare(stage="implementer")
                    h.complete()
                    self.assertIn("analyst", h.plan()["sealed_stages"])
                    self.assertEqual(h.plan()["specialist_attempts_reserved"], 1)

    def test_invalid_contract_never_bypasses_analyst(self):
        for key, val, error in (
            ("risk_class", "MODERATE", "risk-proportionate"),
            ("assurance_pathway", "STANDARD", "contradicts"),
            ("known_unknowns", ["Missing input"], "contradicts"),
            ("privacy_boundary", {}, "privacy boundary"),
            ("verification", {}, "missing verification"),
            ("owner_gates", {"G-001": {"condition": "Owner approval", "stages": ["analyst"]}}, "owner gate closed"),
        ):
            with self.subTest(key=key):
                h = self.make()
                h.contract[key] = val
                self.rejected(h, self.payload(h), error)

    def test_rejects_unknown_evidence_incomplete_checklist_and_unbound_receipt(self):
        h = self.make()
        for mutate, reason in (
            (lambda p: p["checks"].pop("objective_acceptance"), "checklist"),
            (lambda p: p["checks"]["objective_acceptance"].update(evidence_refs=[]), "eligibility"),
            (lambda p: p["checks"]["objective_acceptance"].update(evidence_refs=["0"*64]), "eligibility"),
            (lambda p: p["receipt"].update(analysis_binding_sha256="0"*64), "does not bind"),
            (lambda p: p.update(expected_revision=0), "stale"),
        ):
            packet = self.payload(h)
            mutate(packet)
            self.rejected(h, packet, reason)

    def test_required_allocation_unknown_and_substitution_block(self):
        h = self.make(require_allocation=True)
        packet = self.payload(h)
        packet["receipt"]["allocation"]["evidence_kind"] = "unavailable"
        self.rejected(h, packet, "allocation is unknown")
        packet = self.payload(h)
        packet["receipt"]["allocation"]["model"] = "substitute"
        self.rejected(h, packet, "model provenance")
        packet = self.payload(h)
        packet["receipt"]["allocation"]["reasoning_effort"] = "substitute"
        self.rejected(h, packet, "model provenance")

    def test_context_and_authority_and_workspace_claims(self):
        h = self.make()
        packet = self.payload(h)
        packet["authority"] = h.authority | {"checkpoint_write": False}
        self.rejected(h, packet, "checkpoint writes")
        packet = self.payload(h)
        packet["current_context"] = h.current() | {"bundle_sha256": "0"*64}
        self.rejected(h, packet, "input drift")
        # A second run owns the same workspace; no analysis can be accepted.
        other = h.new_run()
        h.journal.prepare(other, stage="analyst", operation_id="other", context=h.current(),
                          authority=h.authority)
        self.rejected(h, self.payload(h), "workspace ownership")

    def test_owner_agent_and_writer_authority_not_expanded(self):
        h = self.make()
        self.resolve(h)
        h.authority["project_write"] = False
        with self.assertRaisesRegex(RecoveryError, "mutation not authorized"):
            h.prepare(write_intent=True)
        h.authority["agent_runs"] = False
        self.assertEqual(h.plan()["action"], "BLOCKED_PERMISSION")
        with self.assertRaisesRegex(RecoveryError, "agent runs not authorized"):
            h.prepare()

    def test_consolidated_repair_still_requires_blue_and_writer_relinquishment(self):
        h = self.make()
        self.resolve(h)
        h.complete()
        h.complete(findings=[{}])
        h.adjudicate()
        h.complete()
        self.assertEqual(h.plan()["next_stage"], "blue_1")
        with self.assertRaisesRegex(RecoveryError, "not awaiting"):
            h.finalize()
        h.complete(closed=True)
        h.adjudicate()
        h.finalize()
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 4)
        self.assertEqual(h.plan()["remediation_cycles_started"], 1)

    def test_incomplete_review_blocks_pass_even_when_consolidated(self):
        h = self.make()
        self.resolve(h)
        h.complete()
        h.complete(review_status="INCONCLUSIVE")
        h.adjudicate()
        with self.assertRaisesRegex(RecoveryError, "completed independent review"):
            h.finalize()
        h.finalize("INSUFFICIENT EVIDENCE")

    def test_review_cannot_reuse_coordinator_or_implementer_child(self):
        for identity in ("synthetic-overseer", "implementer"):
            with self.subTest(identity=identity):
                h = self.make()
                self.resolve(h)
                e = h.complete()
                prior = h.journal.read(h.run_id)["attempts"][e["attempt_id"]]["agent_id"]
                red = h.prepare()
                report, artifacts = h.packet(red)
                receipt = h.receipt(red)
                receipt["agent_id"] = prior if identity == "implementer" else identity
                h.journal.capture(h.run_id, red["attempt_id"], red["fencing_token"], receipt=receipt,
                                  report=report, artifacts=artifacts, context_after=h.current(),
                                  authority=h.authority)
                with self.assertRaisesRegex(RecoveryError, "identity"):
                    h.seal(red)
                self.assertEqual(h.plan()["action"], "VERIFY_CAPTURED_OUTPUT")

    def test_hold_is_durable_and_cannot_reset_budget_or_uncertain_writer(self):
        h = self.make()
        self.resolve(h)
        e = h.prepare()
        def hold():
            state = h.journal.read(h.run_id)
            h.journal.hold_adaptive_analysis(h.run_id, reason="New dependency", evidence=[b"fixture"],
                                             current_context=h.current(), authority=h.authority,
                                             expected_revision=state["revision"])
        with self.assertRaisesRegex(RecoveryError, "not a holdable"):
            hold()
        h.capture(e)
        h.seal(e)
        hold()
        self.assertEqual(h.plan()["action"], "BLOCKED_ANALYSIS_ESCALATION")
        self.assertEqual(h.plan()["specialist_attempts_reserved"], 1)
        with self.assertRaisesRegex(RecoveryError, "re-contracting"):
            h.prepare()
        self.assertIsNotNone(h.journal.read(h.run_id)["contract_ref"])

    def test_historical_and_unopted_runs_do_not_change(self):
        for protocol in (LEGACY_PROTOCOL, PROTOCOL):
            h = Harness(protocol=protocol)
            self.addCleanup(h.close)
            self.assertEqual(h.plan()["next_stage"], "analyst")
            with self.assertRaisesRegex(RecoveryError, "unsupported analysis policy"):
                h.new_run(analysis_policy=ADAPTIVE_ANALYSIS)
        h = V3Harness()
        self.addCleanup(h.close)
        self.assertEqual(h.plan()["next_stage"], "analyst")
        self.assertNotIn("analysis_policy", h.journal.read(h.run_id))

    def test_host_label_is_not_a_verified_receipt(self):
        h = self.make()
        # New host-mode run, same fixture context and roster; no runtime called.
        from checkpoint_dispatch import bound_roster
        h.run_id = h.journal.new_run(request=h.contract["objective"], context=h.current(),
                                     authority=h.authority, roster=bound_roster(h.bundle),
                                     mode="host", analysis_policy=ADAPTIVE_ANALYSIS)
        packet = self.payload(h)
        packet["receipt"]["source"] = "runtime_host"
        packet["receipt"]["allocation"]["evidence_kind"] = "runtime_metadata"
        self.rejected(h, packet, "verifier is not installed")


if __name__ == "__main__":
    unittest.main()
