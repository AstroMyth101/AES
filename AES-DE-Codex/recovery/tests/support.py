"""Synthetic actors only. No model or external service is called."""
from copy import deepcopy
from pathlib import Path
import tempfile

from aes_recovery import Journal, WRITERS, LEGACY_PROTOCOL, PROTOCOL, CURRENT_PROTOCOL, canonical, digest, object_digest, snapshot_directory
from checkpoint_dispatch import load_bundle, bound_roster

FIXTURE = Path(__file__).parent / "fixtures/upstream/AES-DE-Codex"
ORIGINAL_REQUEST = "SYNTHETIC: inspect and improve the isolated fixture. No external actions."
SUCCESS_NARRATIVE = "SYNTHETIC IMPLEMENTER SUCCESS NARRATIVE; never prime Red with this."


class Harness:
    def __init__(self, *, protocol=LEGACY_PROTOCOL, **policy):
        self.temp = tempfile.TemporaryDirectory(prefix="aes-recovery-synthetic-")
        self.root = Path(self.temp.name)
        self.workspace = self.root / "project"
        self.workspace.mkdir()
        (self.workspace / "fixture.txt").write_text("baseline\n")
        self.now = [1000.0]
        self.authority = {"scope_ref": "synthetic-owner-request-1",
                          "checkpoint_write": True, "agent_runs": True,
                          "project_write": True, "gates": {}}
        self.protocol = protocol
        self.bundle = load_bundle(FIXTURE if protocol == LEGACY_PROTOCOL else Path(__file__).resolve().parents[2])
        if protocol == PROTOCOL:
            # A minimal recorded legacy actor for P2 state-machine tests.
            # Its message is synthetic, not a live installation or new role.
            auditor = deepcopy(self.bundle["roster"]["aes-overseer"])
            auditor.update(task_name="aes_auditor", message="Synthetic recorded P2 Auditor")
            self.bundle["roster"]["aes-auditor"] = auditor
        self.context = {"workspace_id": str(self.workspace.resolve()),
                        "workspace_sha256": self.fingerprint(),
                        "source_identity": "synthetic:isolated-fixture",
                        "environment_sha256": object_digest({"python": "fixture", "network": False}),
                        "bundle_sha256": self.bundle["sha256"]}
        self.journal = Journal.create(self.root / "state" / "journal.sqlite",
                                      storage_authorized=True,
                                      protected_roots=[self.workspace], clock=lambda: self.now[0])
        self.contract = {
            "objective": ORIGINAL_REQUEST,
            "required": {"R-001": "Preserve the fixture behavior."},
            "prohibited": {"P-001": "No external actions."},
            "invariants": {"I-001": "One writer."},
            "verification": {"V-001": "Inspect synthetic fixture postconditions."},
            "owner_gates": {}, "known_unknowns": [],
            "risk_class": "LOW", "scope_boundary": "Temporary fixture only."}
        if protocol in {PROTOCOL, CURRENT_PROTOCOL}:
            self.contract.update(
                assurance_pathway="LIGHTWEIGHT", risk_rationale="Reversible synthetic fixture only.",
                completion_criteria={"C-001": {"condition": "Fixture evidence exists.", "verification": ["V-001"]}},
                resource_budget={"max_attempts": 10, "max_stage_attempts": 2, "elapsed_seconds": 1800,
                                 "remediation_cycles": 2, "compute_scope": "Pinned synthetic roles only."},
                escalation_conditions=["Observed scope or budget drift."])
        self.run_id = self.new_run(**policy)
        self.serial = 0

    def close(self):
        self.temp.cleanup()

    def fingerprint(self):
        return snapshot_directory(self.workspace)["sha256"]

    def current(self):
        return self.context | {"workspace_sha256": self.fingerprint()}

    def new_run(self, **policy):
        return self.journal.new_run(
            request=ORIGINAL_REQUEST, context=self.context, authority=self.authority,
            roster=bound_roster(self.bundle), mode="synthetic", protocol=self.protocol, **policy)

    def prepare(self, stage=None, **kw):
        self.serial += 1
        state = self.journal.read(self.run_id)
        stage = stage or state["next_stage"]
        options = {"stage": stage, "operation_id": f"synthetic-op-{self.serial}",
                   "context": self.current(), "authority": self.authority,
                   "write_intent": stage in WRITERS and self.authority["project_write"]}
        options.update(kw)
        return self.journal.prepare(self.run_id, **options)

    def receipt(self, envelope, status="completed", evidence_kind="synthetic_runtime",
                model=None, effort=None):
        args = envelope["spawn_args"]
        return {"source": "synthetic_host", "request_id": envelope["attempt_id"],
                "agent_id": None if status == "not_started" else
                            "synthetic-child-" + envelope["attempt_id"][:16],
                "status": status,
                "allocation": {"evidence_kind": evidence_kind,
                               "model": model or args["model"],
                               "reasoning_effort": effort or args["reasoning_effort"]},
                "synthetic": True}

    def packet(self, envelope, *, findings=None, closed=True, further_repair=True,
               verification="Verified within scope", verdict="PASS", changes=None,
               new_findings=None):
        state = self.journal.read(self.run_id)
        a = state["attempts"][envelope["attempt_id"]]
        stage = a["stage"]
        current = self.current()
        primary = canonical({"synthetic": True, "stage": stage, "attempt": a["ordinal"],
                             "before": a["context_before"], "after": current,
                             "observed": "SCRIPTED FIXTURE ONLY; no engineering agent ran"})
        sha = digest(primary)
        artifacts = {"primary_evidence": primary}
        check = {"V-001": {"status": verification, "evidence": [sha],
                           "basis": "Scripted synthetic fixture observation; no real review."}}
        report = "SYNTHETIC ROLE OUTPUT\n"
        if stage == "analyst":
            artifacts["task_contract"] = canonical(self.contract)
        elif stage in WRITERS:
            artifacts.update(
                verification_ledger=canonical(check),
                mutation_ledger=canonical({
                    "before": a["context_before"]["workspace_sha256"],
                    "after": current["workspace_sha256"], "changes": changes or [],
                    "write_ownership": "RELINQUISHED", "inspection_evidence_sha256": sha}))
            report += "WRITE OWNERSHIP: RELINQUISHED\n"
            if stage == "implementer":
                artifacts["baseline"] = canonical({"context": a["context_before"],
                                                   "primary_evidence": sha})
                artifacts["implementation_handoff"] = canonical({"claim": SUCCESS_NARRATIVE})
                report += SUCCESS_NARRATIVE
            else:
                artifacts["resolution_matrix"] = canonical({
                    key: {"disposition": "REPAIRED", "basis": "Synthetic repair",
                          "evidence": [sha]} for key in state["findings"]})
                if not state["findings"]:
                    report += "NO REMEDIATION REQUIRED\n"
        elif stage == "red":
            built = []
            for f in findings or []:
                built.append({"id": f.get("id", f"EA-F{len(built)+1:03d}"),
                              "severity": f.get("severity", "High"),
                              "blocking": f.get("blocking", True), "repair_in_scope": f.get("repair_in_scope", True),
                              "requirement": "R-001", "invariant": "I-001",
                              "description": "Synthetic defect for protocol testing.",
                              "closure_evidence_required": "Synthetic observed check.",
                              "evidence_sha256": sha})
            artifacts["findings_ledger"] = canonical(built)
        elif stage.startswith("blue"):
            new = []
            for f in new_findings or []:
                new.append({"id": f.get("id", f"EA-F{len(state['findings'])+len(new)+1:03d}"),
                            "severity": f.get("severity", "High"), "blocking": True,
                            "repair_in_scope": f.get("repair_in_scope", True),
                            "requirement": "R-001", "invariant": "I-001",
                            "description": "Synthetic new regression.",
                            "closure_evidence_required": "Synthetic check.",
                            "evidence_sha256": sha})
            artifacts.update(
                verification_ledger=canonical(check),
                blue_review=canonical({
                    "closures": {key: {"status": "CLOSED" if closed else "STILL OPEN",
                                      "evidence_sha256": sha, "basis": "Synthetic independent-role fixture"}
                                 for key in state["findings"]},
                    "new_findings": new, "further_repair_in_scope": further_repair}))
        elif stage == "auditor":
            audit = {"verdict": verdict, "verification": check,
                     "owner_release": "NOT GRANTED BY TECHNICAL AUDIT"}
            for group in ("required", "prohibited", "invariants"):
                audit[group] = {key: {"status": "SATISFIED", "evidence_sha256": sha}
                                for key in self.contract[group]}
            artifacts["audit_record"] = canonical(audit)
            report += "FINAL VERDICT: " + verdict + "\n"
        return report.encode(), artifacts

    def capture(self, envelope, **packet_kw):
        report, artifacts = self.packet(envelope, **packet_kw)
        self.journal.capture(self.run_id, envelope["attempt_id"], envelope["fencing_token"],
                             receipt=self.receipt(envelope), report=report, artifacts=artifacts,
                             context_after=self.current(), authority=self.authority)
        return report, artifacts

    def seal(self, envelope):
        self.journal.seal(self.run_id, envelope["attempt_id"], envelope["fencing_token"],
                          current_context=self.current(), authority=self.authority)

    def complete(self, **packet_kw):
        e = self.prepare()
        self.capture(e, **packet_kw)
        self.seal(e)
        return e

    def to(self, stage):
        while self.journal.read(self.run_id)["next_stage"] != stage:
            self.complete()

    def plan(self):
        return self.journal.plan(self.run_id, current_context=self.current(), authority=self.authority)

    def reconcile(self, envelope, status="failed", changes=None):
        a = self.journal.read(self.run_id)["attempts"][envelope["attempt_id"]]
        inspection = {"request_id": envelope["attempt_id"],
                      "before": a["context_before"]["workspace_sha256"],
                      "after": self.current()["workspace_sha256"], "changes": changes or [],
                      "basis": "Synthetic terminal worker and quiescent directory inspection"}
        self.journal.reconcile_terminal(
            self.run_id, envelope["attempt_id"], envelope["fencing_token"],
            receipt=self.receipt(envelope, status=status), current_context=self.current(),
            inspection=inspection, authority=self.authority)
