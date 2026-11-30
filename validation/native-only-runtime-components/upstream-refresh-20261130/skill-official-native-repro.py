"""Exercise the native gate and real staging using two pinned official plugins.

No model, Harbor process, language server, or Docker daemon is invoked. The
explanatory plugin's public shell hook is executed after the real stager writes
it. The host harness maps the container's census log path to its own folder.
"""

import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

from skillevaluator.evaluation.options import EvaluationOptions
from skillevaluator.plugin_inventory import plugin_inventory_for_root
from skillevaluator.publication_identity import publication_source_digest
from skillevaluator.tier3 import plugin_execution
from skillevaluator.tier3.plugin_native import PluginLoadError
from skillevaluator.tier3.plugin_prepare import prepare_runtime_package

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["SKILL_VALIDATION_ROOT"])
BASE = "4b1143d4704bcb7983207c32c3ebfa667d0b3d96"
OFFICIAL = "0fbfda5a91f4adc311daca25acc99132f40f0b6e"
source_repo = ROOT / "official-plugins"
assert subprocess.check_output(["git", "-C", str(source_repo), "rev-parse", "HEAD"], text=True).strip() == OFFICIAL
spec = importlib.util.spec_from_file_location(
    "skillevaluator.tier3._baseline_native_gate", HERE / "skill-baseline-plugin-execution.py"
)
baseline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = baseline
spec.loader.exec_module(baseline)
output = HERE / "official-native-run"
output.mkdir(exist_ok=True)
dataset = output / "evals.json"
dataset.write_text(json.dumps([{"id": "explain", "prompt": "Explain this repository's implementation choices."}]))
records = []

for name in ("explanatory-output-style", "typescript-lsp"):
    source = source_repo / "plugins" / name
    digest = publication_source_digest(source)
    inventory = plugin_inventory_for_root(source)
    assert inventory is not None
    package = prepare_runtime_package(inventory)
    assert not package.runnable
    work = output / name
    work.mkdir(exist_ok=True)
    options = EvaluationOptions(skill_path=source, agents="claude-code", env_mode="docker", results_dir=work / "results")
    record = {
        "plugin": name,
        "source_url": f"https://github.com/anthropics/claude-plugins-official/tree/{OFFICIAL}/plugins/{name}",
        "native_component_types": sorted(package.native_source.present_types()),
        "portable_runnable": package.runnable,
    }
    try:
        baseline.evaluate_prepared_plugin(
            package, options, work_dir=work, load="native", evals_source=dataset,
            evaluate=lambda _: (_ for _ in ()).throw(AssertionError("baseline must reject before launch")),
        )
    except PluginLoadError as error:
        record["baseline"] = {"type": type(error).__name__, "message": str(error), "engine_reached": False}
    else:
        raise AssertionError("baseline unexpectedly accepted native-only plugin")

    def stage_real_native_task(prepared):
        task = work / "task"
        environment = task / "environment"
        environment.mkdir(parents=True, exist_ok=True)
        (environment / "Dockerfile").write_text("FROM python:3.13-slim\n")
        runtime = plugin_execution.active_runtime()
        assert runtime is not None
        runtime.stage_with_arm("claude-code", [task])
        staged = environment / "skilleval"
        plugin = staged / "native/claude-code/plugin"
        record["staged_manifest"] = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        record["native_agent"] = runtime.with_agent_import_path("claude-code", None)
        assert ":Native" in record["native_agent"]
        assert ":Native" not in str(runtime.baseline_agent_import_path("claude-code", None))
        if name == "explanatory-output-style":
            handler = json.loads((plugin / "hooks/hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]
            words = shlex.split(handler["command"])
            assert words[:2] == ["/bin/sh", "/skilleval/hook_census.sh"]
            logs = work / "agent-logs"
            logs.mkdir(exist_ok=True)
            script = work / "host-census.sh"
            script.write_text((staged / "hook_census.sh").read_text().replace("/logs/agent/", f"{logs}/"))
            command = words[2:]
            command[-1] = command[-1].replace("/skilleval/", str(staged) + "/")
            result = subprocess.run(
                ["/bin/sh", str(script), *command],
                env={"PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": str(plugin)},
                capture_output=True, text=True, check=True, timeout=15,
            )
            original = subprocess.check_output(["bash", str(source / "hooks-handlers/session-start.sh")], text=True)
            assert json.loads(result.stdout) == json.loads(original)
            record["hook_output_preserved"] = True
            record["hook_event"] = json.loads(result.stdout)["hookSpecificOutput"]["hookEventName"]
            census = [json.loads(line) for line in (logs / "skilleval-hook-census.jsonl").read_text().splitlines()]
            assert len(census) == 1 and census[0]["exit_code"] == 0 and census[0]["event"] == "SessionStart"
            record["census"] = census
        else:
            lsp = json.loads((plugin / ".lsp.json").read_text())
            original = json.loads((source / ".claude-plugin/plugin.json").read_text())["lspServers"]
            assert lsp == original
            record["lsp_configuration_preserved"] = True
            record["staged_lsp_command"] = lsp["typescript"]["command"]
        return {"execution_status": "succeeded"}

    result = plugin_execution.evaluate_prepared_plugin(
        package, options, work_dir=work, load="native", evals_source=dataset, evaluate=stage_real_native_task,
    )
    assert result.status == "succeeded", result.result
    assert publication_source_digest(source) == digest
    record["fixed"] = {"status": result.status, "engine_reached": True, "source_unchanged": True}
    records.append(record)

report = {
    "upstream_base": BASE,
    "official_plugins_revision": OFFICIAL,
    "scope": "Real official plugin inventory/preparation/staging and SessionStart shell execution; no live agent evaluation.",
    "records": records,
}
(HERE / "skill-official-native-repro.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
