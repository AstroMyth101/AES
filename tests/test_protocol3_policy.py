"""Independent behavior checks for the conventional Protocol 3 review policy."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.policy import decide_review


def finding(identifier="EA-F001", **changes):
    value = {
        "id": identifier,
        "severity": "Moderate",
        "blocking": False,
        "repair_in_scope": True,
        "confidence": "High",
        "evidence_state": "Observed",
        "trigger": "A supported input reaches the affected entry point.",
        "impact": "The displayed result disagrees with the accepted requirement.",
        "evidence_refs": ["evidence/reproduction"],
    }
    value.update(changes)
    return value


def decision(disposition="FIX", **changes):
    value = {
        "disposition": disposition,
        "reason": "Disposition follows the recorded requirement and evidence.",
        "evidence_refs": ["evidence/adjudication"],
    }
    value.update(changes)
    return value


def assess(findings=None, decisions=None, **changes):
    arguments = {
        "review_complete": True,
        "findings": [] if findings is None else findings,
        "decisions": {} if decisions is None else decisions,
        "cycles_started": 0,
        "cycle_limit": 2,
        "repair_authorized": True,
    }
    arguments.update(changes)
    return decide_review(**arguments)


class Protocol3PolicyTests(unittest.TestCase):
    def assert_action(self, result, action, fix_ids=()):
        self.assertEqual(result["action"], action)
        self.assertEqual(result["fix_ids"], list(fix_ids))
        self.assertIsInstance(result["reason"], str)
        self.assertTrue(result["reason"].strip())

    def test_completed_clean_review_goes_directly_to_audit(self):
        self.assert_action(assess(), "AUDIT")

    def test_empty_incomplete_review_is_not_a_clean_review(self):
        self.assert_action(assess(review_complete=False), "INSUFFICIENT_EVIDENCE")

    def test_finding_cannot_authorize_its_own_repair(self):
        with self.assertRaises(ValueError):
            assess([finding()], {})

    def test_nonblocking_deferral_goes_to_audit_without_closing_finding(self):
        findings = [finding(severity="Low")]
        before = deepcopy(findings)
        result = assess(findings, {"EA-F001": decision("DEFER")})
        self.assert_action(result, "AUDIT")
        self.assertEqual(findings, before)

    def test_deferral_cannot_bypass_a_blocker_or_critical_finding(self):
        for changes in ({"blocking": True}, {"severity": "Critical"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                assess([finding(**changes)], {"EA-F001": decision("DEFER")})

    def test_dismissal_requires_a_reason_and_supporting_evidence(self):
        self.assert_action(
            assess([finding()], {"EA-F001": decision("DISMISS")}), "AUDIT"
        )
        for changes in ({"reason": ""}, {"reason": "   "}, {"evidence_refs": []}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                assess([finding()], {"EA-F001": decision("DISMISS", **changes)})

    def test_only_adjudicated_fixes_enter_the_repair_batch(self):
        result = assess(
            [finding(), finding("EA-F002", severity="Low")],
            {"EA-F001": decision("FIX"), "EA-F002": decision("DEFER")},
        )
        self.assert_action(result, "REMEDIATE", ["EA-F001"])

    def test_fix_cannot_bypass_authority_scope_or_cycle_budget(self):
        cases = (
            ({}, {"repair_authorized": False}),
            ({"repair_in_scope": False}, {}),
            ({}, {"cycles_started": 2, "cycle_limit": 2}),
            ({}, {"cycle_limit": 0}),
        )
        for finding_changes, policy_changes in cases:
            with self.subTest(finding=finding_changes, policy=policy_changes):
                result = assess(
                    [finding(**finding_changes)],
                    {"EA-F001": decision("FIX")},
                    **policy_changes,
                )
                self.assert_action(result, "AUDIT")

    def test_unresolved_investigation_reports_insufficient_evidence(self):
        result = assess(
            [finding(confidence="Low", evidence_state="Unknown / Unresolved")],
            {"EA-F001": decision("INVESTIGATE")},
        )
        self.assert_action(result, "INSUFFICIENT_EVIDENCE")

    def test_block_returns_for_negative_closeout_without_repair(self):
        result = assess(
            [finding(severity="Critical", blocking=True)],
            {"EA-F001": decision("BLOCK")},
        )
        self.assert_action(result, "AUDIT")

    def test_policy_does_not_mutate_findings_or_decisions(self):
        findings = [finding()]
        decisions = {"EA-F001": decision("FIX")}
        original = deepcopy((findings, decisions))
        assess(findings, decisions)
        self.assertEqual((findings, decisions), original)

    def test_truthy_values_cannot_forge_completion_authority_or_budget(self):
        cases = (
            {"review_complete": 1},
            {"repair_authorized": "false"},
            {"cycles_started": False},
            {"cycle_limit": True},
            {"cycles_started": -1},
            {"cycle_limit": -1},
        )
        for changes in cases:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                assess([finding()], {"EA-F001": decision("FIX")}, **changes)


if __name__ == "__main__":
    unittest.main()
