import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.intelligence import answer, evaluate
from coursekit.common import OUT, write_json

cases = [
    ("单来源-d09", "缓存键应包含哪些信息？"),
    ("单来源-d02", "上传资料前应删除哪些个人信息？"),
    ("多来源-d11", "资料删除时应处理哪些副本，缓存如何更新？"),
]
rows = []
for label, question in cases:
    row = answer(question, role="public", generator="extractive")
    rows.append({"label": label, **row})
    print(json.dumps({
        "label": label,
        "refused": row["refused"],
        "n_citations": len(row["citations"]),
        "citations": [c["chunk_id"] for c in row["citations"]],
        "answer_len": len(row["answer"]),
        "answer": row["answer"].replace("\n", " | "),
    }, ensure_ascii=False))

write_json(OUT / "lab06" / "evidence_selection_cases.json", rows)

report = evaluate("dev", "extractive", threshold=0.13)
print(json.dumps({k: report[k] for k in ["recall_at_k", "answerable_accept_rate",
      "unanswerable_refusal_rate", "decision_accuracy", "citation_existence_rate",
      "keyword_coverage"]}, ensure_ascii=False))
write_json(OUT / "lab06" / "evaluation_dev_extractive_after.json", report["details"] and report)
