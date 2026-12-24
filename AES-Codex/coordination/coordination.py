"""Opt-in AES event observations. Python 3.11+; no network or agent execution.

Events and imported recovery status are unverified inputs. This module never
modifies a recovery journal, advances a stage, authorizes work or runs a repair.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import time

SCHEMA = 1
APPLICATION_ID = 0x41455343
MAX_INPUT = 65536
MAX_PENDING = 1000
KINDS = {
    "ci_completed", "review_received", "deployment_completed", "agent_terminal",
    "tool_failed", "permission_denied", "restore_requested", "owner_decision",
}
REQUIRED = {"schema", "source", "delivery_id", "run_id", "kind",
            "source_identity", "occurred_at", "resource_ref"}
OPTIONAL = {"child_id", "attempt_id", "tool", "error_code", "provider_delivery_id"}
RECOVERY_ACTIONS = {
    "QUARANTINED_SNAPSHOT", "BLOCKED_INPUT_DRIFT", "BLOCKED_PROVENANCE_MISMATCH",
    "VERIFY_CAPTURED_OUTPUT", "RECONCILE_WRITER", "RECONCILE_UNKNOWN_LAUNCH",
    "QUERY_EXISTING_CHILD", "COMPLETE_EVIDENCE_CHAIN_UNRELEASED",
    "BLOCKED_PERMISSION", "BLOCKED_BUDGET", "WAIT_BACKOFF", "PREPARE_NEXT_STAGE",
    "OVERSEER_ANALYSIS", "BLOCKED_ANALYSIS_ESCALATION",
    "OVERSEER_ADJUDICATION", "OVERSEER_AUDIT",
}


class CoordinationError(ValueError):
    """Invalid or ambiguous observation; no execution is available."""


def require(condition, message):
    if not condition:
        raise CoordinationError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def _constant(value):
    raise CoordinationError("non-finite JSON number")


def read_json(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_INPUT + 1)
    require(len(raw) <= MAX_INPUT, "input exceeds 64 KiB")
    return json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)


def _text(value, name, maximum=256):
    require(isinstance(value, str) and 0 < len(value) <= maximum and
            value.strip() == value and not any(ord(c) < 32 for c in value),
            "invalid " + name)


def validate_event(event):
    require(isinstance(event, dict), "event must be an object")
    require(REQUIRED <= event.keys() <= REQUIRED | OPTIONAL,
            "event fields do not match schema; omit raw logs and credentials")
    require(type(event["schema"]) is int and event["schema"] == SCHEMA,
            "unsupported event schema")
    for key in REQUIRED - {"schema"} | (event.keys() & OPTIONAL):
        _text(event[key], key, 1024 if key == "resource_ref" else 256)
    require(event["kind"] in KINDS, "unsupported event kind")
    stamp = event["occurred_at"]
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})", stamp),
            "occurred_at must include a timezone")
    try:
        datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CoordinationError("invalid occurred_at") from exc
    if event["kind"] in {"tool_failed", "permission_denied"}:
        require({"tool", "error_code"} <= event.keys(),
                "failure observations require tool and error_code")
    if event["kind"] == "agent_terminal":
        require({"child_id", "attempt_id"} <= event.keys(),
                "terminal hints require child_id and attempt_id")
    require(len(canonical(event).encode()) <= MAX_INPUT, "event too large")


class Inbox:
    def __init__(self, path, clock=time.time):
        supplied = Path(path).expanduser()
        require(not supplied.is_symlink(), "store must not be a symlink")
        self.path = supplied.resolve()
        self.clock = clock

    def _now(self):
        now = self.clock()
        require(type(now) in {float, int} and math.isfinite(now), "invalid clock")
        return now

    @staticmethod
    def _decode(row):
        require(hashlib.sha256(row["body"].encode()).hexdigest() == row["sha256"],
                "observation checksum mismatch")
        event = json.loads(row["body"], object_pairs_hook=_pairs,
                           parse_constant=_constant)
        validate_event(event)
        require(all(event.get(key) == row[key] for key in
                    ("source", "delivery_id", "run_id", "kind", "source_identity",
                     "tool", "error_code")), "observation index mismatch")
        require(type(row["received_at"]) in {float, int} and
                math.isfinite(row["received_at"]), "invalid receipt time")
        return event

    @classmethod
    def create(cls, path, *, project_root, clock=time.time):
        store = cls(path, clock)
        root = Path(project_root).expanduser().resolve(strict=True)
        require(root.is_dir(), "project root must be a directory")
        require(not store.path.is_relative_to(root),
                "observation store must be outside the project")
        require(store.path.parent.is_dir(), "store parent must already exist")
        fd = os.open(store.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
        try:
            with sqlite3.connect(store.path) as db:
                db.execute("PRAGMA journal_mode=DELETE")
                db.execute("PRAGMA synchronous=FULL")
                db.execute(f"PRAGMA application_id={APPLICATION_ID}")
                db.execute(f"PRAGMA user_version={SCHEMA}")
                db.executescript("""
                    CREATE TABLE metadata(project_root TEXT NOT NULL);
                    CREATE TABLE observations(
                        id INTEGER PRIMARY KEY, source TEXT NOT NULL,
                        delivery_id TEXT NOT NULL, run_id TEXT NOT NULL,
                        kind TEXT NOT NULL, source_identity TEXT NOT NULL,
                        tool TEXT, error_code TEXT, received_at REAL NOT NULL,
                        body TEXT NOT NULL, sha256 TEXT NOT NULL,
                        UNIQUE(source, delivery_id));
                    CREATE INDEX by_run ON observations(run_id, id);
                    CREATE INDEX by_received ON observations(received_at);
                    CREATE TABLE handled(
                        observation_id INTEGER PRIMARY KEY REFERENCES observations(id),
                        observation_ref TEXT NOT NULL, recorded_at REAL NOT NULL);
                    CREATE TRIGGER observations_no_update BEFORE UPDATE ON observations
                        BEGIN SELECT RAISE(ABORT,'observations are immutable'); END;
                    CREATE TRIGGER observations_no_delete BEFORE DELETE ON observations
                        BEGIN SELECT RAISE(ABORT,'observations are immutable'); END;
                    CREATE TRIGGER handled_no_update BEFORE UPDATE ON handled
                        BEGIN SELECT RAISE(ABORT,'handling records are immutable'); END;
                    CREATE TRIGGER handled_no_delete BEFORE DELETE ON handled
                        BEGIN SELECT RAISE(ABORT,'handling records are immutable'); END;
                """)
                db.execute("INSERT INTO metadata VALUES(?)", (str(root),))
            return store
        except BaseException:
            store.path.unlink(missing_ok=True)
            raise

    @contextmanager
    def _connection(self, write=False):
        require(self.path.is_file(), "observation store is missing")
        require(not self.path.is_symlink(), "store must not be a symlink")
        mode = "rw" if write else "ro"
        db = sqlite3.connect(self.path.as_uri() + "?mode=" + mode,
                             uri=True, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            require(db.execute("PRAGMA application_id").fetchone()[0] == APPLICATION_ID,
                    "not an AES observation store")
            require(db.execute("PRAGMA user_version").fetchone()[0] == SCHEMA,
                    "unsupported observation store schema")
            roots = db.execute("SELECT project_root FROM metadata").fetchall()
            require(len(roots) == 1, "invalid project binding")
            require(not self.path.is_relative_to(Path(roots[0][0]).resolve()),
                    "observation store moved inside protected project")
            db.execute("PRAGMA foreign_keys=ON")
            if write:
                db.execute("BEGIN IMMEDIATE")
            else:
                db.execute("PRAGMA query_only=ON")
                db.execute("BEGIN")
            yield db
            if write:
                db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def ingest(self, event):
        validate_event(event)
        body = canonical(event)
        sha = hashlib.sha256(body.encode()).hexdigest()
        now = self._now()
        with self._connection(write=True) as db:
            old = db.execute("SELECT id,body,sha256 FROM observations WHERE source=? AND delivery_id=?",
                             (event["source"], event["delivery_id"])).fetchone()
            if old:
                require(old["body"] == body and old["sha256"] == sha,
                        "delivery identity collision; original observation retained")
                return {"event_id": old["id"], "inserted": False,
                        "source_verified": False}
            cursor = db.execute("""INSERT INTO observations(
                source,delivery_id,run_id,kind,source_identity,tool,error_code,
                received_at,body,sha256) VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (event["source"], event["delivery_id"], event["run_id"], event["kind"],
                 event["source_identity"], event.get("tool"), event.get("error_code"),
                 now, body, sha))
            return {"event_id": cursor.lastrowid, "inserted": True,
                    "source_verified": False}

    def mark_handled(self, event_id, observation_ref):
        require(type(event_id) is int and event_id > 0, "invalid event_id")
        _text(observation_ref, "observation_ref", 1024)
        now = self._now()
        with self._connection(write=True) as db:
            require(db.execute("SELECT 1 FROM observations WHERE id=?", (event_id,)).fetchone(),
                    "unknown event_id")
            old = db.execute("SELECT observation_ref FROM handled WHERE observation_id=?",
                             (event_id,)).fetchone()
            if old:
                require(old[0] == observation_ref, "conflicting handling record")
                return {"event_id": event_id, "recorded": False}
            db.execute("INSERT INTO handled VALUES(?,?,?)",
                       (event_id, observation_ref, now))
            return {"event_id": event_id, "recorded": True}

    def pending(self, run_id):
        _text(run_id, "run_id")
        with self._connection() as db:
            rows = db.execute("""SELECT o.* FROM observations o
                LEFT JOIN handled h ON h.observation_id=o.id
                WHERE o.run_id=? AND h.observation_id IS NULL
                ORDER BY o.id LIMIT ?""", (run_id, MAX_PENDING + 1)).fetchall()
            events = []
            for row in rows[:MAX_PENDING]:
                event = self._decode(row)
                events.append({"event_id": row["id"], "event": event})
            return {"events": events, "truncated": len(rows) > MAX_PENDING}

    def summary(self, *, run_id=None, window_seconds=604800, min_events=3, min_runs=2):
        require(type(window_seconds) is int and 1 <= window_seconds <= 31536000,
                "window must be 1 second to 365 days")
        require(type(min_events) is int and 2 <= min_events <= 100000 and
                type(min_runs) is int and 1 <= min_runs <= 100000, "invalid triage thresholds")
        if run_id is not None:
            _text(run_id, "run_id")
        now = self._now()
        where = "o.received_at>=? AND o.received_at<=?" + (" AND o.run_id=?" if run_id else "")
        args = [now - window_seconds, now] + ([run_id] if run_id else [])
        with self._connection() as db:
            # Stream validation in the same read transaction as aggregation.
            # This bounds memory, not the work required for a large time window.
            for row in db.execute(f"SELECT o.* FROM observations o WHERE {where}", args):
                self._decode(row)
            counts = db.execute(f"SELECT kind,COUNT(*) n FROM observations o WHERE {where} GROUP BY kind",
                                args).fetchall()
            pending = db.execute(f"""SELECT COUNT(*) FROM observations o
                LEFT JOIN handled h ON h.observation_id=o.id
                WHERE {where} AND h.observation_id IS NULL""", args).fetchone()[0]
            candidates = db.execute(f"""SELECT source,kind,tool,error_code,COUNT(*) events,
                COUNT(DISTINCT run_id) runs FROM observations o WHERE {where}
                AND kind IN ('tool_failed','permission_denied')
                GROUP BY source,kind,tool,error_code
                HAVING COUNT(*)>=? AND COUNT(DISTINCT run_id)>=?
                ORDER BY events DESC,source,kind,tool,error_code LIMIT 21""",
                args + [min_events, min_runs]).fetchall()
            return {"schema": SCHEMA, "scope_run": run_id,
                    "window_seconds": window_seconds, "window_basis": "local receipt time",
                    "unique_event_counts": {r["kind"]: r["n"] for r in counts},
                    "unhandled_events": pending, "event_source_verified": False,
                    "repair_candidates": [dict(r) | {"status": "NEEDS_TRIAGE",
                        "repair_authorized": False} for r in candidates[:20]],
                    "repair_candidates_truncated": len(candidates) > 20,
                    "observed_tokens": None, "observed_cost": None,
                    "observed_stage_duration_seconds": None,
                    "usage_basis": "not supplied by this observation adapter"}


def advise(inbox, *, run_id, recovery_status, source_identity):
    """Project a supplied status; even a syntactically valid status is not trusted."""
    _text(run_id, "run_id")
    _text(source_identity, "source_identity")
    status = recovery_status
    require(isinstance(status, dict) and status.get("run_id") == run_id,
            "recovery status run mismatch")
    require(type(status.get("revision")) is int and status["revision"] >= 0,
            "invalid recovery revision")
    require(status.get("action") in RECOVERY_ACTIONS, "unknown recovery action")
    require(status.get("mode") in {"synthetic", "host"}, "missing recovery evidence mode")
    require(status.get("dispatch_permitted_by_this_prototype") is False and
            status.get("release_authorized") is False, "unexpected recovery authority flags")
    pending = inbox.pending(run_id)
    relevant, stale, mismatched_child = [], [], []
    for item in pending["events"]:
        event, event_id = item["event"], item["event_id"]
        if event["source_identity"] != source_identity:
            stale.append(event_id)
        elif event["kind"] == "agent_terminal" and (
                event["child_id"] != status.get("agent_id") or
                event["attempt_id"] != status.get("attempt_id")):
            mismatched_child.append(event_id)
        else:
            relevant.append(event_id)
    action = status["action"]
    if action.startswith("BLOCKED_") or action == "QUARANTINED_SNAPSHOT":
        next_action = "KEEP_BLOCKED"
    elif action in {"RECONCILE_WRITER", "RECONCILE_UNKNOWN_LAUNCH", "QUERY_EXISTING_CHILD"}:
        next_action = action
    elif action == "WAIT_BACKOFF":
        next_action = "WAIT_FOR_RECOVERY_BACKOFF"
    elif action == "VERIFY_CAPTURED_OUTPUT":
        next_action = "REVIEW_CAPTURED_EVIDENCE"
    elif action == "COMPLETE_EVIDENCE_CHAIN_UNRELEASED":
        next_action = "REPORT_COMPLETE_UNRELEASED"
    else:
        next_action = "REFRESH_STATUS_BEFORE_OVERSEER_REVIEW"
    return {"schema": SCHEMA, "run_id": run_id, "revision": status["revision"],
            "recovery_evidence_mode": status["mode"],
            "recovery_action": action, "advisory_action": next_action,
            "agent_id": status.get("agent_id"), "attempt_id": status.get("attempt_id"),
            "not_before": status.get("not_before"),
            "matching_hint_ids": relevant, "stale_source_hint_ids": stale,
            "mismatched_child_hint_ids": mismatched_child,
            "backlog_truncated": pending["truncated"],
            "must_refresh_current_host_status": True,
            "status_origin_and_freshness_verified": False,
            "event_source_verified": False, "dispatch_authorized": False,
            "project_write_authorized": False, "release_authorized": False,
            "note": "Hints never establish completion, permissions, model identity or writer release."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="create a separate private observation store")
    init.add_argument("--store", required=True)
    init.add_argument("--project", required=True)
    ingest = sub.add_parser("ingest", help="record one unverified event hint")
    ingest.add_argument("--store", required=True)
    ingest.add_argument("--event", required=True)
    plan = sub.add_parser("plan", help="read-only advisory projection; never dispatches")
    plan.add_argument("--store", required=True)
    plan.add_argument("--run", required=True)
    plan.add_argument("--status", required=True)
    plan.add_argument("--source-identity", required=True)
    handled = sub.add_parser("handled", help="record handling; does not acknowledge a real agent")
    handled.add_argument("--store", required=True)
    handled.add_argument("--event-id", type=int, required=True)
    handled.add_argument("--observation-ref", required=True)
    summary = sub.add_parser("summary", help="read-only counts and unapproved triage candidates")
    summary.add_argument("--store", required=True)
    summary.add_argument("--run")
    summary.add_argument("--window-seconds", type=int, default=604800)
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            Inbox.create(args.store, project_root=args.project)
            result = {"created": True, "schema": SCHEMA, "live_dispatch_available": False}
        else:
            inbox = Inbox(args.store)
            if args.command == "ingest":
                result = inbox.ingest(read_json(args.event))
            elif args.command == "handled":
                result = inbox.mark_handled(args.event_id, args.observation_ref)
            elif args.command == "summary":
                result = inbox.summary(run_id=args.run, window_seconds=args.window_seconds)
            else:
                result = advise(inbox, run_id=args.run,
                                recovery_status=read_json(args.status),
                                source_identity=args.source_identity)
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
        return 0
    except (CoordinationError, OSError, sqlite3.Error, ValueError, TypeError) as exc:
        print("AES coordination: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
