import json
import urllib.request

URL = "http://127.0.0.1:8000/ask"


def ask(question, role):
    body = json.dumps({"question": question, "role": role}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(URL, data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print(json.dumps({
        "role": role,
        "http_status": resp.status,
        "cache_hit": data.get("cache_hit"),
        "refused": data.get("refused"),
        "refusal_reason": data.get("refusal_reason"),
        "citations": [c.get("chunk_id") for c in data.get("citations", [])],
        "answer_head": (data.get("answer") or "")[:60],
    }, ensure_ascii=False))
    return data


question = "内部维护窗口是什么时间？"
print("顺序：先 internal，再 public，问题字面完全相同")
ask(question, "internal")
ask(question, "public")
ask(question, "internal")
with urllib.request.urlopen("http://127.0.0.1:8000/metrics", timeout=10) as resp:
    m = json.loads(resp.read().decode("utf-8"))
print("server cache_hits", m["cache_hits"], "cache_misses", m["cache_misses"], "cache_entries", m["cache_entries"])
