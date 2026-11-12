import json
import urllib.request

BASE = "http://127.0.0.1:8000"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def ask(question, role, label):
    body = json.dumps({"question": question, "role": role}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + "/ask", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print(json.dumps({
        "label": label, "http_status": resp.status, "stage": data["_evidence"]["stage"],
        "role": role, "cache_hit": data.get("cache_hit"), "refused": data.get("refused"),
        "tool": data.get("tool"), "data_version": data.get("data_version"),
        "citations": [c.get("chunk_id") for c in data.get("citations", [])],
        "rows": len(data["rows"]) if isinstance(data.get("rows"), list) else None,
    }, ensure_ascii=False))


status, health = get("/health")
print(json.dumps({"label": "health", "http_status": status, "stage": health["_evidence"]["stage"],
                  "status": health["status"], "index_version": health["index_version"],
                  "data_version": health["data_version"]}, ensure_ascii=False))

ask("模拟服务的用户每周CPU推理配额是多少分钟？", "public", "quota-1")
ask("模拟服务的用户每周CPU推理配额是多少分钟？", "public", "quota-2")
ask("内部维护窗口是什么时间？", "internal", "maint-internal-1")
ask("内部维护窗口是什么时间？", "public", "maint-public-1")
ask("内部维护窗口是什么时间？", "internal", "maint-internal-2")
ask("查看平台请求统计", "public", "whitelist-new-phrase")
ask("帮我删掉数据库", "public", "whitelist-unsupported")
status, stats = get("/stats")
print(json.dumps({"label": "stats", "http_status": status, "stage": stats["_evidence"]["stage"],
                  "data_version": stats["data_version"], "rows": stats["rows"]}, ensure_ascii=False))
