"""Run the exact two focused selections retained with this verification record."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("checkout", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
checkout = args.checkout.resolve()
output = args.output.resolve()
output.mkdir(parents=True, exist_ok=False)
env = os.environ.copy()
env["PYTHONPATH"] = str(checkout / "src") + os.pathsep + env.get("PYTHONPATH", "")
selections = {
    "focused": [
        "tests/test_harbor_local_environment.py", "tests/test_harbor_local_mode.py", "-k",
        "shell_path or collects_local_convention or artifact_parent_paths or logical_artifact_paths or contained_exclusion_download or contained_filtered_download or transfer_source or traversal or symlink or link_or_reparse or local_stream_redacts",
    ],
    "real-exec": [
        "tests/test_harbor_local_mode.py::test_real_local_exec_redacts_merged_secrets_across_byte_and_line_boundaries",
        "tests/test_harbor_local_mode.py::test_large_dense_short_secret_has_the_same_completed_outcome_with_callback",
    ],
}
results = {}
for name, selection in selections.items():
    command = [sys.executable, "-m", "pytest", "-q", *selection, "--basetemp", str(output / (name + "-temp"))]
    with (output / (name + ".log")).open("w") as log:
        result = subprocess.run(command, cwd=checkout, env=env, stdout=log, stderr=subprocess.STDOUT)
    results[name] = {"command": command, "returncode": result.returncode}
    print((output / (name + ".log")).read_text())
(output / "commands.json").write_text(json.dumps(results, indent=2) + "\n")
raise SystemExit(any(result["returncode"] for result in results.values()))
