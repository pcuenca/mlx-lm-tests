# Reproducing these results

**PR:** https://github.com/pcuenca/mlx-lm/pull/1410 (branch `glm-moe-dsa-indexer-sharing`)
**Commit:** `3cb18b51892a7800678923116f5b4920a7666208`
**Model type:** `glm_moe_dsa`

The exact scripts that produced these results are archived in `scripts/`.
The manifest used is `manifest.yaml`.

## Quick reproduction

```bash
python scripts/run_harness.py manifest.yaml
```

The harness resolves the branch to its current head sha. To reproduce
against this exact commit, check out `3cb18b51892a7800678923116f5b4920a7666208` of `pcuenca/mlx-lm` manually
and rerun the per-test commands below.

## Per-test commands

Each `<variant>/<test>.json` file includes the exact command that was run,
its exit code, stdout, and stderr. To rerun a single test, copy the
command from there.
