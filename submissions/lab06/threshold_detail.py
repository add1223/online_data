import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.intelligence import evaluate

base = evaluate("dev", "extractive", threshold=0.13)
high = evaluate("dev", "extractive", threshold=0.40)
low = evaluate("dev", "extractive", threshold=0.05)

index = {row["qid"]: row for row in base["details"]}
for qid, row in index.items():
    top = row["result"]["hits"][0] if row["result"]["hits"] else None
    print(f"{qid} answerable={row['answerable']} top={top['doc_id'] if top else None} "
          f"score={top['lexical_cosine']:.6f} refused@0.13={row['result']['refused']}")

print("\n--- 判定发生变化的题 ---")
for qid in index:
    a = index[qid]["result"]["refused"]
    b = {r["qid"]: r for r in high["details"]}[qid]["result"]["refused"]
    c = {r["qid"]: r for r in low["details"]}[qid]["result"]["refused"]
    if a != b or a != c:
        top = index[qid]["result"]["hits"][0]
        print(f"{qid} score={top['lexical_cosine']:.6f} refused: 0.05={c} 0.13={a} 0.40={b} "
              f"question={index[qid]['question']}")
