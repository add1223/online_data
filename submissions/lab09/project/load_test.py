import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, os.getcwd())

import numpy as np

BASE = "http://127.0.0.1:8000"
OUT = Path("project/artifacts/load_test.json")
QUESTIONS = {
    "quota": "模拟服务的用户每周CPU推理配额是多少分钟？",
    "stats": "查询实时服务统计",
    "diagnosis": "查看服务成本诊断",
}
SEQUENCE = (["quota", "stats", "diagnosis"] * 6) + ["quota", "quota"]


def request(kind):
    body = json.dumps({"question": QUESTIONS[kind], "role": "public"}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + "/ask", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"},
                                 method="POST")
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            code = resp.status
    except urllib.error.HTTPError as exc:
        payload = json.loads(exc.read().decode("utf-8"))
        code = exc.code
    return code, (time.perf_counter() - start) * 1000, payload


def metrics():
    with urllib.request.urlopen(BASE + "/metrics", timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


before = metrics()
details = []
wall_start = time.perf_counter()
for number, kind in enumerate(SEQUENCE, 1):
    code, latency, payload = request(kind)
    details.append({"request_no": number, "kind": kind, "status": code,
                    "latency_ms": round(latency, 3),
                    "cache_hit": payload.get("cache_hit"),
                    "tool": payload.get("tool")})
wall = time.perf_counter() - wall_start
after = metrics()
latencies = [row["latency_ms"] for row in details]
errors = sum(1 for row in details if row["status"] != 200)
result = {
    "requests": len(details),
    "concurrency": 1,
    "errors": errors,
    "error_rate": round(errors / len(details), 4),
    "wall_seconds": round(wall, 4),
    "throughput_requests_per_second": round(len(details) / wall, 2),
    "p50_ms": round(float(np.percentile(latencies, 50)), 3),
    "p95_ms": round(float(np.percentile(latencies, 95)), 3),
    "cache_hits": sum(1 for row in details if row["cache_hit"]),
    "cache_hit_rate": round(sum(1 for row in details if row["cache_hit"]) / len(details), 4),
    "server_metrics_before": {k: before[k] for k in ("requests", "errors", "cache_hits", "cache_misses", "cache_entries")},
    "server_metrics_after": {k: after[k] for k in ("requests", "errors", "cache_hits", "cache_misses", "cache_entries")},
    "details": details,
    "scope": "本机串行、单进程、20条；不是最大并发容量；p95只描述本组样本。",
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=1))
if errors:
    raise SystemExit(1)
