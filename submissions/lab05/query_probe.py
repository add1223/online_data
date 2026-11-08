"""Two self-designed queries and their source chunks for lab05."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from coursekit.intelligence import search

queries = [
    ("A-原词", "资料上传前要删除哪些个人信息？"),
    ("B-近义", "每个账号一周能用多少算力时间？"),
    ("C-无证据", "火星明天适合开会吗？"),
]

for name, question in queries:
    print(f"[{name}] {question}")
    hits = search(question, role="public", k=5, method="tfidf")
    for hit in hits:
        print(f"  {hit['doc_id']:12s} score={hit['score']:.6f} "
              f"chunk={hit['chunk_id']} start={hit['start']} end={hit['end']}")
        print(f"    text={hit['text'][:50]}")
