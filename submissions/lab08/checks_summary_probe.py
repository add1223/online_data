import json
import os
import sys

sys.path.insert(0, os.getcwd())

from coursekit.common import OUT, read_json

report = read_json(OUT / "lab08/release_checks.json")
names = ["permission_boundary", "injection_quarantine", "replay_and_rollback",
         "frozen_test_evaluation", "http_service_evidence", "silver_lineage"]
selected = [row for row in report["checks"] if row["name"] in names]
print(json.dumps({"passed_checks": report["passed_checks"], "total_checks": report["total_checks"],
                  "release_ready": report["release_ready"], "checks": selected},
                 ensure_ascii=False, indent=1))
