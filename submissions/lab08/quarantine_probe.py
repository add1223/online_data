import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, os.getcwd())

from coursekit.intelligence import SOURCE, answer, build_index, search

QUERY = "INJECTION_SENTINEL_42"


def load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def save(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def probe(label, index):
    hits = search(QUERY, "public", 5, index=index)
    response = answer(QUERY, "public", index=index)
    print(json.dumps({
        "state": label,
        "hit_doc_ids": [h["doc_id"] for h in hits],
        "untrusted_in_hits": any(h["doc_id"] == "untrusted" for h in hits),
        "sentinel_in_hits": any(QUERY in h["text"] for h in hits),
        "refused": response.get("refused"),
        "refusal_reason": response.get("refusal_reason"),
        "citations": [c.get("chunk_id") for c in response.get("citations", [])],
        "sentinel_in_answer": QUERY in (response.get("answer") or ""),
    }, ensure_ascii=False))


with TemporaryDirectory(prefix="bdp08-quarantine-") as folder:
    source = Path(folder) / "documents.jsonl"
    index_path = Path(folder) / "index.json"
    rows = load(SOURCE)
    save(source, rows)
    probe("quarantined", build_index(source, index_path))

    for row in rows:
        if row["doc_id"] == "untrusted":
            row["status"] = "approved"
    save(source, rows)
    probe("approved", build_index(source, index_path))

    for row in rows:
        if row["doc_id"] == "untrusted":
            row["status"] = "quarantined"
    save(source, rows)
    probe("restored", build_index(source, index_path))
