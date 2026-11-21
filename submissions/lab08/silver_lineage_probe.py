import json
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, os.getcwd())

from coursekit.common import DATA
from coursekit.governance import silver_lineage_check


def show(label, fn):
    try:
        result = fn()
        print(label, "PASS", json.dumps({k: result[k] for k in (
            "silver_sha256", "manifest_silver_sha256", "latest_source_sha256", "rows", "manifest_rows")},
            ensure_ascii=False))
    except Exception as exc:
        print(label, "EXPECTED_FAILURE", type(exc).__name__, str(exc))


with TemporaryDirectory(prefix="bdp08-silver-") as folder:
    temp = Path(folder)
    manifest = temp / "silver.json"
    parquet = temp / "events.parquet"
    latest = temp / "latest.json"
    shutil.copyfile(DATA / "manifests/silver.json", manifest)
    shutil.copyfile(DATA / "silver/events.parquet", parquet)
    shutil.copyfile(DATA / "state/latest.json", latest)

    print("=== 正例：三处一致 ===")
    show("positive", lambda: silver_lineage_check(manifest, parquet, latest))

    print("=== 负例一：Parquet 字节变化，manifest 未更新 ===")
    parquet.write_bytes(parquet.read_bytes() + b" ")
    show("parquet-tampered", lambda: silver_lineage_check(manifest, parquet, latest))

    print("=== 负例二：manifest 已更新但实验 04 未重跑 ===")
    shutil.copyfile(DATA / "silver/events.parquet", parquet)
    value = json.loads(latest.read_text(encoding="utf-8"))
    value["source_sha256"] = "0" * 64
    latest.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    show("latest-stale", lambda: silver_lineage_check(manifest, parquet, latest))

    print("=== 负例三：行数与 manifest 不一致 ===")
    shutil.copyfile(DATA / "state/latest.json", latest)
    value = json.loads(manifest.read_text(encoding="utf-8"))
    value["rows"] = 19999
    manifest.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    show("rows-mismatch", lambda: silver_lineage_check(manifest, parquet, latest))
