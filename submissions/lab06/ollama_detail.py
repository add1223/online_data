import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.common import OUT, read_json

report = read_json(OUT / "lab06/evaluation_dev_ollama.json")
print("metrics:", {k: report[k] for k in ("recall_at_k", "answerable_accept_rate",
      "unanswerable_refusal_rate", "decision_accuracy", "citation_existence_rate", "keyword_coverage")})
for row in report["details"]:
    result = row["result"]
    infer = result.get("inference") or {}
    line = {
        "qid": row["qid"],
        "answerable": row["answerable"],
        "refused": result["refused"],
        "reason": result["refusal_reason"],
        "model": result.get("model_id"),
        "digest": (result.get("model_digest") or "")[:12],
        "prompt_tokens": infer.get("prompt_eval_count"),
        "out_tokens": infer.get("eval_count"),
        "elapsed_s": round(infer.get("elapsed_seconds", 0), 2),
        "kw": row["keyword_coverage"],
        "cites": len(result["citations"]),
    }
    print(json.dumps(line, ensure_ascii=False))

print("\n===== 全文 =====")
for qid in ("d01", "d11"):
    row = next(r for r in report["details"] if r["qid"] == qid)
    print(f"--- {qid} {row['question']}")
    print(row["result"]["answer"])
