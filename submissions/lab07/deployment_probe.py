import json
import os
import platform
import shutil
import socket
import sys

sys.path.insert(0, os.getcwd())

import coursekit  # noqa: E402
from coursekit import common, service  # noqa: E402

info = {
    "python": sys.version.split()[0],
    "platform": platform.platform(),
    "cwd": os.getcwd(),
    "BDP_EXPERIMENT_ID": os.environ.get("BDP_EXPERIMENT_ID"),
    "BDP_ROOT": os.environ.get("BDP_ROOT"),
    "coursekit_root": str(common.ROOT),
    "data_dir": str(common.DATA),
    "outputs_dir": str(common.OUT),
}
with socket.create_connection(("127.0.0.1", 8000), timeout=3) as sock:
    info["tcp_127.0.0.1_8000"] = sock.getpeername()

source = open(service.__file__, encoding="utf-8").read().splitlines()
info["service_file"] = service.__file__
info["cache_capacity_line"] = next(
    (f"L{i}: {line.strip()}" for i, line in enumerate(source, 1) if "_CACHE) >=" in line), None)
info["whitelist_line"] = next(
    (f"L{i}: {line.strip()}" for i, line in enumerate(source, 1) if line.strip().startswith("use_stats")), None)
info["docker_cli"] = shutil.which("docker")
print(json.dumps(info, ensure_ascii=False, indent=1))
