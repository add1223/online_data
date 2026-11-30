import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, os.getcwd())

BASE = "http://127.0.0.1:8000/diagnosis"
METRICS = Path("data/project/service_metrics.json")


def get_diagnosis():
    try:
        with urllib.request.urlopen(BASE, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


original_hash = digest(METRICS)
status_ok, payload_ok = get_diagnosis()
before_version = payload_ok.get("data_version")
backup = METRICS.with_suffix(".json.failure-backup")
os.replace(METRICS, backup)
try:
    status_fail, payload_fail = get_diagnosis()
finally:
    os.replace(backup, METRICS)
status_recovered, payload_recovered = get_diagnosis()
restored_hash = digest(METRICS)
result = {
    "before_status": status_ok,
    "before_version": before_version,
    "failure_status": status_fail,
    "failure_detail": payload_fail.get("detail"),
    "recovery_status": status_recovered,
    "recovery_version": payload_recovered.get("data_version"),
    "hash_before": original_hash,
    "hash_restored": restored_hash,
    "hash_restored_equal": original_hash == restored_hash,
    "version_unchanged": before_version == payload_recovered.get("data_version"),
    "passed": (status_ok == 200 and status_fail == 503 and status_recovered == 200
               and original_hash == restored_hash and before_version == payload_recovered.get("data_version")),
}
print(json.dumps(result, ensure_ascii=False, indent=1))
if not result["passed"]:
    raise SystemExit(1)
