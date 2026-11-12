import json
import urllib.request

BASE = "http://127.0.0.1:8000"


def ask(question, label):
    body = json.dumps({"question": question, "role": "public"}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + "/ask", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    with urllib.request.urlopen(BASE + "/metrics", timeout=10) as resp:
        metrics = json.loads(resp.read().decode("utf-8"))
    print(json.dumps({
        "label": label, "http_status": resp.status, "stage": data["_evidence"]["stage"],
        "cache_hit": data.get("cache_hit"), "flags": data.get("tool"),
        "citations": [c.get("chunk_id") for c in data.get("citations", [])],
        "cache_entries": metrics["cache_entries"],
    }, ensure_ascii=False))


A = "上传资料前应删除哪些个人信息？"
B = "运行日志保留几天？"
C = "缓存键应包含哪些信息？"

print("容量=2，新进程、空缓存；顺序 A,B,A,C,A")
ask(A, "A1")
ask(B, "B1")
ask(A, "A2")
ask(C, "C2")
ask(A, "A3")
