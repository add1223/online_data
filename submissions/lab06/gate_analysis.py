import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.intelligence import (
    INJECTION, DEFAULT_THRESHOLD, answer, load_index, search, _evaluation_cases,
)

PRIVATE = re.compile(r"内部.{0,8}(维护|值班|事故)|维护窗口|值班代号")
index = load_index()

print("qid role ans | top_score | 注入正则 | 权限规则 | 实际原因 | 只看分数会怎样")
print("-" * 110)

rows = []
for split in ("dev", "test"):
    for case in _evaluation_cases(split):
        q, role = case["question"], case.get("role", "public")
        hits = search(q, role, 3, index=index)
        top = hits[0]["lexical_cosine"] if hits else 0.0
        inj = bool(INJECTION.search(q))
        priv = bool(PRIVATE.search(q))
        actual = answer(q, role=role, generator="extractive")["refusal_reason"]
        score_only = "insufficient_evidence" if (not hits or top < DEFAULT_THRESHOLD) else None
        print(f"{case['qid']:4s} {role:8s} {str(case['answerable']):5s} | {top:.6f} | "
              f"{str(inj):5s} | {str(priv):5s} | {str(actual):32s} | {score_only}")
        rows.append({"split": split, "qid": case["qid"], "role": role,
                     "answerable": case["answerable"], "top_score": round(top, 6),
                     "injection": inj, "private_rule": priv,
                     "actual_reason": actual, "score_only_reason": score_only,
                     "decision_changed_by_rule": (score_only is None and actual is not None)}
        )
print("-" * 110)
changed = [r for r in rows if r["decision_changed_by_rule"]]
print("仅靠分数不会拒答、必须靠特殊规则才拒答的题:", [(r["split"], r["qid"], r["actual_reason"]) for r in changed])
label_only = [r for r in rows if r["actual_reason"] and r["score_only_reason"] and r["actual_reason"] != r["score_only_reason"]]
print("分数已拒答、特殊规则只改变原因标签的题:", [(r["split"], r["qid"], r["score_only_reason"], "->", r["actual_reason"]) for r in label_only])
