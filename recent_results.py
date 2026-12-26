"""Private, bounded local history for completed analyses. Never owns source or export files."""
from contextlib import closing, contextmanager
import json
from pathlib import Path, PureWindowsPath
from secrets import token_bytes
import sqlite3
import time

from chord_edits import MAX_RESULT_BYTES, decode_result

RETENTION = 30 * 24 * 60 * 60
MAX_RESULTS = 4
STORAGE_ERRORS = (OSError, ValueError, TypeError, OverflowError, RecursionError, sqlite3.Error)


def _snapshot(result):
    """Keep only the analysis fields needed to reconstruct the local view."""
    data = {key: result[key] for key in (
        "schema", "analysis_kind", "app_version", "target_firmware", "model_guide", "device_id",
        "features", "raw_features", "reference_spectrum", "source_separation", "input_profile",
        "tone_match", "chord_voicing", "chord_corrections", "chord_chart_settings", "bar_lyrics"
    ) if key in result}
    source = result["source"]
    name = str(source.get("file_name", ""))
    name = "YouTube" if "://" in name else PureWindowsPath(name).name
    name = " ".join(name.split())[:240] or "Audio"
    data["source"] = {"file_name": name, "start_seconds": source.get("start_seconds", 0),
                      "duration_seconds": source["duration_seconds"]}
    data["recipes"] = [{k: recipe[k] for k in ("template_id", "match_percent")}
                       for recipe in result["recipes"]]
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    if len(payload) > MAX_RESULT_BYTES:
        raise ValueError("Analysis exceeds the saved result size limit")
    return name, payload


class RecentResults:
    """Share a four-entry list across restarts without extending the expiry on edit."""

    def __init__(self, data_root):
        self._revision = None
        self.path = Path(data_root) / "recent-analyses.sqlite3"

    @contextmanager
    def _transaction(self):
        if self.path.is_symlink():
            raise OSError("Invalid recent analysis database path")
        with closing(sqlite3.connect(self.path, timeout=0.25)) as db, db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS recent (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                revision BLOB NOT NULL, completed INTEGER NOT NULL, kind TEXT NOT NULL, name TEXT NOT NULL, payload BLOB NOT NULL
            )""")
            now = int(time.time())
            db.execute("DELETE FROM recent WHERE completed <= ?", (now - RETENTION,))
            yield db, now

    def remember(self, result):
        """Record one successful analysis and prune the oldest within the same commit."""
        name, payload = _snapshot(result)
        kind = result.get("analysis_kind", "tone")
        if kind not in ("tone", "chords"):
            raise ValueError("Unknown analysis type")
        revision = token_bytes(16)
        with self._transaction() as (db, now):
            key = db.execute("INSERT INTO recent(revision,completed,kind,name,payload) VALUES(?,?,?,?,?)",
                             (revision, now, kind, name, payload)).lastrowid
            db.execute("DELETE FROM recent WHERE id NOT IN (SELECT id FROM recent ORDER BY id DESC LIMIT ?)",
                       (MAX_RESULTS,))
        self._revision = revision
        return key

    def revise(self, key, result):
        """An expired or displaced entry stays gone, including in another running instance."""
        # Each application instance has one active view. Reject stale edits from other instances.
        revision = token_bytes(16)
        with self._transaction() as (db, _):
            row = db.execute("SELECT name FROM recent WHERE id=? AND revision=?", (key, self._revision)).fetchone()
            if row is None:
                return False
            source = {**result["source"], "file_name": row[0]}
            _, payload = _snapshot({**result, "source": source})
            db.execute("UPDATE recent SET revision=?,payload=? WHERE id=?", (revision, payload, key))
        self._revision = revision
        return True

    def entries(self):
        """List only short local metadata. Cleanup also runs at startup and while idle."""
        with self._transaction() as (db, _):
            return db.execute("SELECT id, completed, kind, substr(name,1,60) FROM recent ORDER BY id DESC LIMIT ?",
                              (MAX_RESULTS,)).fetchall()

    def reopen(self, key, language):
        """Restore using the same bounded validator as an explicit JSON import."""
        with self._transaction() as (db, _):
            row = db.execute("SELECT payload,revision FROM recent WHERE id=? AND length(payload)<=?",
                             (key, MAX_RESULT_BYTES)).fetchone()
        if row is None or not isinstance(row[0], bytes):
            raise ValueError("No recent analysis")
        result = decode_result(row[0], language)
        self._revision = row[1]
        return result
