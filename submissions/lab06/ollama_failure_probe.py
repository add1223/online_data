import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.intelligence import answer

row = answer("模拟服务的用户每周CPU推理配额是多少分钟？", generator="ollama")
print(json.dumps({
    "model": row.get("model_id"),
    "refused": row["refused"],
    "answer_head": row["answer"][:60],
    "eval_count": (row.get("inference") or {}).get("eval_count"),
}, ensure_ascii=False))
