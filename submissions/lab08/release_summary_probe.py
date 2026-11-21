import json
import os
import sys

sys.path.insert(0, os.getcwd())

from coursekit.common import OUT, read_json

baseline = read_json("submissions/lab08/evidence/release_checks_baseline.json")
extended = read_json(OUT / "lab08/release_checks.json")


def compact(report):
    return {
        "release_ready": report["release_ready"],
        "passed_checks": report["passed_checks"],
        "total_checks": report["total_checks"],
        "checks": [{"name": row["name"], "passed": row["passed"]} for row in report["checks"]],
    }


print(json.dumps({
    "baseline_run": "a1f05881da6649199b62fe6e7008c7f5",
    "baseline": compact(baseline),
    "extended_run": "2870c3e4dfb24be3b5d5fb797a27de56",
    "extended": compact(extended),
    "silver_lineage": next(row["evidence"] for row in extended["checks"] if row["name"] == "silver_lineage"),
}, ensure_ascii=False, indent=1))
