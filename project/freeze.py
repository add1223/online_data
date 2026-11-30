import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, os.getcwd())

from coursekit.intelligence import load_index

FILES = [
    "project/core.py",
    "project/build_metrics.py",
    "project/evaluate_acceptance.py",
    "project/config/rates.json",
    "project/acceptance/dev.jsonl",
    "project/acceptance/test.jsonl",
    "coursekit/service.py",
    "coursekit/intelligence.py",
]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    index = load_index()
    record = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "index_version": index["index_version"],
        "data_version": index["source_sha256"],
        "generator": "extractive",
        "files": {name: sha256(name) for name in FILES},
        "note": "项目验收前冻结代码、配置与题集；test 只运行一次，之后修改标记为回归检查。",
    }
    out = Path("project/artifacts/freeze.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(record, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
