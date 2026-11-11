import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.intelligence import evaluate

report = evaluate("dev", "extractive", threshold=0.13)
d = {row["qid"]: row for row in report["details"]}

for qid in ("d11", "d09", "d02"):
    row = d[qid]
    print(f"\n{qid} {row['question']}")
    print("  gold:", row["relevant_doc_ids"])
    print("  hits:", [(h["doc_id"], round(h["lexical_cosine"], 6)) for h in row["result"]["hits"]])
    print("  recall_at_k:", row["recall_at_k"], "keyword_coverage:", row["keyword_coverage"])
    print("  citations:", [c["chunk_id"] for c in row["result"]["citations"]])
    print("  answer_len:", len(row["result"]["answer"]))
    print("  answer:", row["result"]["answer"].replace("\n", " | ")[:200])

pos = [r for r in report["details"] if r["answerable"]]
neg = [r for r in report["details"] if not r["answerable"]]
print("\n--- 手算 ---")
print("可回答题 recall 分子合计:", sum(r["recall_at_k"] for r in pos), "/ 可回答题数", len(pos))
print("不可回答题拒答数:", sum(r["result"]["refused"] for r in neg), "/", len(neg))
print("全部判定正确数:", sum(r["decision_correct"] for r in report["details"]), "/", len(report["details"]))
