import json
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, os.getcwd())

from coursekit.pipeline import EVENT_FIELDS, apply_batch, unused_event_id

DATA = Path("data")


def main():
    latest = json.loads((DATA / "state/latest.json").read_text(encoding="utf-8"))
    db_path = Path(latest["database"])
    with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)) as original:
        before_rows = original.execute("SELECT count(*) FROM events").fetchone()[0]
        before_checkpoint = original.execute("SELECT id,offset FROM checkpoint").fetchall()
        offset = before_checkpoint[0][1]
        sample = dict(zip(EVENT_FIELDS, original.execute("SELECT * FROM events ORDER BY event_id LIMIT 1").fetchone()))
        with closing(sqlite3.connect(":memory:")) as probe:
            original.backup(probe)
            duplicate_inserted = apply_batch(probe, [sample], offset)
            duplicate_rows = probe.execute("SELECT count(*) FROM events").fetchone()[0]
            duplicate_checkpoint = probe.execute("SELECT id,offset FROM checkpoint").fetchall()

            ids = {row[0] for row in probe.execute("SELECT event_id FROM events")}
            fresh = {**sample, "event_id": unused_event_id("project-recovery", ids),
                     "event_time": "2026-11-30T00:00:00+00:00", "input_tokens": 1,
                     "output_tokens": 1, "latency_ms": 1, "status": "ok"}
            injected = False
            try:
                apply_batch(probe, [fresh], offset + 1, fail_before_commit=True)
            except RuntimeError as exc:
                injected = str(exc) == "INJECTED_FAILURE_BEFORE_COMMIT"
            failed_rows = probe.execute("SELECT count(*) FROM events").fetchone()[0]
            failed_checkpoint = probe.execute("SELECT id,offset FROM checkpoint").fetchall()
            failed_event = probe.execute("SELECT 1 FROM events WHERE event_id=?", (fresh["event_id"],)).fetchone()

            recovered_inserted = apply_batch(probe, [fresh], offset + 1)
            recovered_rows = probe.execute("SELECT count(*) FROM events").fetchone()[0]
            recovered_checkpoint = probe.execute("SELECT id,offset FROM checkpoint").fetchall()
            replay_inserted = apply_batch(probe, [fresh], offset + 1)

    result = {
        "run_id": latest["run_id"],
        "database": str(db_path),
        "rows_before": before_rows,
        "offset_before": offset,
        "duplicate_inserted": duplicate_inserted,
        "duplicate_rows": duplicate_rows,
        "duplicate_checkpoint": duplicate_checkpoint,
        "failure_injected": injected,
        "failed_rows": failed_rows,
        "failed_checkpoint": failed_checkpoint,
        "failed_event_committed": failed_event is not None,
        "recovered_inserted": recovered_inserted,
        "recovered_rows": recovered_rows,
        "recovered_checkpoint": recovered_checkpoint,
        "replay_inserted": replay_inserted,
        "all_checks_passed": (
            duplicate_inserted == 0 and duplicate_rows == before_rows
            and duplicate_checkpoint == before_checkpoint
            and injected and failed_rows == before_rows and failed_checkpoint == before_checkpoint
            and failed_event is None
            and recovered_inserted == 1 and recovered_rows == before_rows + 1
            and recovered_checkpoint == [(1, offset + 1)] and replay_inserted == 0
        ),
    }
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if not result["all_checks_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
