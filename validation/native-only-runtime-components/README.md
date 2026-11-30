# Native-only plugin component verification

Source: `a2eacd3f93e26ef017bf3acbfdbd43c6e77ae477`.
Baseline: `5333d8bd24c856536d3a58196d65b318403d917e`.

This directory preserves the existing verification session for the isolated
native-only admission fix. It is a separate verification branch; generated logs
are not part of the proposed source change.

## Official producer plugins

`verify_official_plugins.py` accepts a SkillEvaluator checkout, a checkout of
`anthropics/claude-plugins-official`, and a fresh output directory:

```sh
python verify_official_plugins.py /path/to/SkillEvaluator /path/to/claude-plugins-official /path/to/new-output
```

Use the SkillEvaluator development environment, Python 3.13, and official-plugin
revision `0fbfda5a91f4adc311daca25acc99132f40f0b6e`. The SkillEvaluator checkout
must contain the baseline commit in its Git object database. The runner reads
the baseline `plugin_execution.py` with `git show`; it does not modify the
checkout. It requires Bash for the actual public SessionStart hook.

The observed run used `explanatory-output-style` (hooks only) and `typescript-lsp`
(LSP only). Baseline admission raises `PluginLoadError` for both before staging.
The fixed implementation exercises actual inventory, preparation, native
staging, and baseline-agent selection. The original SessionStart shell hook
executes locally, its JSON output matches the original hook, and one successful
census event is recorded. The LSP configuration is preserved exactly. Both
plugin source digests remain unchanged. See `official-plugins-result.json`.

No live model evaluation, Harbor process, Docker daemon, or language-server
process was launched. The runner substitutes the evaluation callback with real
staging and local hook execution; it does not claim a model end-to-end run.

## Focused tests and repository gates

The session recorded **95 related tests passing** across these existing modules:

```sh
python -m pytest -q tests/tier3/test_plugin_prepare.py tests/tier3/test_plugin_execution.py tests/tier3/test_evaluate_bundle_native_offline.py tests/cli/test_tier3_evaluate_plugin.py
```

Both new native/auto hook-only CLI cases fail against the unchanged baseline.
Those CLI tests substitute Harbor launch/provider prerequisites and model
probes. They exercise both arms and the real report/census plumbing, without
calling a live model. The 95-test raw stdout was not separately saved; the
observed structured session result is retained in `summary.json`.

`make lint`, `make build`, changed-file formatting, `git diff --check`, and size
guard G1–G5 passed. The retained build log is `build.log`.

Full `make test` selected **46,617 tests** and was interrupted at **27%**, exit
130, after the secure-Docker module stopped producing output. Docker was not
installed. `full-suite-interrupted.log` is the captured partial output; it is
not a completed result. One local artifact-collection failure was independently
reproduced on the baseline. Other full-run failures were not all classified.
An initial reporting failure required the optional SOCKS transport dependency
in the test environment; after it was supplied, that reporting file passed all
seven tests. Both supporting logs are included.

**The full repository test suite is not reported as passing.**

## Packaging scope

The original reproduction was executed during the source-validation session.
This published runner only makes its checkout/output paths explicit and obtains
the same baseline module through Git. The repackaged runner was syntax-checked;
the test gates and real-plugin run were not repeated just to publish evidence.
No provenance or sandbox safety checks were disabled.
