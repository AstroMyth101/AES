"""Synthetic checks for large recovery inputs and journal integrity."""
from contextlib import closing
import hashlib
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch

from test_protocol3_journal import V3Harness
from aes_recovery import Journal, RecoveryError, snapshot_directory
from checkpoint_dispatch import bound_roster


class RecoveryStreaming(unittest.TestCase):
    def setUp(self):
        self.h = V3Harness()
        self.addCleanup(self.h.close)

    def test_multiblock_workspace_and_export_receipts(self):
        h = self.h
        data = bytes(range(256)) * 4096 + b"tail"
        (h.workspace / "large.bin").write_bytes(data)
        (h.workspace / "empty.bin").touch()
        run = h.journal.new_run(request="x" * len(data), context=h.current(),
                                authority=h.authority, roster=bound_roster(h.bundle))
        destination = h.root / "export.sqlite"
        with (patch.object(Path, "read_bytes", side_effect=AssertionError("whole file read")),
              patch.object(Journal, "_blob", side_effect=AssertionError("whole blob read"))):
            h.journal.read(run)
            entries = snapshot_directory(h.workspace)["entries"]
            receipt = h.journal.export_snapshot(destination, storage_authorized=True)
        hashes = {item["path"]: item["sha256"] for item in entries}
        self.assertEqual(hashes["large.bin"], hashlib.sha256(data).hexdigest())
        self.assertEqual(hashes["empty.bin"], hashlib.sha256(b"").hexdigest())
        self.assertEqual(receipt["size_bytes"], destination.stat().st_size)
        self.assertEqual(receipt["sha256"], hashlib.sha256(destination.read_bytes()).hexdigest())
        self.assertEqual(Journal(destination).read(run), h.journal.read(run))

    def test_incomplete_file_read_blocks_snapshot(self):
        (self.h.workspace / "partial.bin").write_bytes(b"example")
        with patch("aes_recovery._stream_digest", return_value=(hashlib.sha256(b"e").hexdigest(), 1)):
            with self.assertRaisesRegex(RecoveryError, "workspace changed"):
                snapshot_directory(self.h.workspace)

    def test_corrupt_final_byte_of_evidence_blocks_read_and_export(self):
        h = self.h
        data = b"x" * (1024 * 1024 + 1)
        run = h.journal.new_run(request=data.decode(), context=h.current(),
                                authority=h.authority, roster=bound_roster(h.bundle))
        sha = h.journal.read(run)["request_ref"]
        self.assertEqual(h.journal.evidence(sha), data)
        with closing(sqlite3.connect(h.journal.path)) as db, db:
            db.execute("DROP TRIGGER blobs_no_update")
            db.execute("UPDATE blobs SET data=? WHERE sha=?", (data[:-1] + b"y", sha))
        with self.assertRaisesRegex(RecoveryError, "corrupt evidence"):
            h.journal.read(run)
        destination = h.root / "export.sqlite"
        with self.assertRaisesRegex(RecoveryError, "corrupt evidence"):
            h.journal.export_snapshot(destination, storage_authorized=True)
        self.assertFalse(destination.exists())

    def test_middle_event_corruption_and_empty_history_are_rejected(self):
        h = self.h
        h.complete()
        with closing(sqlite3.connect(h.journal.path)) as db, db:
            db.execute("DROP TRIGGER events_no_update")
            db.execute("UPDATE events SET sha=? WHERE seq=2", ("0" * 64,))
        with self.assertRaisesRegex(RecoveryError, "event checksum mismatch"):
            h.journal.read(h.run_id)
        with closing(sqlite3.connect(h.journal.path)) as db, db:
            db.execute("DROP TRIGGER events_no_delete")
            db.execute("DELETE FROM events")
        with self.assertRaisesRegex(RecoveryError, "missing event history"):
            h.journal.read(h.run_id)
