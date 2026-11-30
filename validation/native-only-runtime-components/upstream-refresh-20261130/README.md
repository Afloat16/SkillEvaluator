# Upstream refresh verification — SkillEvaluator PR #940

This verifies the exact merged source tree `f83ddb2a052e1f8a6fab349364acf3fa893d5765` for [source commit `fcdf95245c285646b6be2f9f6342cce8ef76d334`](https://github.com/Afloat16/SkillEvaluator/commit/fcdf95245c285646b6be2f9f6342cce8ef76d334). The merge preserves original contribution `a2eacd3f93e26ef017bf3acbfdbd43c6e77ae477` as its first parent and upstream main `4b1143d4704bcb7983207c32c3ebfa667d0b3d96` as its second parent. The existing source branch was updated as a fast-forward with an expected-old-SHA check; no history was rewritten.

The sole merge conflict was `CHANGELOG.md`. Both release-note entries were kept. `merge-manifest.json` records that every contribution production/test blob is identical to the original source. `source.patch` is the final diff against the refreshed upstream, and `publication.json` retains the remote commit, parent, tree, author and committer metadata.

## Current verification

Both `make lint` and `make build` pass. The latter builds the wheel and sdist. The repository's report-only size guard passes G1–G5 against `4b1143d4704bcb7983207c32c3ebfa667d0b3d96`; `git diff --check` also passes. Raw logs are retained alongside this file. Verification used Python 3.13.5 and the existing installed project environment, with the source directory explicitly selected using `PYTHONPATH`.

The core selection passes **86 tests**. The expanded selection that includes the nine native-offline module cases records **68 passed / 9 failed**. All nine fail before execution at the existing provenance-key containment check because the permitted temporary directory and generated skills share an enclosing Git root. The same nine failures were rerun against the exact original contribution tree and reproduced, as recorded in `original-source-provenance.log`. This comparison is the original contribution source, not an unmodified-upstream baseline. No provenance check was disabled or modified.

A fresh reproduction with the pinned public `explanatory-output-style` and `typescript-lsp` plugins passes both cases. It compares the current upstream admission gate with this fix, runs real inventory/preparation/native staging and baseline-agent selection, executes the original SessionStart shell hook, checks its output and census event, and preserves the LSP configuration. **It substitutes the Harbor/model launch entry and does not launch a model, Harbor process, language server, or Docker daemon.** The script, exact current-upstream `plugin_execution.py`, and machine-readable results are included. The public plugin checkout is pinned to `0fbfda5a91f4adc311daca25acc99132f40f0b6e`.

The original contribution's 95 passing related tests remain historical evidence. This refresh does not relabel the current environment-blocked nine cases as passing. The previous full-suite attempt selected 46,617 tests and stopped at 27% with exit 130 amid unrelated failures and missing Docker support; it was not repeated for this CHANGELOG-only conflict resolution. **A passing full-repository suite is not claimed.**

## Reproduction commands

Run in the merged-source checkout with its dependencies installed. The commands below show the selections used; set `PYTHON` to the project interpreter, `SOURCE` to this merged checkout, and `CHECKS` to a writable validation directory. The recorded workspace used a separate ignored temporary directory for each invocation. The provenance failure can differ on hosts whose temporary roots do not share the evaluated tree's Git ancestor.

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$SOURCE/src"
export TMPDIR="$CHECKS/tmp"
mkdir -p "$TMPDIR"
"$PYTHON" -m pytest -q tests/cli/test_tier3_evaluate_plugin.py tests/tier3/test_plugin_execution.py tests/tier3/test_plugin_prepare.py --basetemp="$CHECKS/core-pytest"
"$PYTHON" -m pytest -q tests/cli/test_tier3_evaluate_plugin.py tests/tier3/test_evaluate_bundle_native_offline.py tests/tier3/test_plugin_prepare.py --basetemp="$CHECKS/pytest"
# On a separate checkout of the original contribution, use that checkout's src:
PYTHONPATH="$ORIGINAL_SOURCE/src" "$PYTHON" -m pytest -q "$ORIGINAL_SOURCE/tests/tier3/test_evaluate_bundle_native_offline.py" --basetemp="$CHECKS/original-source-pytest"
# SKILL_VALIDATION_ROOT contains official-plugins at the pinned revision:
SKILL_VALIDATION_ROOT="$PLUGIN_CHECKOUT_PARENT" "$PYTHON" skill-official-native-repro.py
make PYTHON="$PYTHON" lint
make PYTHON="$PYTHON" build
"$PYTHON" scripts/ci/size_guard.py --base 4b1143d4704bcb7983207c32c3ebfa667d0b3d96 --head HEAD --title 'fix: admit supported native-only plugin components'
git diff 4b1143d4704bcb7983207c32c3ebfa667d0b3d96..HEAD --check
```

The actual local runs used CPU affinity 2 (`taskset -c 2`). `summary.json` records exit codes, durations, scope and limitations.
