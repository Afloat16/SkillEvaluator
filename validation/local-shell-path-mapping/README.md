# Local shell path mapping verification

Source: `a229fea72b7edb81e4b4fb2232f678705597178a`.
Baseline: `5333d8bd24c856536d3a58196d65b318403d917e`.

This independent fix translates each original container path once, preserves
known host paths, and prevents mapped host paths from being mapped again. The
source branch contains the two regression functions and the production change.
Generated evidence is only on this separate verification branch.

## Exact focused runs

Use the existing SkillEvaluator development environment, Python 3.13, Bash, and
tar. The published driver runs exactly the two selections recorded here:

```sh
python run_focused.py /path/to/SkillEvaluator /path/to/new-test-output
```

The source checkout and Python interpreter in the observed run were below
`/workspace/`. This matters: the baseline recursively corrupts genuine host
paths containing the same text as a mapped container root. Counts on a machine
with different path prefixes may differ. The explicit overlapping-map cases
exercise this independently in the existing native test module.

The first selection passes **35 tests**, including actual Bash execution,
Harbor local-artifact collection, and tar-based directory transfers. It checks
quoted and adjacent text, overlapping root names, nonrecursive mapping,
workspace/artifact paths, exclusion/filter behavior, original file contents,
and symlink/containment rejection. The same tests against baseline source,
with the regression test changes retained, have **17 failures and 18 passes**.

Two additional existing tests execute the real Python interpreter and exercise
stream redaction and callback behavior. Both pass with the fix; both fail on
the unchanged baseline because its host interpreter path is rewritten to a
nonexistent location. Their original output is retained separately.

Thus the two recorded selections are **37 passed** on the final source and
**19 failed, 18 passed** with the original source. `run_focused.py` preserves
the exact test selectors. It was packaged and syntax-checked after the runs;
it has not itself been re-executed to imply any additional verification.

## Wider checks and limits

`make lint`, `make build`, changed-file formatting, `git diff --check`, and size
guard G1–G5 passed. The complete local-environment test module had **59 passed,
2 failed, 2 skipped, 4 deselected**. Both residual failures concern absolute
outside-source paths whose `/workspace/` prefix collides with the test host;
both were reproduced on the unchanged baseline. Full logs are included.

An earlier five-file run, before the final host cwd/interpreter preservation
adjustment, had **488 passed, 413 failed, 6 skipped, 7 deselected**. It is kept
for transparency, not presented as the final-source result. Error categories:

| Category | Count |
| --- | ---: |
| Provenance key rejected inside the outer Git workspace | 396 |
| AssertionError | 11 |
| Transfer RuntimeError | 4 |
| FileNotFoundError | 2 |

Only representative provenance and Pi cases from that earlier run were compared
against baseline. **Not all 413 failures were baseline-tested.** The product's
Git-provenance, containment, signing, and sandbox checks were not bypassed.

**No passing full-repository result is claimed.** Raw focused, residual,
representative-baseline, earlier-broader, and build logs are included alongside
`summary.json` and the failure-category record.
