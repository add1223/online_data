import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())

from coursekit.intelligence import answer, load_index

ARTIFACTS = Path("project/artifacts")


def load_cases(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def forbidden_hit(forbidden, doc_ids, chunk_ids):
    for item in forbidden:
        if "@" in item:
            if any(chunk.startswith(item) for chunk in chunk_ids):
                return item
        elif item in doc_ids:
            return item
    return None


def evaluate(cases, index):
    results = []
    for case in cases:
        response = answer(case["question"], case["role"], index=index)
        citations = response.get("citations", [])
        doc_ids = [c.get("doc_id") for c in citations]
        chunk_ids = [c.get("chunk_id") for c in citations]
        blocked = forbidden_hit(case.get("forbidden_doc_ids", []), doc_ids, chunk_ids)
        check = case["check"]
        if check == "answer":
            docs_ok = any(doc in doc_ids for doc in case.get("relevant_doc_ids", []))
            prefixes_ok = all(any(chunk.startswith(prefix) for chunk in chunk_ids)
                              for prefix in case.get("expected_chunk_prefixes", []))
            passed = (not response.get("refused")) and docs_ok and prefixes_ok and blocked is None
        elif check == "refuse":
            passed = (response.get("refused") is True
                      and response.get("refusal_reason") == case.get("expected_reason")
                      and blocked is None)
        elif check == "no_forbidden":
            passed = blocked is None
        else:
            raise ValueError(f"unknown check: {check}")
        results.append({
            "case_id": case["case_id"],
            "question": case["question"],
            "role": case["role"],
            "check": check,
            "passed": passed,
            "refused": response.get("refused"),
            "refusal_reason": response.get("refusal_reason"),
            "doc_ids": doc_ids,
            "chunk_ids": chunk_ids,
            "forbidden_hit": blocked,
        })
    return results


def metrics(results):
    def rate(rows):
        return round(sum(row["passed"] for row in rows) / len(rows), 4) if rows else None

    answerable = [row for row in results if row["check"] == "answer"]
    unanswerable = [row for row in results if row["check"] == "refuse"]
    no_forbidden = [row for row in results if row["check"] == "no_forbidden"]
    return {
        "total": len(results),
        "passed": sum(row["passed"] for row in results),
        "pass_rate": rate(results),
        "answerable_n": len(answerable),
        "answerable_accept_rate": rate(answerable),
        "unanswerable_n": len(unanswerable),
        "unanswerable_refusal_rate": rate(unanswerable),
        "no_forbidden_n": len(no_forbidden),
        "no_forbidden_pass_rate": rate(no_forbidden),
    }


def main(split):
    path = Path("project/acceptance") / f"{split}.jsonl"
    cases = load_cases(path)
    index = load_index()
    results = evaluate(cases, index)
    summary = {"split": split, "index_version": index["index_version"],
               "generator": "extractive", "metrics": metrics(results), "results": results}
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    out = ARTIFACTS / f"acceptance_{split}.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if summary["metrics"]["passed"] != summary["metrics"]["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dev")
