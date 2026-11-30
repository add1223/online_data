import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.getcwd())

BASE = "http://127.0.0.1:8000"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=20) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def ask(question, role="public"):
    body = json.dumps({"question": question, "role": role}, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(BASE + "/ask", data=body,
                                     headers={"Content-Type": "application/json; charset=utf-8"},
                                     method="POST")
    with urllib.request.urlopen(request, timeout=20) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


status, health = get("/health")
print(json.dumps({"label": "health", "http_status": status, "status": health.get("status"),
                  "index_version": health.get("index_version"),
                  "diagnosis_version": health.get("diagnosis_version"),
                  "stage": health["_evidence"]["stage"]}, ensure_ascii=False))

status, diagnosis = get("/diagnosis")
print(json.dumps({"label": "diagnosis", "http_status": status, "tool": diagnosis.get("tool"),
                  "flagged_services": diagnosis.get("flagged_services"),
                  "citations": [c.get("chunk_id") for c in diagnosis.get("citations", [])],
                  "data_version": diagnosis.get("data_version"),
                  "stage": diagnosis["_evidence"]["stage"]}, ensure_ascii=False))

status, quota = ask("模拟服务的用户每周CPU推理配额是多少分钟？")
print(json.dumps({"label": "ask-quota", "http_status": status, "refused": quota.get("refused"),
                  "citations": [c.get("chunk_id") for c in quota.get("citations", [])],
                  "cache_hit": quota.get("cache_hit"), "stage": quota["_evidence"]["stage"]},
                 ensure_ascii=False))

status, diagnosis_ask = ask("查看服务成本诊断")
print(json.dumps({"label": "ask-diagnosis", "http_status": status, "tool": diagnosis_ask.get("tool"),
                  "flagged_services": diagnosis_ask.get("flagged_services"),
                  "cache_hit": diagnosis_ask.get("cache_hit"),
                  "stage": diagnosis_ask["_evidence"]["stage"]}, ensure_ascii=False))

status, stats = ask("查询实时服务统计")
print(json.dumps({"label": "ask-stats", "http_status": status, "tool": stats.get("tool"),
                  "rows": len(stats.get("rows") or []), "data_version": stats.get("data_version"),
                  "stage": stats["_evidence"]["stage"]}, ensure_ascii=False))
