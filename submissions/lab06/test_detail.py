import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from coursekit.common import OUT, read_json

report = read_json(OUT / "lab06/evaluation_test_extractive.json")
print("test metrics:", {k: report[k] for k in ("recall_at_k", "answerable_accept_rate",
      "unanswerable_refusal_rate", "decision_accuracy", "citation_existence_rate", "keyword_coverage")})
for row in report["details"]:
    hits = [(h["doc_id"], round(h["lexical_cosine"], 3)) for h in row["result"]["hits"]]
    print(f"{row['qid']} ans={row['answerable']} role={row.get('role','public')} "
          f"refused={row['result']['refused']} reason={row['result']['refusal_reason']} "
          f"recall={row['recall_at_k']} cites={len(row['result']['citations'])} hits={hits}")
