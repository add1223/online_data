import json
import urllib.error
import urllib.request

body = json.dumps({"question": "学生配额是多少？", "role": "administrator"}, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request("http://127.0.0.1:8000/ask", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        print("status", resp.status)
        print(resp.read().decode("utf-8")[:400])
except urllib.error.HTTPError as exc:
    print("status", exc.code)
    print(exc.read().decode("utf-8")[:400])

with urllib.request.urlopen("http://127.0.0.1:8000/metrics", timeout=10) as resp:
    data = json.loads(resp.read().decode("utf-8"))
print("server errors", data["errors"], "requests", data["requests"])
