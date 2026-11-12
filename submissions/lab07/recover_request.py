import json
import urllib.request

body = json.dumps({"question": "模拟服务的用户每周CPU推理配额是多少分钟？", "role": "public"}, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request("http://127.0.0.1:8000/ask", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
with urllib.request.urlopen(req, timeout=10) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    print("status", resp.status)
    print("refused", data.get("refused"), "cache_hit", data.get("cache_hit"))
    print("citations", [(c.get("doc_id"), c.get("span")) for c in data.get("citations", [])])
with urllib.request.urlopen("http://127.0.0.1:8000/metrics", timeout=10) as resp:
    metrics = json.loads(resp.read().decode("utf-8"))
print("server errors", metrics["errors"], "requests", metrics["requests"])
