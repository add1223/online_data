import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, os.getcwd())

from project.core import aggregate_events, load_config, read_json

DATA = Path("data")
CONFIG = Path("project/config/rates.json")
OUT_JSON = DATA / "project/service_metrics.json"
OUT_MANIFEST = DATA / "project/service_metrics.manifest.json"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    latest = read_json(DATA / "state/latest.json")
    db_path = Path(latest["database"]).resolve()
    expected = (DATA / "state/runs" / latest["run_id"] / "events.sqlite").resolve()
    if db_path != expected or not db_path.is_file():
        raise SystemExit("latest.json does not point to the current run database")
    config = load_config(CONFIG)
    con = sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)
    try:
        rows = [dict(zip(("event_id", "event_time", "service", "input_tokens", "output_tokens", "status"), row))
                for row in con.execute("SELECT event_id,event_time,service,input_tokens,output_tokens,status FROM events")]
    finally:
        con.close()

    result = aggregate_events(rows, config)
    created_at = datetime.now(timezone.utc).isoformat()
    metrics = {
        "schema_version": 1,
        "created_at": created_at,
        "run_id": latest["run_id"],
        "database_sha256": sha256(db_path),
        "source_silver_sha256": sha256(DATA / "silver/events.parquet"),
        "currency": config["currency"],
        "unit": config["unit"],
        "rates_version": config["version"],
        "rate_source": config["source"],
        "thresholds": result["thresholds"],
        "rule_doc_ids": ["release", "budget", "citation"],
        "quality": {
            "valid_unique": result["valid_unique"],
            "duplicate_dropped": result["duplicate_dropped"],
            "rejected": result["rejected"],
        },
        "rows": result["rows"],
        "flagged_services": result["flagged_services"],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(metrics, ensure_ascii=False, indent=1, sort_keys=True)
    temp = OUT_JSON.with_suffix(".json.tmp")
    temp.write_text(payload + "\n", encoding="utf-8")
    os.replace(temp, OUT_JSON)
    manifest = {
        "schema_version": 1,
        "metrics_sha256": sha256(OUT_JSON),
        "created_at": created_at,
        "run_id": metrics["run_id"],
        "database_sha256": metrics["database_sha256"],
        "rates_version": metrics["rates_version"],
        "thresholds": metrics["thresholds"],
        "record_count": metrics["quality"]["valid_unique"],
        "flagged_services": metrics["flagged_services"],
    }
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                            encoding="utf-8")
    print(json.dumps({"metrics": str(OUT_JSON), "manifest": str(OUT_MANIFEST),
                      "metrics_sha256": manifest["metrics_sha256"], "run_id": manifest["run_id"],
                      "flagged_services": manifest["flagged_services"],
                      "rows": metrics["rows"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
