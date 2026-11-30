# Upstream refresh verification — SkillEvaluator PR #941

This verifies the exact merged source tree `33fcdaf545db976ff47582df91154a6b5e5c8dbd` for [source commit `78f224de85ff0ea9d503f860e3e3c5d2460e7440`](https://github.com/Afloat16/SkillEvaluator/commit/78f224de85ff0ea9d503f860e3e3c5d2460e7440). The merge preserves original contribution `a229fea72b7edb81e4b4fb2232f678705597178a` as its first parent and upstream main `4b1143d4704bcb7983207c32c3ebfa667d0b3d96` as its second parent. The existing source branch was updated as a fast-forward with an expected-old-SHA check; no history was rewritten.

The sole merge conflict was `CHANGELOG.md`. Both release-note entries were kept. `merge-manifest.json` records that every contribution production/test blob is identical to the original source. `source.patch` is the final diff against the refreshed upstream, and `publication.json` retains the remote commit, parent, tree, author and committer metadata.

## Current verification

Both `make lint` and `make build` pass. The latter builds the wheel and sdist. The repository's report-only size guard passes G1–G5 against `4b1143d4704bcb7983207c32c3ebfa667d0b3d96`; `git diff --check` also passes. Raw logs are retained alongside this file. Verification used Python 3.13.5 and the existing installed project environment, with the source directory explicitly selected using `PYTHONPATH`.

The focused selection passes **37 tests** (333 deselected). It covers shell quoting and nonrecursive overlapping mappings, actual local artifact directory collection and transfers, include/exclude filtering, existing traversal/link protections, and two real interpreter/subprocess/redaction cases. These are the unchanged original 35 focused cases plus two original real-exec cases, selected together against the refreshed tree.

The original evidence retains the unchanged-upstream comparisons (17 failures / 18 passes for the 35-case selection, plus failures of both real-exec cases), the complete local-environment module's two pre-existing host-prefix failures, and the earlier broader-run classification. Those broader suites were not rerun for this CHANGELOG-only conflict resolution. In particular, the earlier 413 failures were not all established as upstream failures: only explicitly documented representative cases were compared. No provenance or sandbox check was disabled. **A passing full-repository suite is not claimed.**

## Reproduction commands

Run in the merged-source checkout with its dependencies installed. Set `PYTHON` to the project interpreter, `SOURCE` to this merged checkout, and `CHECKS` to a writable validation directory.

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$SOURCE/src"
export TMPDIR="$CHECKS/tmp"
mkdir -p "$TMPDIR"
"$PYTHON" -m pytest -q tests/test_harbor_local_environment.py tests/test_harbor_local_mode.py -k 'shell_path or collects_local_convention or artifact_parent_paths or logical_artifact_paths or contained_exclusion_download or contained_filtered_download or transfer_source or traversal or symlink or link_or_reparse or local_stream_redacts or real_local_exec_redacts_merged_secrets_across_byte_and_line_boundaries or large_dense_short_secret_has_the_same_completed_outcome_with_callback' --basetemp="$CHECKS/pytest"
make PYTHON="$PYTHON" lint
make PYTHON="$PYTHON" build
"$PYTHON" scripts/ci/size_guard.py --base 4b1143d4704bcb7983207c32c3ebfa667d0b3d96 --head HEAD --title 'fix: preserve local shell path mappings'
git diff 4b1143d4704bcb7983207c32c3ebfa667d0b3d96..HEAD --check
```

The actual local test run used CPU affinity 2 (`taskset -c 2`). `summary.json` records exit codes, durations, scope and limitations.
