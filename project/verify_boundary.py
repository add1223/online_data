import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())

from project.core import aggregate_events, load_config

EVENTS = Path("project/fixtures/boundary_events.jsonl")
EXPECTED = Path("project/fixtures/boundary_expected.json")
CONFIG = Path("project/config/rates.json")


def load_events(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def compare(actual, expected, path=""):
    problems = []
    if isinstance(expected, dict):
        for key, value in expected.items():
            if key not in actual:
                problems.append(f"{path}/{key}: missing")
            else:
                problems.extend(compare(actual[key], value, f"{path}/{key}"))
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            problems.append(f"{path}: length {len(actual)} != {len(expected)}")
        for index, value in enumerate(expected):
            problems.extend(compare(actual[index], value, f"{path}[{index}]"))
    elif isinstance(expected, float):
        if abs(actual - expected) > 1e-6:
            problems.append(f"{path}: {actual} != {expected}")
    elif actual != expected:
        problems.append(f"{path}: {actual!r} != {expected!r}")
    return problems


def main():
    actual = aggregate_events(load_events(EVENTS), load_config(CONFIG))
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    problems = compare(actual, expected)
    print(json.dumps({"passed": not problems, "valid_unique": actual["valid_unique"],
                      "duplicate_dropped": actual["duplicate_dropped"],
                      "rejected": actual["rejected"],
                      "flagged_services": actual["flagged_services"],
                      "problems": problems}, ensure_ascii=False, indent=1))
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
