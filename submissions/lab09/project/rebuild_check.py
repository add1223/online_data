import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
COPY = ["coursekit", "data", "project", "student.json", "requirements.txt"]
COMMANDS = [
    ["project/build_metrics.py"],
    ["project/verify_boundary.py"],
    ["project/benchmark_metrics.py"],
    ["project/evaluate_acceptance.py", "dev"],
]


def main():
    original = json.loads((ROOT / "data/project/service_metrics.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="bdp09-rebuild-") as folder:
        target = Path(folder)
        for name in COPY:
            source = ROOT / name
            destination = target / name
            if source.is_dir():
                shutil.copytree(source, destination,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "artifacts"))
            else:
                shutil.copy2(source, destination)
        latest_path = target / "data/state/latest.json"
        latest = json.loads(latest_path.read_text(encoding="utf-8"))
        latest["database"] = str((target / "data/state/runs" / latest["run_id"] / "events.sqlite").resolve())
        latest_path.write_text(json.dumps(latest, ensure_ascii=False, indent=1), encoding="utf-8")

        env = os.environ.copy()
        env.update(PYTHONUTF8="1", BDP_EXPERIMENT_ID="09")
        results = []
        for command in COMMANDS:
            process = subprocess.run([sys.executable, *command], cwd=target, env=env,
                                     capture_output=True, text=True, encoding="utf-8", errors="replace")
            results.append({"command": " ".join(command), "exit_code": process.returncode,
                            "stdout_tail": process.stdout[-300:], "stderr_tail": process.stderr[-300:]})
            if process.returncode != 0:
                break

        rebuilt_path = target / "data/project/service_metrics.json"
        rebuilt = json.loads(rebuilt_path.read_text(encoding="utf-8")) if rebuilt_path.is_file() else None
        rows_equal = rebuilt is not None and rebuilt["rows"] == original["rows"]
        flags_equal = rebuilt is not None and rebuilt["flagged_services"] == original["flagged_services"]
        rebuild_ok = all(row["exit_code"] == 0 for row in results) and rows_equal and flags_equal
        print(json.dumps({
            "temp_directory": str(target),
            "commands": results,
            "rows_equal_to_original": rows_equal,
            "flags_equal_to_original": flags_equal,
            "passed": rebuild_ok,
        }, ensure_ascii=False, indent=1))
        if not rebuild_ok:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
