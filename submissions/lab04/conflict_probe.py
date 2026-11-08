"""Demonstrate that the same event_id with different content is rejected."""
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

COURSE_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(COURSE_ROOT))

from coursekit.pipeline import apply_batch

schema = """CREATE TABLE events(event_id TEXT PRIMARY KEY, event_time TEXT NOT NULL,
service TEXT NOT NULL, model TEXT NOT NULL, input_tokens INTEGER NOT NULL,
output_tokens INTEGER NOT NULL, latency_ms INTEGER NOT NULL, status TEXT NOT NULL);
CREATE TABLE checkpoint(id INTEGER PRIMARY KEY CHECK(id=1), offset INTEGER NOT NULL);"""

row = json.loads((COURSE_ROOT / "data/raw/events.jsonl").read_text(encoding="utf-8").splitlines()[0])
row["event_id"] = "conflict-demo"

with tempfile.TemporaryDirectory(prefix="bdp-conflict-") as folder:
    con = sqlite3.connect(Path(folder) / "conflict.sqlite")
    con.executescript(schema)
    apply_batch(con, [row], 1)
    changed = {**row, "input_tokens": row["input_tokens"] + 1}
    try:
        apply_batch(con, [changed], 2)
        raise SystemExit("expected a conflict, but the batch was accepted")
    except ValueError as error:
        print("EXPECTED_CONFLICT", error)
    print("rows_after_conflict=", con.execute("SELECT COUNT(*) FROM events").fetchone()[0])
    print("offset_after_conflict=", con.execute("SELECT offset FROM checkpoint").fetchone()[0])
    con.close()
