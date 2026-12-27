"""AES recovery reference prototype. Python 3.11+, standard library, NO agent API.

This module records and plans. It never dispatches, resumes, terminates, edits a
project, or authorizes a release. Runtime receipts are inputs from a trusted host
adapter, not facts established by parsing JSON. Synthetic runs stay labeled.
"""
from __future__ import annotations

from contextlib import closing, contextmanager
from copy import deepcopy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile
import time
import uuid

# Bind the sibling policy even when a host imports this module by file path.
_policy_path = Path(__file__).with_name("protocol3_policy.py")
_policy_spec = importlib.util.spec_from_file_location("aes_protocol3_policy", _policy_path)
_policy = importlib.util.module_from_spec(_policy_spec)
exec(compile(_policy_path.read_bytes(), str(_policy_path), "exec"), _policy.__dict__)
decide_review, validate_finding = _policy.decide_review, _policy.validate_finding

SCHEMA = 1
LEGACY_PROTOCOL = "AES-PROTOCOL-1"
PROTOCOL = "AES-PROTOCOL-2"  # Public compatibility name; do not reinterpret stored runs.
CURRENT_PROTOCOL = "AES-PROTOCOL-3"
SUPPORTED_PROTOCOLS = {LEGACY_PROTOCOL, PROTOCOL, CURRENT_PROTOCOL}
REMEDIATORS = ("remediator_1", "remediator_2")
MAX_BLOB = 16 * 1024 * 1024
STAGES = {
    "analyst": "aes-analyst",
    "implementer": "aes-implementer",
    "red": "aes-red-reviewer",
    "remediator_1": "aes-remediator",
    "blue_initial": "aes-blue-reviewer",
    "blue_1": "aes-blue-reviewer",
    "remediator_2": "aes-remediator",
    "blue_2": "aes-blue-reviewer",
    "auditor": "aes-auditor",
}
V3_STAGES = {k: v for k, v in STAGES.items() if k not in {"auditor", "blue_initial"}}
V3_COORDINATOR_STAGES = {"adjudication", "overseer_audit"}
ADAPTIVE_ANALYSIS = "adaptive-v1"
ANALYSIS_CHECKS = frozenset({
    "objective_unambiguous", "narrow_reversible_low_risk",
    "no_material_sensitive_impact", "read_only_evidence_sufficient",
    "no_specialist_or_separate_author_required", "objective_acceptance",
    "authority_privacy_and_budget_clear",
})
PRIVACY_FIELDS = frozenset({"destination_visibility", "audience", "permitted_content",
                           "approved_attribution", "connector_limits"})
WRITERS = {"implementer", "remediator_1", "remediator_2"}
REQUIRED = {
    "analyst": {"task_contract"},
    "implementer": {"baseline", "implementation_handoff", "mutation_ledger",
                    "verification_ledger"},
    "red": {"findings_ledger"},
    "remediator_1": {"resolution_matrix", "mutation_ledger", "verification_ledger"},
    "remediator_2": {"resolution_matrix", "mutation_ledger", "verification_ledger"},
    "blue_initial": {"blue_review", "verification_ledger"},
    "blue_1": {"blue_review", "verification_ledger"},
    "blue_2": {"blue_review", "verification_ledger"},
    "auditor": {"audit_record"},
}
VERIFICATION = {"Not Performed", "Partial", "Verified within scope", "Failed",
                "Inconclusive", "Blocked"}
VERDICTS = {"PASS", "PASS WITH RESIDUAL RISK", "REMEDIATION REQUIRED",
            "HALT", "INSUFFICIENT EVIDENCE"}
CLOSURES = {"CLOSED", "STILL OPEN", "INCONCLUSIVE", "BLOCKED"}
DISPOSITIONS = {"REPAIRED", "NOT REPRODUCED", "INVALID FINDING", "BLOCKED",
                "ACCEPTED RISK"}
CONTEXT_KEYS = {"workspace_id", "workspace_sha256", "source_identity",
                "environment_sha256", "bundle_sha256"}


class RecoveryError(RuntimeError):
    """Fail-closed policy, identity, integrity, or ordering failure."""


def require(condition, message):
    if not condition:
        raise RecoveryError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _stream_digest(stream):
    """Hash a file or SQLite blob and count exactly the bytes hashed."""
    checksum = hashlib.sha256()
    size = 0
    while chunk := stream.read(256 * 1024):
        checksum.update(chunk)
        size += len(chunk)
    return checksum.hexdigest(), size


def object_digest(value):
    return digest(canonical(value))


def _valid_context(value):
    require(set(value) == CONTEXT_KEYS, "incomplete material-input context")
    for key in ("workspace_id", "source_identity"):
        require(isinstance(value[key], str) and value[key].strip(), f"missing {key}")
    for key in CONTEXT_KEYS - {"workspace_id", "source_identity"}:
        require(re.fullmatch(r"[a-f0-9]{64}", value[key]) is not None,
                f"invalid {key}")


def _valid_authority(value):
    require(isinstance(value, dict), "authority must come from the current host")
    for key in ("checkpoint_write", "agent_runs", "project_write"):
        require(type(value.get(key)) is bool, f"missing boolean authority: {key}")
    require(isinstance(value.get("scope_ref"), str) and value["scope_ref"].strip(),
            "missing authority scope reference")
    require(isinstance(value.get("gates", {}), dict), "invalid owner gate receipts")


def snapshot_directory(root):
    """Read a quiescent regular-file fixture/scope; no exclusions, no symlinks.

    A production Git adapter must additionally bind HEAD, index, staged/unstaged
    state, untracked/ignored material files, submodules, tools, and dependencies.
    This deliberately refuses .git instead of claiming to model Git semantics.
    It is not a filesystem snapshot against concurrent writers.
    """
    root = Path(root)
    require(not root.is_symlink(), "symlink workspace root is unsupported")
    root = root.resolve(strict=True)
    entries = []
    for p in sorted(root.rglob("*")):
        require(not p.is_symlink(), "symlinks require a production snapshot adapter")
        relative = p.relative_to(root).as_posix()
        require(relative != ".git" and not relative.startswith(".git/"),
                "use a Git-aware production snapshot adapter for repositories")
        info = p.stat()
        if stat.S_ISDIR(info.st_mode):
            entries.append({"path": relative, "kind": "directory"})
            continue
        require(stat.S_ISREG(info.st_mode), "special filesystem entry unsupported")
        require(info.st_nlink == 1, "hardlinks require a production snapshot adapter")
        with p.open("rb") as stream:
            sha, size = _stream_digest(stream)
        after = p.stat()
        require(size == info.st_size == after.st_size and
                (info.st_mtime_ns, info.st_ino) == (after.st_mtime_ns, after.st_ino),
                "workspace changed during inspection")
        entries.append({"path": relative, "kind": "file", "sha256": sha,
                        "mode": stat.S_IMODE(info.st_mode)})
    return {"root": str(root), "entries": entries, "sha256": object_digest(entries)}


class Journal:
    """One local coordination authority; separate databases do not share locks."""

    def __init__(self, path, clock=time.time, receipt_verifier=None):
        self.path = Path(path).absolute()
        self.clock = clock
        self.receipt_verifier = receipt_verifier

    @classmethod
    def create(cls, path, *, storage_authorized, protected_roots=(), clock=time.time):
        require(storage_authorized is True, "checkpoint storage is not authorized")
        path = Path(path).absolute()
        for parent in (path, *path.parents):
            require(not parent.is_symlink(), "checkpoint symlinks are unsupported")
        for root in protected_roots:
            require(not path.resolve().is_relative_to(Path(root).resolve()),
                    "checkpoint store must be outside the protected project")
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        journal = cls(path, clock)
        try:
            with closing(sqlite3.connect(path)) as db, db:
                db.executescript("""
                    PRAGMA journal_mode=DELETE;
                    PRAGMA synchronous=FULL;
                    PRAGMA user_version=1;
                    CREATE TABLE meta(snapshot_only INTEGER NOT NULL,
                                      protected_roots TEXT NOT NULL);
                    CREATE TABLE blobs(sha TEXT PRIMARY KEY, data BLOB NOT NULL);
                    CREATE TABLE runs(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                    CREATE TABLE events(
                        run_id TEXT NOT NULL, seq INTEGER NOT NULL,
                        body TEXT NOT NULL, sha TEXT NOT NULL,
                        PRIMARY KEY(run_id, seq));
                    CREATE TABLE claims(
                        workspace TEXT PRIMARY KEY, run_id TEXT NOT NULL,
                        attempt_id TEXT NOT NULL, token INTEGER NOT NULL);
                    CREATE TRIGGER blobs_no_update BEFORE UPDATE ON blobs
                        BEGIN SELECT RAISE(ABORT, 'immutable evidence'); END;
                    CREATE TRIGGER blobs_no_delete BEFORE DELETE ON blobs
                        BEGIN SELECT RAISE(ABORT, 'immutable evidence'); END;
                    CREATE TRIGGER events_no_update BEFORE UPDATE ON events
                        BEGIN SELECT RAISE(ABORT, 'immutable history'); END;
                    CREATE TRIGGER events_no_delete BEFORE DELETE ON events
                        BEGIN SELECT RAISE(ABORT, 'immutable history'); END;
                """)
                db.execute("INSERT INTO meta VALUES(0,?)",
                           (canonical([str(Path(p).resolve()) for p in protected_roots]).decode(),))
            return journal
        except BaseException:
            # Keep failed initialization for inspection; never replace another DB.
            raise

    @contextmanager
    def _connection(self, write=False):
        require(self.path.is_file() and not self.path.is_symlink(),
                "checkpoint database is missing or a symlink")
        uri = self.path.resolve().as_uri() + ("?mode=rw" if write else "?mode=ro")
        db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=2)
        db.row_factory = sqlite3.Row
        try:
            require(db.execute("PRAGMA user_version").fetchone()[0] == SCHEMA,
                    "unsupported checkpoint schema")
            require(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
                    "SQLite integrity failure")
            if write:
                require(db.execute("SELECT snapshot_only FROM meta").fetchone()[0] == 0,
                        "exported snapshot is quarantined; live restore needs host fencing")
                db.execute("PRAGMA synchronous=FULL")
                db.execute("BEGIN IMMEDIATE")
            else:
                db.execute("PRAGMA query_only=ON")
                db.execute("BEGIN")
            yield db
            if write:
                db.commit()
        finally:
            if db.in_transaction:
                db.rollback()
            db.close()

    def _load(self, db, run_id):
        row = db.execute("SELECT body FROM runs WHERE id=?", (run_id,)).fetchone()
        require(row is not None, "unknown run")
        state = json.loads(row["body"])
        require(state.get("schema") == SCHEMA, "unsupported run schema")
        previous = "0" * 64
        # Each event carries a full state. Only retain the last one for comparison.
        seq = 0
        events = db.execute("SELECT seq,body,sha FROM events WHERE run_id=? ORDER BY seq",
                            (run_id,))
        for seq, event in enumerate(events, 1):
            body = json.loads(event["body"])
            require(event["seq"] == seq and body["previous"] == previous and
                    body["seq"] == seq and body["run_id"] == run_id,
                    "event order or chain mismatch")
            require(object_digest(body) == event["sha"], "event checksum mismatch")
            previous = event["sha"]
        require(seq > 0, "missing event history")
        require(body["state"] == state and state["revision"] == seq,
                "materialized state differs from committed history")
        for sha in state["evidence_refs"]:
            self._verify_blob(db, sha)
        active = state["active"]
        claim = db.execute("SELECT * FROM claims WHERE workspace=?",
                           (state["context"]["workspace_id"],)).fetchone()
        if active:
            a = state["attempts"][active]
            require(claim is not None and claim["run_id"] == run_id and
                    claim["attempt_id"] == active and claim["token"] == a["token"],
                    "active stage lost its ownership claim")
        elif claim is not None:
            require(claim["run_id"] != run_id, "orphan ownership claim")
        return state

    def _save(self, db, state, kind):
        previous = db.execute("SELECT sha FROM events WHERE run_id=? ORDER BY seq DESC LIMIT 1",
                              (state["run_id"],)).fetchone()
        state["revision"] += 1
        event = {"run_id": state["run_id"], "seq": state["revision"],
                 "previous": previous[0] if previous else "0" * 64,
                 "kind": kind, "recorded_at_epoch": self.clock(), "state": state}
        body = canonical(state).decode()
        db.execute("INSERT INTO runs VALUES(?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body",
                   (state["run_id"], body))
        encoded = canonical(event)
        db.execute("INSERT INTO events VALUES(?,?,?,?)",
                   (state["run_id"], state["revision"], encoded.decode(), digest(encoded)))

    @staticmethod
    def _verify_blob(db, sha):
        row = db.execute("SELECT rowid FROM blobs WHERE sha=? AND typeof(data)='blob'",
                         (sha,)).fetchone()
        require(row is not None, "missing or corrupt evidence blob")
        with db.blobopen("blobs", "data", row[0], readonly=True) as stream:
            actual, _ = _stream_digest(stream)
        require(actual == sha, "missing or corrupt evidence blob")

    @staticmethod
    def _blob(db, sha):
        row = db.execute("SELECT data FROM blobs WHERE sha=?", (sha,)).fetchone()
        require(row is not None and digest(row[0]) == sha, "missing or corrupt evidence blob")
        return bytes(row[0])

    def _put(self, db, state, data):
        require(isinstance(data, bytes) and 0 < len(data) <= MAX_BLOB,
                "evidence must be nonempty bytes within the blob limit")
        sha = digest(data)
        db.execute("INSERT OR IGNORE INTO blobs VALUES(?,?)", (sha, data))
        require(self._blob(db, sha) == data, "content-address collision")
        if sha not in state["evidence_refs"]:
            state["evidence_refs"].append(sha)
            state["evidence_refs"].sort()
        return sha

    def read(self, run_id):
        with self._connection() as db:
            return self._load(db, run_id)

    def evidence(self, sha):
        with self._connection() as db:
            return self._blob(db, sha)

    def new_run(self, *, request, context, authority, roster, mode="synthetic",
                max_attempts=10, max_stage_attempts=2, retry_delay=60,
                require_allocation=False, protocol=CURRENT_PROTOCOL, analysis_policy=None):
        _valid_context(context)
        _valid_authority(authority)
        require(authority["checkpoint_write"], "checkpoint writes not authorized")
        require(mode in {"synthetic", "host"}, "invalid evidence mode")
        require(protocol in SUPPORTED_PROTOCOLS, "unsupported AES protocol")
        require(analysis_policy is None or
                (type(analysis_policy) is str and analysis_policy == ADAPTIVE_ANALYSIS
                 and protocol == CURRENT_PROTOCOL), "unsupported analysis policy")
        require(isinstance(request, str) and request.strip(), "empty owner request")
        require(type(max_attempts) is int and 1 <= max_attempts <= 100, "invalid budget")
        require(type(max_stage_attempts) is int and 1 <= max_stage_attempts <= 5,
                "invalid per-stage attempt budget")
        require(type(retry_delay) in (int, float) and 0 <= retry_delay <= 86400,
                "invalid backoff")
        require(type(require_allocation) is bool, "invalid provenance policy")
        stage_roles = V3_STAGES if protocol == CURRENT_PROTOCOL else STAGES
        require(set(roster) == set(stage_roles.values()) | {"aes-overseer"}, "incomplete roster")
        for role, args in roster.items():
            require(args.get("task_name") == role.replace("-", "_") and
                    args.get("fork_turns") == "none" and args.get("model") and
                    args.get("reasoning_effort") and args.get("message"), "invalid role assignment")
        with self._connection(write=True) as db:
            run_id = uuid.uuid4().hex
            state = {"run_id": run_id, "schema": SCHEMA, "revision": 0, "mode": mode,
                     "context": deepcopy(context), "authority_ceiling": deepcopy(authority),
                     "roster_ref": None, "request_ref": None, "contract_ref": None,
                     "next_stage": "analyst", "active": None, "attempts": {}, "sealed": {},
                     "findings": {}, "closures": {}, "evidence_refs": [], "fence": 0,
                     "budget": {"max_attempts": max_attempts,
                                "max_stage_attempts": max_stage_attempts,
                                "reserved": 0, "retry_delay": retry_delay},
                     "not_before": 0, "require_allocation": require_allocation,
                     "coordinator_observations": [], "release_authorized": False}
            # Legacy events are hash-chained as originally stored; no database migration or rewrite.
            if protocol != LEGACY_PROTOCOL:
                state.update(protocol=protocol, created_at=self.clock(), remediation_skips=[])
            if protocol == CURRENT_PROTOCOL:
                state.update(decisions={}, decision_history=[], authorized_fix_ids=[],
                             stage_skips=[], latest_review=None, audit_ref=None)
            if analysis_policy == ADAPTIVE_ANALYSIS:
                state.update(analysis_policy=analysis_policy, analysis_route=None,
                             next_stage="overseer_analysis")
            state["request_ref"] = self._put(db, state, request.encode())
            state["roster_ref"] = self._put(db, state, canonical(roster))
            self._save(db, state, "RUN_CREATED")
            return run_id

    @staticmethod
    def _control_matches(state, context, allow_workspace_change=False):
        _valid_context(context)
        for key in CONTEXT_KEYS:
            if allow_workspace_change and key == "workspace_sha256":
                continue
            require(context[key] == state["context"][key], f"material input drift: {key}")

    @staticmethod
    def _authority(state, authority, *, dispatch=False, stage=None, write_intent=False):
        _valid_authority(authority)
        ceiling = state["authority_ceiling"]
        require(authority["checkpoint_write"] and ceiling["checkpoint_write"],
                "checkpoint writes not currently authorized")
        require(authority["scope_ref"] == ceiling["scope_ref"], "authorization scope changed")
        if dispatch:
            require(authority["agent_runs"] and ceiling["agent_runs"],
                    "agent runs not authorized")
            if write_intent:
                require(stage in WRITERS and authority["project_write"] and
                        ceiling["project_write"], "project mutation not authorized")

    def _contract(self, db, state):
        return json.loads(self._blob(db, state["contract_ref"])) if state["contract_ref"] else None

    @staticmethod
    def _is_v2(state):
        protocol = state.get("protocol", LEGACY_PROTOCOL)
        require(protocol in SUPPORTED_PROTOCOLS, "unsupported stored AES protocol")
        return protocol == PROTOCOL

    @staticmethod
    def _is_v3(state):
        return state.get("protocol") == CURRENT_PROTOCOL

    @classmethod
    def _bounded_contract(cls, state):
        return cls._is_v2(state) or cls._is_v3(state)

    @classmethod
    def _stage_roles(cls, state):
        return V3_STAGES if cls._is_v3(state) else STAGES

    @staticmethod
    def _started_remediations(state):
        # Subsequent attempts within one reconciled stage retain the same cycle.
        return {a["stage"] for a in state["attempts"].values()
                if a["stage"] in REMEDIATORS and a["agent_id"] is not None}

    @staticmethod
    def _gates_open(contract, authority, stage):
        return all(authority.get("gates", {}).get(gate) is True
                   for gate, spec in contract["owner_gates"].items() if stage in spec["stages"])

    def _repair_candidate(self, state, contract, authority, *, after, blue_allows=True):
        cycles = self._started_remediations(state)
        cap = contract["resource_budget"]["remediation_cycles"]
        next_cycle = next((n for n in REMEDIATORS if n not in state["sealed"]), None)
        actionable = sorted(k for k, f in state["findings"].items()
                            if f.get("repair_in_scope") is True and state["closures"][k] != "CLOSED"
                            and (after == "red" or f["blocking"]))
        reason = None
        if not actionable:
            reason = "NO ACTIONABLE FINDINGS" if after == "red" else "NO ACTIONABLE BLOCKERS"
        elif not (next_cycle and len(cycles) < cap):
            reason = "REMEDIATION CYCLE LIMIT REACHED"
        elif not (blue_allows and authority["project_write"] and
                  state["authority_ceiling"]["project_write"] and
                  self._gates_open(contract, authority, next_cycle)):
            reason = "REPAIR NOT AUTHORIZED OR OUT OF SCOPE"
        if reason is not None:
            state["remediation_skips"].append({"after": after, "reason": reason,
                                              "open_findings": sorted(k for k in state["findings"]
                                                  if state["closures"][k] != "CLOSED")})
            return None
        return next_cycle

    def _undispatched_repair_denial(self, state, contract, authority):
        """Identify an explicit current denial, never infer denial from a missing gate."""
        stage = state["next_stage"]
        if (not self._bounded_contract(state) or stage not in REMEDIATORS or state["active"] is not None
                or any(a["stage"] == stage for a in state["attempts"].values())):
            return None
        if self._is_v3(state) and self._budget_problem(state, contract, 0):
            return "REMEDIATION RESOURCE BUDGET EXHAUSTED"
        if not (authority["project_write"] and state["authority_ceiling"]["project_write"]):
            return "PROJECT WRITE AUTHORITY DENIED"
        if any(authority.get("gates", {}).get(gate) is False
               for gate, spec in contract["owner_gates"].items() if stage in spec["stages"]):
            return "REMEDIATION OWNER GATE DENIED"
        return None

    def skip_pending_remediation(self, run_id, *, current_context, authority,
                                 decision_ref, expected_revision):
        """Record a host-authorized abandonment of an undispatched V2 repair.

        The host must establish the definitive denial and decision reference.
        This never clears an active or previously attempted stage, changes
        findings, creates a writer, releases ownership, or authorizes dispatch.
        """
        require(isinstance(decision_ref, str) and decision_ref.strip(),
                "repair abandonment requires an attributable decision")
        require(type(expected_revision) is int, "repair abandonment requires current revision")
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority, dispatch=True)
            self._control_matches(state, current_context)
            require(state["revision"] == expected_revision, "stale coordinator revision")
            contract = self._contract(db, state)
            require(contract is not None, "missing accepted task contract")
            denial = self._undispatched_repair_denial(state, contract, authority)
            require(denial is not None, "no definitively denied, undispatched V2 remediation")
            stage = state["next_stage"]
            sealed = state["sealed"]
            require("red" in sealed and
                    all("blue_" + cycle[-1] in sealed for cycle in self._started_remediations(state)),
                    "repair abandonment requires prior independent review")
            if stage == "remediator_2":
                require("blue_1" in sealed, "second repair requires prior Blue")
                after, next_stage = "blue_1", "auditor"
            elif "blue_initial" in sealed:
                after, next_stage = "blue_initial", "auditor"
            else:
                after, next_stage = "red", "blue_initial"
            state["remediation_skips"].append({
                "after": after, "stage": stage, "reason": denial, "decision_ref": decision_ref,
                "open_findings": sorted(k for k in state["findings"]
                                        if state["closures"][k] != "CLOSED")})
            state["next_stage"] = "overseer_audit" if self._is_v3(state) else next_stage
            if self._is_v3(state):
                state["authorized_fix_ids"] = []
            self._save(db, state, "UNDISPATCHED_REMEDIATION_ABANDONED")

    def _budget_problem(self, state, contract, stage_count):
        basis = state["budget"]
        max_attempts = basis["max_attempts"]
        max_stage_attempts = basis["max_stage_attempts"]
        if self._bounded_contract(state) and contract is not None:
            limit = contract["resource_budget"]
            max_attempts = min(max_attempts, limit["max_attempts"])
            max_stage_attempts = min(max_stage_attempts, limit["max_stage_attempts"])
            if self.clock() - state["created_at"] >= limit["elapsed_seconds"]:
                return "elapsed resource budget exhausted"
        if basis["reserved"] >= max_attempts:
            return "run attempt budget exhausted"
        if stage_count >= max_stage_attempts:
            return "stage attempt budget exhausted"
        return None

    def _handoff(self, db, state, stage):
        # No inherited context. The contract is unmodified; status fields remain
        # attributed evidence. Red never gets the Implementer's report/handoff.
        parts = ["OWNER REQUEST (verbatim)", self._blob(db, state["request_ref"]).decode()]
        parts += ["CURRENT MATERIAL CONTEXT", canonical(state["context"]).decode()]
        if state["contract_ref"]:
            parts += ["TASK CONTRACT (verbatim serialized artifact)",
                      self._blob(db, state["contract_ref"]).decode()]
        if self._bounded_contract(state):
            if state.get("analysis_policy") == ADAPTIVE_ANALYSIS:
                author = None
                if state["analysis_route"] == "OVERSEER_CONSOLIDATED":
                    decision = json.loads(self._blob(db, state["analysis_decision_ref"]))
                    author = decision["coordinator"]
                elif "analyst" in state["sealed"]:
                    author = state["attempts"][state["sealed"]["analyst"]]
                parts += ["CONTRACT AUTHORSHIP (routing is not independent verification)",
                          canonical({"route": state["analysis_route"],
                                     "decision_ref": state.get("analysis_decision_ref"),
                                     "contract_ref": state["contract_ref"],
                                     "author": {k: author[k] for k in
                                                ("agent_id", "requested", "observations")}
                                               if author is not None else None}).decode()]
            parts += [state["protocol"], "REMEDIATION ROUTING (coordinator decisions, not proof of closure)",
                      canonical({"cycles_started": len(self._started_remediations(state)),
                                 "skips": state["remediation_skips"]}).decode()]
        if self._is_v3(state):
            parts += ["OVERSEER DISPOSITIONS AND AUTHORIZED FIX IDS",
                      canonical({"decisions": state["decisions"],
                                 "fix_ids": state["authorized_fix_ids"]}).decode()]
        allowed = None
        if stage == "red":
            allowed = {"baseline", "mutation_ledger", "verification_ledger", "primary_evidence"}
        for previous_stage, attempt_id in state["sealed"].items():
            previous = state["attempts"][attempt_id]
            for name, sha in previous["artifacts"].items():
                if name == "task_contract" or (allowed is not None and name not in allowed):
                    continue
                parts += [f"ATTRIBUTED EVIDENCE {previous_stage}/{name} sha256={sha}",
                          self._blob(db, sha).decode("utf-8", errors="strict")]
        for previous in state["attempts"].values():
            if "inspection_ref" in previous:
                parts += ["INTERRUPTION INSPECTION (not proof of repair)",
                          self._blob(db, previous["inspection_ref"]).decode()]
        parts += ["MODEL PROVENANCE (configuration is not execution evidence)",
                  canonical([{"stage": a["stage"], "status": a["status"],
                              "requested": a["requested"],
                              "observations": a["observations"],
                              "agent_id": a["agent_id"]} for a in state["attempts"].values()]).decode()]
        parts += ["PRINCIPLE", "Earlier conclusions remain claims; inspect primary evidence. "
                  + ("The existing Overseer performs final audit. No release is authorized."
                   if self._is_v3(state) else
                   "Only the Auditor owns the technical verdict. No release is authorized.")]
        result = "\n\n".join(parts)
        require(len(result.encode()) <= 1024 * 1024,
                "handoff requires explicit attachment transport; never silently truncate")
        return result

    def prepare(self, run_id, *, stage, operation_id, context, authority,
                write_intent=False, expected_revision=None):
        """Persist an intent BEFORE any external dispatch.

        Returned arguments are a proposal only. A live host must durably replicate
        the intent before sending it once. Reopening an intent is NOT permission
        to submit it again. This module cannot prove a provider never received it.
        """
        require(isinstance(operation_id, str) and 0 < len(operation_id) <= 200,
                "invalid caller idempotency key")
        require(type(write_intent) is bool, "invalid mutation intent")
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority, dispatch=True, stage=stage, write_intent=write_intent)
            signature = object_digest({"stage": stage, "context": context,
                                       "write_intent": write_intent, "authority": authority})
            for a in state["attempts"].values():
                if a["operation_id"] == operation_id:
                    require(a["prepare_signature"] == signature,
                            "idempotency key reused for a different request")
                    return self._envelope(a, replay=True)
            require(expected_revision is None or state["revision"] == expected_revision,
                    "stale coordinator revision")
            self._control_matches(state, context)
            require(not state.get("analysis_hold_ref"), "adaptive analysis requires re-contracting")
            require(stage == state["next_stage"] and stage in self._stage_roles(state), "stage order violation")
            require(state["active"] is None, "another stage owns the workspace")
            require(self.clock() >= state["not_before"], "retry backoff has not elapsed")
            require(not self._provenance_problem(state), "unresolved model provenance")
            count = sum(a["stage"] == stage for a in state["attempts"].values())
            contract = self._contract(db, state)
            exhausted = self._budget_problem(state, contract, count)
            require(exhausted is None, exhausted)
            if self._bounded_contract(state) and stage in REMEDIATORS:
                require(write_intent, "remediation requires current scoped write authority")
                if self._is_v3(state):
                    require(bool(state["authorized_fix_ids"]), "no Overseer-authorized fix IDs")
                # Skips never reserve an attempt; no other stage may open another cycle.
                started = self._started_remediations(state)
                require(stage in started or len(started) < contract["resource_budget"]["remediation_cycles"],
                        "remediation cycle budget exhausted")
            if stage != "analyst":
                require(contract is not None, "missing accepted task contract")
                for gate, spec in contract["owner_gates"].items():
                    if stage in spec["stages"]:
                        require(authority.get("gates", {}).get(gate) is True,
                                f"owner gate is not open: {gate}")
            roster = json.loads(self._blob(db, state["roster_ref"]))
            args = deepcopy(roster[STAGES[stage]])
            args["message"] += "\n\n" + self._handoff(db, state, stage)
            args["message"] += ("\n\nPROJECT MUTATION: authorized within the exact contract."
                                if write_intent else
                                "\n\nPROJECT MUTATION: prohibited for this attempt; read-only conduct.")
            attempt_id = object_digest({"run": run_id, "operation": operation_id})
            state["fence"] += 1
            a = {"attempt_id": attempt_id, "operation_id": operation_id,
                 "prepare_signature": signature, "stage": stage, "ordinal": count + 1,
                 "status": "DISPATCH_INTENT", "token": state["fence"],
                 "write_intent": write_intent, "context_before": deepcopy(context),
                 "requested": {"model": args["model"], "reasoning_effort": args["reasoning_effort"]},
                 "spawn_args": args, "agent_id": None, "receipts": [], "observations": [],
                 "artifacts": {}, "report_ref": None, "terminal_status": None,
                 "prepared_at": self.clock()}
            try:
                db.execute("INSERT INTO claims VALUES(?,?,?,?)",
                           (context["workspace_id"], run_id, attempt_id, a["token"]))
            except sqlite3.IntegrityError as exc:
                raise RecoveryError("workspace is owned by another run; no lease expiry") from exc
            state["attempts"][attempt_id] = a
            state["active"] = attempt_id
            state["budget"]["reserved"] += 1
            self._save(db, state, "DISPATCH_INTENT_RECORDED")
            return self._envelope(a, replay=False)

    @staticmethod
    def _envelope(attempt, replay):
        return {"attempt_id": attempt["attempt_id"], "request_id": attempt["attempt_id"],
                "fencing_token": attempt["token"], "replay": replay,
                "dispatch_permitted_by_this_prototype": False,
                "required_host_action": "reconcile_existing_intent" if replay else
                                        "persist_off_host_then_dispatch_once_if_authorized",
                "spawn_args": deepcopy(attempt["spawn_args"])}

    @staticmethod
    def _active(state, attempt_id, token):
        require(state["active"] == attempt_id, "stale or inactive attempt")
        a = state["attempts"][attempt_id]
        require(a["token"] == token, "stale fencing token")
        return a

    def _receipt(self, db, state, a, receipt, allowed_statuses):
        require(isinstance(receipt, dict), "missing primary host receipt")
        expected_source = "synthetic_host" if state["mode"] == "synthetic" else "runtime_host"
        require(receipt.get("source") == expected_source, "wrong receipt trust domain")
        if state["mode"] == "host":
            require(self.receipt_verifier is not None,
                    "live host receipt verifier is not installed; JSON labels are not authority")
            require(self.receipt_verifier(deepcopy(receipt), a["attempt_id"]) is True,
                    "live host receipt origin/binding was not verified")
        require(receipt.get("request_id") == a["attempt_id"], "receipt request identity mismatch")
        require(receipt.get("status") in allowed_statuses, "receipt is not a permitted host state")
        child = receipt.get("agent_id")
        if receipt["status"] != "not_started":
            require(isinstance(child, str) and child.strip(), "host child ID required")
            require(a["agent_id"] is None or child == a["agent_id"], "host child ID changed")
            a["agent_id"] = child
        else:
            require(a["agent_id"] is None and child is None,
                    "acknowledged child cannot be declared never started")
        sha = self._put(db, state, canonical(receipt))
        if sha not in a["receipts"]:
            a["receipts"].append(sha)
            allocation = receipt.get("allocation", {})
            kind = allocation.get("evidence_kind", "unavailable")
            observed = kind == ("synthetic_runtime" if state["mode"] == "synthetic" else
                                "runtime_metadata")
            a["observations"].append({
                "receipt_sha256": sha, "evidence_kind": kind,
                "observed_model": allocation.get("model") if observed else None,
                "observed_reasoning_effort": allocation.get("reasoning_effort") if observed else None,
                "synthetic": state["mode"] == "synthetic"})
        return sha

    def acknowledge(self, run_id, attempt_id, token, receipt, authority):
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            known = state["attempts"].get(attempt_id)
            if known and known["status"] in {"OUTPUT_CAPTURED", "SEALED"}:
                require(known["token"] == token and object_digest(receipt) in known["receipts"],
                        "late acknowledgement does not match recorded evidence")
                return {"already_recorded": True}
            a = self._active(state, attempt_id, token)
            require(a["status"] in {"DISPATCH_INTENT", "RUNNING"}, "ack after output capture")
            before = list(a["receipts"])
            self._receipt(db, state, a, receipt, {"running"})
            if before == a["receipts"] and a["status"] == "RUNNING":
                return
            a["status"] = "RUNNING"
            self._save(db, state, "HOST_ACKNOWLEDGED")

    def capture(self, run_id, attempt_id, token, *, receipt, report, artifacts,
                context_after, authority):
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            known = state["attempts"].get(attempt_id)
            if known and known["status"] == "SEALED":
                require(known["token"] == token and
                        known["report_ref"] == digest(report) and
                        known["artifacts"] == {k: digest(v) for k, v in artifacts.items()} and
                        known["completion_receipt"] == object_digest(receipt) and
                        known["context_after"] == context_after,
                        "conflicting callback for a sealed stage")
                return {"already_captured": True, "already_sealed": True}
            a = self._active(state, attempt_id, token)
            self._control_matches(state, context_after, allow_workspace_change=a["write_intent"])
            require(isinstance(artifacts, dict), "artifact map required")
            refs = {}
            for name, data in artifacts.items():
                require(re.fullmatch(r"[a-z][a-z0-9_]{0,63}", name) is not None,
                        "invalid artifact name")
                refs[name] = self._put(db, state, data)
            report_ref = self._put(db, state, report)
            receipt_ref = self._receipt(db, state, a, receipt, {"completed"})
            if a["status"] == "OUTPUT_CAPTURED":
                require(a["artifacts"] == refs and a["report_ref"] == report_ref and
                        a["context_after"] == context_after and a["completion_receipt"] == receipt_ref,
                        "conflicting duplicate completion")
                return
            require(a["status"] in {"DISPATCH_INTENT", "RUNNING"}, "invalid completion state")
            a.update(status="OUTPUT_CAPTURED", artifacts=refs, report_ref=report_ref,
                     context_after=deepcopy(context_after), terminal_status="completed",
                     completion_receipt=receipt_ref)
            self._save(db, state, "OUTPUT_CAPTURED")

    @staticmethod
    def _provenance_problem(state):
        for a in list(state["attempts"].values()) + state["coordinator_observations"]:
            for item in a["observations"]:
                model = item["observed_model"]
                effort = item["observed_reasoning_effort"]
                if (model is not None and model != a["requested"]["model"]) or (
                        effort is not None and effort != a["requested"]["reasoning_effort"]):
                    return True
        return False

    def record_coordinator(self, run_id, *, receipt, authority):
        """Preserve coordinator provenance; NOT a coordinator launch budget API."""
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            require(isinstance(receipt.get("request_id"), str) and receipt["request_id"],
                    "coordinator request ID required")
            requested = json.loads(self._blob(db, state["roster_ref"]))["aes-overseer"]
            a = {"attempt_id": receipt["request_id"], "agent_id": None, "receipts": [],
                 "observations": [], "requested": {"model": requested["model"],
                 "reasoning_effort": requested["reasoning_effort"]}}
            self._receipt(db, state, a, receipt, {"running", "completed", "cancelled", "failed"})
            state["coordinator_observations"].append(a)
            self._save(db, state, "COORDINATOR_PROVENANCE_RECORDED")

    def resolve_analysis(self, run_id, *, checks, contract, receipt, current_context,
                         authority, expected_revision, evidence=()):
        """Record the existing Overseer's read-only contract decision, not a child launch.

        A verified host receipt must bind the exact decision payload to its real
        coordinator request ID. Local synthetic evidence never proves live behavior.
        Any negative/unknown check routes to the separate Analyst, with no accepted
        contract. A malformed or contradictory packet fails atomically.
        """
        require(type(expected_revision) is int, "coordinator revision required")
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            self._control_matches(state, current_context)
            require(self._is_v3(state) and state.get("analysis_policy") == ADAPTIVE_ANALYSIS
                    and state["next_stage"] == "overseer_analysis" and state["active"] is None
                    and state["contract_ref"] is None and not state["attempts"],
                    "not awaiting adaptive Overseer analysis")
            require(state["revision"] == expected_revision, "stale coordinator revision")
            require(db.execute("SELECT 1 FROM claims WHERE workspace=?",
                               (current_context["workspace_id"],)).fetchone() is None,
                    "workspace ownership is uncertain or another run is active")
            require(not self._provenance_problem(state), "unresolved model provenance")
            require(isinstance(checks, dict) and set(checks) == ANALYSIS_CHECKS,
                    "complete eligibility checklist required")
            for raw in evidence:
                self._put(db, state, raw)
            for key, row in checks.items():
                require(isinstance(row, dict) and set(row) == {"status", "basis", "evidence_refs"}
                        and row["status"] in ("PASS", "FAIL", "UNKNOWN")
                        and isinstance(row["basis"], str) and row["basis"].strip()
                        and isinstance(row["evidence_refs"], list)
                        and all(isinstance(ref, str) and ref in state["evidence_refs"]
                                for ref in row["evidence_refs"])
                        and (row["status"] != "PASS" or row["evidence_refs"]),
                        "invalid or unsupported eligibility check: " + key)
            consolidated = all(row["status"] == "PASS" for row in checks.values())
            if consolidated:
                self._validate_contract(contract, v2=True, v3=True)
                require(contract["risk_class"] == "LOW" and
                        contract["assurance_pathway"] == "LIGHTWEIGHT" and
                        not contract["known_unknowns"], "contract contradicts consolidation eligibility")
                privacy = contract.get("privacy_boundary")
                require(isinstance(privacy, dict) and PRIVACY_FIELDS.issubset(privacy)
                        and all(isinstance(privacy[k], str) and privacy[k].strip()
                                for k in PRIVACY_FIELDS)
                        and privacy.get("unresolved_checks") == [],
                        "explicit resolved privacy boundary required")
                require(self._gates_open(contract, authority, "analyst"),
                        "analysis owner gate closed")
                exhausted = self._budget_problem(state, contract, 0)
                require(exhausted is None, exhausted)
            else:
                require(contract is None, "separate Analyst must author the accepted contract")
            require(isinstance(receipt, dict) and isinstance(receipt.get("request_id"), str)
                    and receipt["request_id"].strip(), "coordinator request ID required")
            binding = object_digest({"run_id": run_id, "revision": expected_revision,
                                     "request_ref": state["request_ref"],
                                     "context": current_context, "authority": authority,
                                     "checks": checks, "contract": contract})
            require(receipt.get("analysis_binding_sha256") == binding,
                    "coordinator receipt does not bind the analysis decision")
            requested = json.loads(self._blob(db, state["roster_ref"]))["aes-overseer"]
            observation = {"attempt_id": receipt["request_id"], "agent_id": None,
                           "receipts": [], "observations": [],
                           "requested": {"model": requested["model"],
                                         "reasoning_effort": requested["reasoning_effort"]}}
            receipt_ref = self._receipt(db, state, observation, receipt, {"running", "completed"})
            state["coordinator_observations"].append(observation)
            require(not self._provenance_problem(state), "unresolved model provenance")
            if state["require_allocation"]:
                require(any(o["observed_model"] is not None and
                            o["observed_reasoning_effort"] is not None
                            for o in observation["observations"]),
                        "mandatory runtime allocation is unknown")
            route = "OVERSEER_CONSOLIDATED" if consolidated else "SEPARATE_ANALYST"
            record = {"route": route, "checks": deepcopy(checks), "binding_sha256": binding,
                      "request_ref": state["request_ref"], "context": deepcopy(current_context),
                      "coordinator_receipt_ref": receipt_ref,
                      "coordinator": observation, "contract_ref": None}
            if consolidated:
                state["contract_ref"] = self._put(db, state, canonical(contract))
                record["contract_ref"] = state["contract_ref"]
                state["stage_skips"].append({"stage": "analyst", "status": "SKIPPED",
                                             "reason": "Read-only Analyst function performed by Overseer"})
            state["analysis_route"] = route
            state["analysis_decision_ref"] = self._put(db, state, canonical(record))
            state["next_stage"] = "implementer" if consolidated else "analyst"
            self._save(db, state, "ADAPTIVE_ANALYSIS_RECORDED")
            return {"route": route, "decision_ref": state["analysis_decision_ref"]}

    def hold_adaptive_analysis(self, run_id, *, reason, evidence, current_context,
                               authority, expected_revision):
        """Stop further dispatch on newly discovered disqualifying evidence.

        Reconcile an active child first; never release its claim here. No in-place
        re-contracting is supported; retain this journal and remaining limits.
        Context drift already blocks dispatch and requires no rewrite.
        """
        require(type(expected_revision) is int and isinstance(reason, str) and reason.strip(),
                "revision and escalation reason required")
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            self._control_matches(state, current_context)
            require(state.get("analysis_route") == "OVERSEER_CONSOLIDATED"
                    and state["next_stage"] is not None and state["active"] is None
                    and not state.get("analysis_hold_ref"), "not a holdable consolidated run")
            require(state["revision"] == expected_revision, "stale coordinator revision")
            refs = [self._put(db, state, raw) for raw in evidence]
            require(refs, "escalation requires evidence")
            state["analysis_hold_ref"] = self._put(db, state, canonical({
                "reason": reason, "evidence_refs": refs, "contract_ref": state["contract_ref"],
                "context": current_context, "reserved": state["budget"]["reserved"],
                "remediation_cycles_started": len(self._started_remediations(state))}))
            self._save(db, state, "ADAPTIVE_ANALYSIS_HELD")

    def _artifact_json(self, db, a, name):
        require(name in a["artifacts"], f"missing mandatory artifact: {name}")
        try:
            return json.loads(self._blob(db, a["artifacts"][name]))
        except (UnicodeError, ValueError) as exc:
            raise RecoveryError(f"invalid structured artifact: {name}") from exc

    @staticmethod
    def _validate_contract(contract, *, v2=False, v3=False):
        require(isinstance(contract, dict), "contract is not structured")
        for name in ("objective", "scope_boundary"):
            require(isinstance(contract.get(name), str) and contract[name].strip(),
                    f"missing contract {name}")
        for name, prefix in (("required", "R"), ("prohibited", "P"), ("invariants", "I"),
                             ("verification", "V")):
            group = contract.get(name)
            require(isinstance(group, dict) and bool(group), f"missing {name} IDs")
            for key, value in group.items():
                require(re.fullmatch(prefix + r"-[0-9]{3,}", key) is not None and bool(value),
                        "invalid or empty contract entry")
        require(contract.get("risk_class") in {"LOW", "MODERATE", "HIGH", "CRITICAL"},
                "missing contract risk class")
        require(isinstance(contract.get("known_unknowns"), list), "missing known unknowns")
        require(isinstance(contract.get("owner_gates"), dict), "missing owner gates")
        for key, value in contract["owner_gates"].items():
            require(re.fullmatch(r"G-[0-9]{3,}", key) is not None and
                    isinstance(value, dict) and isinstance(value.get("stages"), list) and
                    set(value["stages"]).issubset(set(V3_STAGES) | V3_COORDINATOR_STAGES if v3 else STAGES)
                    and value.get("condition"),
                    "invalid owner gate")

        if v2:
            allowed = {"LOW": {"LIGHTWEIGHT", "STANDARD", "ENHANCED"},
                       "MODERATE": {"STANDARD", "ENHANCED"},
                       "HIGH": {"ENHANCED"}, "CRITICAL": {"ENHANCED"}}
            pathway = contract.get("assurance_pathway")
            require(isinstance(pathway, str) and pathway in allowed[contract["risk_class"]],
                    "invalid risk-proportionate pathway")
            require(isinstance(contract.get("risk_rationale"), str) and contract["risk_rationale"].strip(),
                    "missing risk rationale")
            criteria = contract.get("completion_criteria")
            require(isinstance(criteria, dict) and criteria, "missing completion criteria")
            for key, spec in criteria.items():
                require(re.fullmatch(r"C-[0-9]{3,}", key) is not None and isinstance(spec, dict)
                        and isinstance(spec.get("condition"), str) and spec["condition"].strip()
                        and isinstance(spec.get("verification"), list) and spec["verification"]
                        and all(isinstance(x, str) and x in contract["verification"] for x in spec["verification"]),
                        "completion criteria must reference required verification")
            budget = contract.get("resource_budget")
            require(isinstance(budget, dict), "missing resource budget")
            for key, lower, upper in (("max_attempts", 1, 100), ("max_stage_attempts", 1, 5),
                                      ("elapsed_seconds", 1, 31_536_000), ("remediation_cycles", 0, 2)):
                require(type(budget.get(key)) is int and lower <= budget[key] <= upper,
                        f"invalid contract resource budget: {key}")
            require(isinstance(budget.get("compute_scope"), str) and budget["compute_scope"].strip(),
                    "missing compute scope")
            escalation = contract.get("escalation_conditions")
            require(isinstance(escalation, list) and escalation and
                    all(isinstance(x, str) and x.strip() for x in escalation),
                    "missing escalation conditions")

    def _verification(self, db, state, a, contract, ledger=None):
        ledger = self._artifact_json(db, a, "verification_ledger") if ledger is None else ledger
        require(isinstance(ledger, dict) and set(ledger) == set(contract["verification"]),
                "verification ledger must account for every mandatory obligation")
        for item in ledger.values():
            require(isinstance(item, dict) and item.get("status") in VERIFICATION and
                    isinstance(item.get("evidence"), list) and item.get("basis"),
                    "invalid verification status or basis")
            if item["status"] == "Verified within scope":
                require(bool(item["evidence"]), "verified claim lacks evidence")
            for sha in item["evidence"]:
                require(sha in state["evidence_refs"], "verification references unknown evidence")
                self._verify_blob(db, sha)
        return ledger

    def _add_findings(self, state, findings, contract):
        require(isinstance(findings, list), "findings must be an explicit list")
        for f in findings:
            require(isinstance(f, dict), "invalid finding")
            expected = f"EA-F{len(state['findings']) + 1:03d}"
            require(f.get("id") == expected, "finding IDs must be new and sequential")
            require(f.get("severity") in {"Critical", "High", "Moderate", "Low"} and
                    f.get("requirement") in contract["required"] and
                    f.get("invariant") in contract["invariants"] and
                    isinstance(f.get("blocking"), bool) and f.get("description") and
                    f.get("closure_evidence_required"), "incomplete finding")
            require(f.get("evidence_sha256") in state["evidence_refs"], "finding lacks evidence")
            if self._bounded_contract(state):
                require(type(f.get("repair_in_scope")) is bool, "finding lacks repair scope classification")
            if self._is_v3(state):
                try:
                    validate_finding(f)
                except ValueError as exc:
                    raise RecoveryError(str(exc)) from exc
                require(all(ref in state["evidence_refs"] for ref in f["evidence_refs"]),
                        "finding references unknown primary evidence")
            state["findings"][expected] = deepcopy(f)
            state["closures"][expected] = "STILL OPEN"

    def seal(self, run_id, attempt_id, token, *, current_context, authority):
        """Validate and seal the evidence envelope; never certify engineering."""
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            known = state["attempts"].get(attempt_id)
            if known and known["status"] == "SEALED":
                require(known["token"] == token and state["sealed"][known["stage"]] == attempt_id,
                        "sealed stage identity mismatch")
                return {"already_sealed": True, "fresh_context_verified": False}
            a = self._active(state, attempt_id, token)
            require(a["status"] == "OUTPUT_CAPTURED", "no completed output to verify")
            require(current_context == a["context_after"], "post-output workspace drift")
            require(REQUIRED[a["stage"]].issubset(a["artifacts"]), "mandatory packet is incomplete")
            if state["require_allocation"]:
                require(any(o["observed_model"] is not None and
                            o["observed_reasoning_effort"] is not None for o in a["observations"]),
                        "mandatory runtime allocation is unknown")
            stage = a["stage"]
            if state.get("analysis_policy") == ADAPTIVE_ANALYSIS:
                coordinator_ids = {o["agent_id"] for o in state["coordinator_observations"]}
                require(a["agent_id"] not in coordinator_ids,
                        "specialist cannot reuse the actual coordinator identity")
                if stage == "red" or stage.startswith("blue"):
                    require(all(other["agent_id"] != a["agent_id"]
                                for key, other in state["attempts"].items()
                                if key != attempt_id),
                            "reviewer must have a fresh independent child identity")
            contract = self._contract(db, state)
            if stage == "analyst":
                contract = self._artifact_json(db, a, "task_contract")
                self._validate_contract(contract, v2=self._bounded_contract(state), v3=self._is_v3(state))
                state["contract_ref"] = a["artifacts"]["task_contract"]
                next_stage = "implementer"
            else:
                require(contract is not None, "task contract missing")
                if stage in WRITERS:
                    ledger = self._artifact_json(db, a, "mutation_ledger")
                    require(ledger.get("before") == a["context_before"]["workspace_sha256"] and
                            ledger.get("after") == current_context["workspace_sha256"] and
                            isinstance(ledger.get("changes"), list) and
                            ledger.get("write_ownership") == "RELINQUISHED",
                            "writer state or ownership is unaccounted for")
                    require(b"WRITE OWNERSHIP: RELINQUISHED" in self._blob(db, a["report_ref"]),
                            "writer did not explicitly relinquish ownership in its report")
                    require(ledger.get("inspection_evidence_sha256") in state["evidence_refs"],
                            "writer lacks primary state-inspection evidence")
                    if not a["write_intent"]:
                        require(not ledger["changes"] and ledger["before"] == ledger["after"],
                                "read-only attempt changed protected state")
                    self._verification(db, state, a, contract)
                if stage == "implementer":
                    next_stage = "red"
                elif stage == "red":
                    self._add_findings(state, self._artifact_json(db, a, "findings_ledger"), contract)
                    if self._is_v3(state):
                        self._review_summary(db, state, a, contract)
                        state["latest_review"] = stage
                        next_stage = "adjudication"
                    else:
                        next_stage = (self._repair_candidate(state, contract, authority, after="red")
                                      or "blue_initial") if self._is_v2(state) else "remediator_1"
                elif stage.startswith("remediator"):
                    matrix = self._artifact_json(db, a, "resolution_matrix")
                    require(isinstance(matrix, dict) and set(matrix) ==
                            (set(state["authorized_fix_ids"]) if self._is_v3(state) else set(state["findings"])),
                            "resolution matrix must preserve every finding")
                    for finding_id, row in matrix.items():
                        require(row.get("disposition") in DISPOSITIONS and row.get("basis") and
                                isinstance(row.get("evidence"), list), "invalid disposition")
                        for sha in row["evidence"]:
                            require(sha in state["evidence_refs"], "unknown resolution evidence")
                        if row["disposition"] in {"INVALID FINDING", "REPAIRED"}:
                            require(bool(row["evidence"]), "disposition lacks closure evidence")
                        if row["disposition"] == "ACCEPTED RISK":
                            require(row.get("owner_authorization_ref") and
                                    row["owner_authorization_ref"] ==
                                    authority.get("accepted_risks", {}).get(finding_id),
                                    "accepted risk must identify an actual owner decision")
                    if not state["findings"]:
                        require(not ledger["changes"], "zero findings requires zero changes")
                        require(b"NO REMEDIATION REQUIRED" in self._blob(db, a["report_ref"]),
                                "zero findings needs explicit no-remediation report")
                    next_stage = "blue_" + stage[-1]
                elif stage.startswith("blue"):
                    blue = self._artifact_json(db, a, "blue_review")
                    require(isinstance(blue.get("closures"), dict) and
                            set(blue["closures"]) == set(state["findings"]),
                            "Blue must classify every existing finding")
                    for key, row in blue["closures"].items():
                        require(row.get("status") in CLOSURES and row.get("basis") and
                                row.get("evidence_sha256") in state["evidence_refs"],
                                "Blue classification lacks primary evidence")
                        state["closures"][key] = row["status"]
                    self._add_findings(state, blue.get("new_findings"), contract)
                    self._verification(db, state, a, contract)
                    unresolved = any(f["blocking"] and state["closures"][key] != "CLOSED"
                                     for key, f in state["findings"].items())
                    require(type(blue.get("further_repair_in_scope")) is bool,
                            "Blue scope/repair assessment missing")
                    can_repair = (authority["project_write"] and
                                  state["authority_ceiling"]["project_write"] and
                                  blue["further_repair_in_scope"])
                    if self._is_v3(state):
                        self._review_summary(db, state, a, contract)
                        state["latest_review"] = stage
                        state["authorized_fix_ids"] = []
                        next_stage = "adjudication"
                    elif self._is_v2(state):
                        repair = self._repair_candidate(state, contract, authority, after=stage,
                                                        blue_allows=blue["further_repair_in_scope"]) if unresolved else None
                        next_stage = repair or "auditor"
                    else:
                        next_stage = ("remediator_2" if stage == "blue_1" and unresolved and can_repair
                                      else "auditor")
                elif stage == "auditor":
                    if self._is_v2(state):
                        started = self._started_remediations(state)
                        require("red" in state["sealed"] and
                                bool(set(state["sealed"]) & {"blue_initial", "blue_1", "blue_2"}) and
                                all("blue_" + cycle[-1] in state["sealed"] for cycle in started),
                                "audit requires Red, independent Blue and post-repair review")
                    self._check_audit(db, state, a, contract)
                    next_stage = None
                else:
                    raise RecoveryError("unrecognized stage")
            a["status"] = "SEALED"
            a["sealed_at"] = self.clock()
            state["sealed"][stage] = attempt_id
            state["context"] = deepcopy(current_context)
            state["next_stage"] = next_stage
            state["active"] = None
            state["not_before"] = 0
            db.execute("DELETE FROM claims WHERE workspace=? AND run_id=? AND attempt_id=?",
                       (current_context["workspace_id"], run_id, attempt_id))
            self._save(db, state, "EVIDENCE_ENVELOPE_SEALED")

    def _check_audit(self, db, state, a, contract):
        audit = self._artifact_json(db, a, "audit_record")
        verdict = audit.get("verdict")
        require(verdict in VERDICTS, "invalid Auditor verdict")
        require(audit.get("owner_release") == "NOT GRANTED BY TECHNICAL AUDIT",
                "audit must keep owner release separate")
        obligations = self._verification(db, state, a, contract, audit.get("verification"))
        for group in ("required", "prohibited", "invariants"):
            statuses = audit.get(group)
            require(isinstance(statuses, dict) and set(statuses) == set(contract[group]),
                    "audit coverage is incomplete")
            for row in statuses.values():
                require(row.get("status") in {"SATISFIED", "VIOLATED", "UNKNOWN"} and
                        row.get("evidence_sha256") in state["evidence_refs"],
                        "audit requirement status lacks evidence")
        open_findings = [f for key, f in state["findings"].items()
                         if state["closures"][key] != "CLOSED" and not
                         (self._is_v3(state) and state["decisions"].get(key, {}).get("disposition") == "DISMISS")]
        if any(f["severity"] == "Critical" for f in open_findings):
            require(verdict == "HALT", "unresolved Critical finding requires HALT")
        if verdict.startswith("PASS"):
            if self._is_v3(state):
                require(state["review_complete"] and state["review_route"]["action"] != "INSUFFICIENT_EVIDENCE",
                        "PASS lacks a completed independent review")
                review = state["attempts"][state["sealed"][state["latest_review"]]]
                independent = self._verification(db, state, review, contract)
                require(all(v["status"] == "Verified within scope" for v in independent.values()),
                        "PASS lacks mandatory independent evidence")
                require(not open_findings or verdict == "PASS WITH RESIDUAL RISK",
                        "deferred findings require residual-risk reporting")
                require(not any(state["decisions"].get(f["id"], {}).get("disposition") in
                                {"FIX", "BLOCK", "INVESTIGATE"} for f in open_findings),
                        "PASS conflicts with unresolved adjudicated work")
            require(not any(f["blocking"] for f in open_findings),
                    "PASS conflicts with an unresolved blocker")
            require(all(v["status"] == "Verified within scope"
                        for v in obligations.values()), "PASS lacks mandatory evidence")
            require(all(v["status"] == "SATISFIED" for g in
                        ("required", "prohibited", "invariants")
                        for v in audit[g].values()), "PASS conflicts with audit coverage")
            require(not self._provenance_problem(state), "PASS hides model substitution")
        raw_verdicts = re.findall(rb"(?m)^FINAL VERDICT: ([^\r\n]+)\r?$",
                                 self._blob(db, a["report_ref"]))
        require(raw_verdicts == [verdict.encode()],
                "raw and structured Auditor verdicts are not unambiguous and equal")

    def _review_summary(self, db, state, attempt, contract):
        summary = self._artifact_json(db, attempt, "review_summary")
        require(isinstance(summary, dict) and summary.get("status") in
                {"COMPLETE", "BLOCKED", "INCONCLUSIVE"}, "explicit review completion status required")
        require(summary.get("workspace_sha256") == attempt["context_after"]["workspace_sha256"],
                "review does not cover the current artifact revision")
        refs = summary.get("evidence_refs")
        require(isinstance(refs, list) and refs and
                all(ref in state["evidence_refs"] for ref in refs), "review lacks primary evidence")
        self._verification(db, state, attempt, contract)
        return summary

    def adjudicate(self, run_id, *, decisions, decision_ref, current_context,
                   authority, expected_revision, evidence=()):
        """Record an existing Overseer's decision; reserve no agent or writer.

        Host integration must establish the coordinator and evidence origin.
        This journal validates structure and binding, not engineering truth.
        """
        require(isinstance(decision_ref, str) and decision_ref.strip(), "decision reference required")
        require(type(expected_revision) is int, "coordinator revision required")
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            self._control_matches(state, current_context)
            require(not state.get("analysis_hold_ref"), "adaptive analysis requires re-contracting")
            require(self._is_v3(state) and state["next_stage"] == "adjudication" and
                    state["active"] is None, "not awaiting Protocol 3 adjudication")
            require(state["revision"] == expected_revision, "stale coordinator revision")
            contract = self._contract(db, state)
            require(self._gates_open(contract, authority, "adjudication"), "adjudication owner gate closed")
            for raw in evidence:
                self._put(db, state, raw)
            review_stage = state["latest_review"]
            review = state["attempts"][state["sealed"][review_stage]]
            summary = self._review_summary(db, state, review, contract)
            findings = [f for key, f in state["findings"].items() if state["closures"][key] != "CLOSED"]
            cycles = self._started_remediations(state)
            next_cycle = next((n for n in REMEDIATORS if n not in state["sealed"]), None)
            authorized = bool(next_cycle and authority["project_write"] and
                              state["authority_ceiling"]["project_write"] and
                              self._gates_open(contract, authority, next_cycle))
            try:
                route = decide_review(review_complete=summary["status"] == "COMPLETE",
                                      findings=findings, decisions=decisions,
                                      cycles_started=len(cycles),
                                      cycle_limit=contract["resource_budget"]["remediation_cycles"],
                                      repair_authorized=authorized)
            except ValueError as exc:
                raise RecoveryError(str(exc)) from exc
            for row in decisions.values():
                require(all(ref in state["evidence_refs"] for ref in row["evidence_refs"]),
                        "decision references unknown evidence")
            state["decisions"].update(deepcopy(decisions))
            budget_problem = self._budget_problem(state, contract, 0)
            if route["action"] == "REMEDIATE" and budget_problem:
                route = {"action": "AUDIT", "fix_ids": [], "reason": budget_problem}
            record = {"decision_ref": decision_ref, "after": review_stage,
                      "workspace_sha256": current_context["workspace_sha256"],
                      "decisions": deepcopy(decisions), "route": route}
            state["decision_history"].append(self._put(db, state, canonical(record)))
            state["authorized_fix_ids"] = route["fix_ids"]
            state["review_complete"] = summary["status"] == "COMPLETE"
            state["review_route"] = route
            state["next_stage"] = next_cycle if route["action"] == "REMEDIATE" else "overseer_audit"
            if route["action"] != "REMEDIATE":
                state["remediation_skips"].append({"after": review_stage, "reason": route["reason"],
                                                  "open_findings": [f["id"] for f in findings]})
                if review_stage == "red" and state["review_complete"]:
                    state["stage_skips"].extend(
                        {"stage": stage, "status": "SKIPPED", "reason": route["reason"]}
                        for stage in ("remediator", "blue_initial"))
            self._save(db, state, "OVERSEER_ADJUDICATION_RECORDED")
            return deepcopy(route)

    def finalize_audit(self, run_id, *, report, audit_record, current_context,
                       authority, expected_revision, evidence=()):
        """Existing-Overseer closeout, with zero additional specialist dispatches."""
        require(type(expected_revision) is int, "coordinator revision required")
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            self._control_matches(state, current_context)
            require(not state.get("analysis_hold_ref"), "adaptive analysis requires re-contracting")
            require(self._is_v3(state) and state["next_stage"] == "overseer_audit" and
                    state["active"] is None, "not awaiting Overseer audit")
            require(state["revision"] == expected_revision, "stale coordinator revision")
            contract = self._contract(db, state)
            require(self._gates_open(contract, authority, "overseer_audit"), "audit owner gate closed")
            require("red" in state["sealed"] and
                    all("blue_" + cycle[-1] in state["sealed"]
                        for cycle in self._started_remediations(state)),
                    "audit requires Red and independent review after actual repair")
            for raw in evidence:
                self._put(db, state, raw)
            for field in ("scope", "mutation_accounting", "residual_risk", "evidence_gaps", "basis"):
                require(isinstance(audit_record.get(field), str) and audit_record[field].strip(),
                        "audit duty missing: " + field)
            require(audit_record.get("finding_dispositions") == state["decisions"],
                    "audit does not preserve finding dispositions")
            if state.get("analysis_policy") == ADAPTIVE_ANALYSIS:
                require(audit_record.get("analysis_route") == state["analysis_route"]
                        and audit_record.get("analysis_decision_ref") == state["analysis_decision_ref"],
                        "audit does not preserve analysis provenance")
            audit_ref = self._put(db, state, canonical(audit_record))
            report_ref = self._put(db, state, report)
            attempt = {"artifacts": {"audit_record": audit_ref}, "report_ref": report_ref}
            self._check_audit(db, state, attempt, contract)
            state.update(audit_ref=audit_ref, audit_report_ref=report_ref,
                         technical_verdict=audit_record["verdict"], next_stage=None)
            self._save(db, state, "OVERSEER_AUDIT_RECORDED")

    def reconcile_terminal(self, run_id, attempt_id, token, *, receipt,
                           current_context, inspection, authority):
        """Close an interrupted attempt ONLY with terminal host + inspection evidence.

        Partial writes are retained and become an attributed new baseline for a
        retry of the SAME stage. No reset, checkout, cleanup, or rollback occurs.
        """
        with self._connection(write=True) as db:
            state = self._load(db, run_id)
            self._authority(state, authority)
            a = self._active(state, attempt_id, token)
            require(a["status"] != "OUTPUT_CAPTURED",
                    "verify captured output or record its defect; do not silently discard it")
            self._control_matches(state, current_context, allow_workspace_change=a["write_intent"])
            self._receipt(db, state, a, receipt, {"cancelled", "failed", "not_started"})
            require(isinstance(inspection, dict) and
                    inspection.get("request_id") == attempt_id and
                    inspection.get("before") == a["context_before"]["workspace_sha256"] and
                    inspection.get("after") == current_context["workspace_sha256"] and
                    inspection.get("basis") and isinstance(inspection.get("changes"), list),
                    "terminal attempt requires explicit state inspection")
            if not a["write_intent"] or receipt["status"] == "not_started":
                require(inspection["before"] == inspection["after"] and not inspection["changes"],
                        "unexpected mutation requires investigation, not a retry")
            a["inspection_ref"] = self._put(db, state, canonical(inspection))
            a["status"] = "INTERRUPTED_RECONCILED"
            a["terminal_status"] = receipt["status"]
            a["context_after"] = deepcopy(current_context)
            state["context"] = deepcopy(current_context)
            state["active"] = None
            # Reservations are not refunded, even if the provider says not_started.
            state["not_before"] = self.clock() + min(
                state["budget"]["retry_delay"] * (2 ** (a["ordinal"] - 1)), 3600)
            db.execute("DELETE FROM claims WHERE workspace=? AND run_id=? AND attempt_id=?",
                       (current_context["workspace_id"], run_id, attempt_id))
            self._save(db, state, "INTERRUPTED_ATTEMPT_RECONCILED")

    def plan(self, run_id, *, current_context, authority):
        """Read-only recovery decision. No network, sleeping, dispatch, or mutation."""
        with self._connection() as db:
            state = self._load(db, run_id)
            result = {"run_id": run_id, "revision": state["revision"], "mode": state["mode"],
                      "sealed_stages": list(state["sealed"]),
                      "specialist_attempts_reserved": state["budget"]["reserved"],
                      "next_stage": state["next_stage"], "release_authorized": False,
                      "dispatch_permitted_by_this_prototype": False}
            if self._bounded_contract(state):
                result.update(protocol=state["protocol"],
                              remediation_cycles_started=len(self._started_remediations(state)),
                              remediation_skips=deepcopy(state["remediation_skips"]))
            if state.get("analysis_policy") == ADAPTIVE_ANALYSIS:
                result.update(analysis_policy=ADAPTIVE_ANALYSIS,
                              analysis_route=state["analysis_route"],
                              analysis_decision_ref=state.get("analysis_decision_ref"),
                              stage_skips=deepcopy(state["stage_skips"]))
            if db.execute("SELECT snapshot_only FROM meta").fetchone()[0]:
                return result | {"action": "QUARANTINED_SNAPSHOT"}
            try:
                self._control_matches(state, current_context,
                                      allow_workspace_change=bool(state["active"] and
                                      state["attempts"][state["active"]]["write_intent"]))
            except RecoveryError as exc:
                return result | {"action": "BLOCKED_INPUT_DRIFT", "reason": str(exc)}
            if self._provenance_problem(state):
                return result | {"action": "BLOCKED_PROVENANCE_MISMATCH"}
            if state["active"]:
                a = state["attempts"][state["active"]]
                if a["status"] == "OUTPUT_CAPTURED":
                    return result | {"action": "VERIFY_CAPTURED_OUTPUT", "attempt_id": a["attempt_id"]}
                if a["write_intent"]:
                    action = "RECONCILE_WRITER"
                elif a["status"] == "DISPATCH_INTENT":
                    action = "RECONCILE_UNKNOWN_LAUNCH"
                else:
                    action = "QUERY_EXISTING_CHILD"
                return result | {"action": action, "attempt_id": a["attempt_id"],
                                 "agent_id": a["agent_id"]}
            if state.get("analysis_hold_ref"):
                return result | {"action": "BLOCKED_ANALYSIS_ESCALATION",
                                 "analysis_hold_ref": state["analysis_hold_ref"]}
            if state["next_stage"] is None:
                return result | {"action": "COMPLETE_EVIDENCE_CHAIN_UNRELEASED"}
            try:
                self._authority(state, authority, dispatch=not (self._is_v3(state) and
                                state["next_stage"] in (V3_COORDINATOR_STAGES | {"overseer_analysis"})), stage=state["next_stage"],
                                write_intent=self._bounded_contract(state) and state["next_stage"] in REMEDIATORS)
                contract = self._contract(db, state)
                if contract:
                    for gate, spec in contract["owner_gates"].items():
                        if state["next_stage"] in spec["stages"]:
                            require(authority.get("gates", {}).get(gate) is True,
                                    f"owner gate is not open: {gate}")
            except RecoveryError as exc:
                blocked = result | {"action": "BLOCKED_PERMISSION", "reason": str(exc)}
                # A denied repair is not silently skipped. Expose the separate,
                # host-authorized transition only while independent runs remain allowed.
                try:
                    self._authority(state, authority, dispatch=True)
                except RecoveryError:
                    return blocked
                contract = self._contract(db, state)
                if contract is not None:
                    denial = self._undispatched_repair_denial(state, contract, authority)
                    if denial is not None:
                        blocked["undispatched_repair_skip_available"] = True
                        blocked["repair_denial"] = denial
                return blocked
            if state.get("analysis_policy") == ADAPTIVE_ANALYSIS and state["next_stage"] == "overseer_analysis":
                return result | {"action": "OVERSEER_ANALYSIS"}
            if self._is_v3(state) and state["next_stage"] in V3_COORDINATOR_STAGES:
                return result | {"action": "OVERSEER_ADJUDICATION" if state["next_stage"] == "adjudication"
                                 else "OVERSEER_AUDIT", "stage_skips": deepcopy(state["stage_skips"])}
            count = sum(a["stage"] == state["next_stage"] for a in state["attempts"].values())
            exhausted = self._budget_problem(state, contract, count)
            if exhausted:
                return result | {"action": "BLOCKED_BUDGET"}
            if self.clock() < state["not_before"]:
                return result | {"action": "WAIT_BACKOFF", "not_before": state["not_before"]}
            return result | {"action": "PREPARE_NEXT_STAGE"}

    def export_snapshot(self, destination, *, storage_authorized):
        """Consistent SQLite backup; exported controllers are quarantined."""
        require(storage_authorized is True, "snapshot export is not authorized")
        destination = Path(destination).absolute()
        require(not destination.exists(), "snapshot destination already exists")
        for p in (destination, *destination.parents):
            require(not p.is_symlink(), "snapshot symlinks are unsupported")
        with self._connection() as source:
            roots = json.loads(source.execute("SELECT protected_roots FROM meta").fetchone()[0])
            for root in roots:
                require(not destination.resolve().is_relative_to(Path(root)),
                        "snapshot must be outside the protected project")
            # Validate every run before making an inspectable recovery artifact.
            for row in source.execute("SELECT id FROM runs"):
                self._load(source, row["id"])
            fd, temporary = tempfile.mkstemp(prefix=".aes-snapshot-", dir=destination.parent)
            os.close(fd)
            try:
                with closing(sqlite3.connect(temporary)) as target, target:
                    source.backup(target)
                    target.execute("UPDATE meta SET snapshot_only=1")
                    target.commit()
                # Windows requires a writable handle to flush file buffers.
                with open(temporary, "r+b") as f:
                    os.fsync(f.fileno())
                # Atomic no-overwrite publication on the supported local filesystem.
                # The public artifact can never appear as a live controller.
                os.link(temporary, destination)
            finally:
                os.unlink(temporary)
        if os.name == "posix":
            directory_fd = os.open(destination.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        with destination.open("rb") as stream:
            sha, size = _stream_digest(stream)
        return {"schema": SCHEMA, "sha256": sha, "size_bytes": size,
                "snapshot_only": True, "remote_durability": "NOT ESTABLISHED"}
