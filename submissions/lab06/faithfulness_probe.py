import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.intelligence import answer

for qid, question in (("d10", "引用编号存在能否证明回答正确？"),
                      ("d11", "资料删除时应处理哪些副本，缓存如何更新？"),
                      ("d09", "缓存键应包含哪些信息？")):
    row = answer(question, role="public", generator="extractive")
    print("=" * 60)
    print(qid, question, "| citations:", [c["chunk_id"] for c in row["citations"]],
          "| citation_exists:", row.get("citation_exists"))
    for h in row["hits"][:3]:
        print(f"  [{h['chunk_id']}] score={h['lexical_cosine']:.6f}")
        print("   ", h["text"])
