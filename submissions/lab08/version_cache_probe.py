import json
import os
import sys

sys.path.insert(0, os.getcwd())

from coursekit.common import OUT, read_json

report = read_json(OUT / "lab08/release_checks.json")
item = next(row for row in report["checks"] if row["name"] == "version_and_cache")
print(json.dumps(item, ensure_ascii=False, indent=1))
