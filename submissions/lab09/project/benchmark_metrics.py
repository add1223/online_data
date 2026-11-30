import json
import os
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from project.core import aggregate_events, load_config

PARQUET = Path("data/silver/events.parquet")
CONFIG = Path("project/config/rates.json")
OUT = Path("project/artifacts/benchmark.json")


def serial_metrics(table, config):
    return aggregate_events(table.to_pylist(), config)


def columnar_metrics(table):
    enriched = table.append_column("is_error", pc.cast(pc.equal(table["status"], "error"), pa.int64()))
    grouped = enriched.group_by("service").aggregate([
        ("event_id", "count"), ("input_tokens", "sum"),
        ("output_tokens", "sum"), ("is_error", "sum")])
    result = {}
    for row in grouped.to_pylist():
        service = row["service"]
        result[service] = {
            "requests": row["event_id_count"],
            "input_tokens": row["input_tokens_sum"],
            "output_tokens": row["output_tokens_sum"],
            "errors": row["is_error_sum"],
        }
    return result


def main():
    table = pq.read_table(PARQUET)
    config = load_config(CONFIG)
    serial_times, columnar_times = [], []
    serial = columnar = None
    for _ in range(3):
        start = time.perf_counter()
        serial = serial_metrics(table, config)
        serial_times.append(time.perf_counter() - start)
        start = time.perf_counter()
        columnar = columnar_metrics(table)
        columnar_times.append(time.perf_counter() - start)

    serial_rows = {row["service"]: {"requests": row["requests"], "input_tokens": row["input_tokens"],
                                    "output_tokens": row["output_tokens"], "errors": row["errors"]}
                   for row in serial["rows"]}
    equal = serial_rows == columnar
    result = {
        "rows": table.num_rows,
        "columns": ["event_id", "event_time", "service", "input_tokens", "output_tokens", "status"],
        "serial_median_seconds": round(statistics.median(serial_times), 6),
        "columnar_median_seconds": round(statistics.median(columnar_times), 6),
        "serial_runs": [round(value, 6) for value in serial_times],
        "columnar_runs": [round(value, 6) for value in columnar_times],
        "results_equal": equal,
        "serial": serial_rows,
        "columnar": columnar,
        "note": "同一 Parquet、同一列、同一进程；串行包含质量校验与逐行循环，列式使用 pyarrow group_by。",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if not equal:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
