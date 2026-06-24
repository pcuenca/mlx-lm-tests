#!/usr/bin/env python3
"""
Test harness for MLX model conversion PRs.

Checks out a PR, sets up the environment, and runs the standard test
battery against each variant specified in the manifest.

Usage:
    python run_harness.py manifest.yaml
    python run_harness.py manifest.yaml --results-dir ./results
    python run_harness.py manifest.yaml --publish
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml")


HARNESS_DIR = Path(__file__).resolve().parent
TEST_HARNESS_ROOT = HARNESS_DIR.parent

ARCHIVED_SCRIPTS = [
    "run_harness.py",
    "check_dtype.py",
    "compare_predictions.py",
    "compare_layers.py",
    "manifest-schema.yaml",
]

DEFAULT_RESULTS_REPO = "pcuenca/mlx-lm-tests"

# Canonical bucket holding precomputed CUDA-side reference safetensors.
# Layout inside the bucket: refs/<repo_id_slug>/numerical.safetensors
REFERENCES_BUCKET = "pcuenq/cuda-references"
REFERENCES_PREFIX = "refs"

BASE_GENERATE_PROMPT = (
    "The discovery of gravitational waves in 2015 confirmed a major prediction"
    " of Einstein's general theory of relativity. The implications of this"
    " discovery for our understanding of the universe are profound, as they"
    " open up entirely new ways to observe cosmic events that were previously"
    " invisible to us. In particular,"
)
INSTRUCT_GENERATE_PROMPT = (
    "Explain how a transformer neural network processes a sentence, step by step."
)
BASE_LONG_PROMPT = (
    "Write a detailed tutorial on building a web server from scratch in Python,"
    " covering sockets, HTTP parsing, routing, and error handling."
)
INSTRUCT_LONG_PROMPT = (
    "Write an HTML and JavaScript page implementing the game of space invaders."
)
NUMERICAL_PROMPT = (
    "The quick brown fox jumps over the lazy dog. This sentence contains every"
    " letter of the English alphabet at least once and has been used as a typing"
    " exercise for over a century. In the world of computing, pangrams like this"
    " one serve a practical purpose beyond mere amusement. They help test fonts,"
    " keyboards, and text rendering systems by exercising the full range of"
    " characters that a system must support. Similar sentences"
)


def log(msg):
    print(f"[harness] {msg}", flush=True)


def run_cmd(args, cwd=None, env=None, timeout=None):
    merged = {**os.environ, **(env or {})}
    try:
        return subprocess.run(
            args, cwd=cwd, env=merged, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "TIMEOUT")


def archive_scripts(results_dir, manifest_path):
    """Copy the harness scripts and manifest into the results folder for reproducibility."""
    scripts_dest = results_dir / "scripts"
    scripts_dest.mkdir(parents=True, exist_ok=True)
    for name in ARCHIVED_SCRIPTS:
        src = HARNESS_DIR / name
        if src.exists():
            shutil.copy2(src, scripts_dest / name)
    shutil.copy2(manifest_path, results_dir / "manifest.yaml")


def write_reproduce_md(results_dir, manifest, sha):
    """Write a brief README explaining how to reproduce the tests."""
    pr = manifest["pr"]
    content = f"""# Reproducing these results

**PR:** https://github.com/{pr['repo']}/pull/{pr['number']} (branch `{pr['branch']}`)
**Commit:** `{sha}`
**Model type:** `{manifest['model_type']}`

The exact scripts that produced these results are archived in `scripts/`.
The manifest used is `manifest.yaml`.

## Quick reproduction

```bash
python scripts/run_harness.py manifest.yaml
```

The harness resolves the branch to its current head sha. To reproduce
against this exact commit, check out `{sha}` of `{pr['repo']}` manually
and rerun the per-test commands below.

## Per-test commands

Each `<variant>/<test>.json` file includes the exact command that was run,
its exit code, stdout, and stderr. To rerun a single test, copy the
command from there.
"""
    (results_dir / "reproduce.md").write_text(content)


def save_result(output_dir, name, r):
    result = {
        "command": r.args if isinstance(r.args, str) else " ".join(r.args),
        "exit_code": r.returncode,
        "stdout": r.stdout,
        "stderr": r.stderr,
    }
    with open(output_dir / f"{name}.json", "w") as f:
        json.dump(result, f, indent=2)
    return result


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

def resolve_branch_sha(repo, branch):
    """Resolve a branch to its current head sha via ls-remote (no clone)."""
    repo_url = f"https://github.com/{repo}.git"
    r = run_cmd(["git", "ls-remote", repo_url, f"refs/heads/{branch}"])
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit(f"Failed to resolve {repo}@{branch}:\n{r.stderr}")
    sha = r.stdout.split()[0]
    return sha


def clone_pr(manifest, work_dir, sha):
    """Clone the PR branch into work_dir/mlx-lm and check out `sha`.

    Shallow-clones the branch HEAD; if `sha` is older, fetches it explicitly.
    Skip if already present.
    """
    pr = manifest["pr"]
    repo_url = f"https://github.com/{pr['repo']}.git"
    dest = work_dir / "mlx-lm"

    if dest.exists():
        log(f"Reusing existing clone at {dest}")
        return dest

    log(f"Cloning {pr['repo']} @ {pr['branch']}...")
    r = run_cmd(["git", "clone", "--branch", pr["branch"], "--depth", "1",
                  repo_url, str(dest)])
    if r.returncode != 0:
        sys.exit(f"Clone failed:\n{r.stderr}")

    # If branch HEAD doesn't match the requested sha, fetch and check out that sha.
    head = run_cmd(["git", "rev-parse", "HEAD"], cwd=dest).stdout.strip()
    if head != sha:
        log(f"Fetching commit {sha[:7]} (branch HEAD is {head[:7]})...")
        r = run_cmd(["git", "fetch", "--depth", "1", "origin", sha], cwd=dest)
        if r.returncode != 0:
            sys.exit(f"Failed to fetch sha {sha}:\n{r.stderr}")
        r = run_cmd(["git", "checkout", sha], cwd=dest)
        if r.returncode != 0:
            sys.exit(f"Failed to checkout {sha}:\n{r.stderr}")

    return dest


def create_venv(work_dir, mlx_lm_dir):
    """Create the venv and install deps. Skip if venv already exists."""
    venv_dir = work_dir / ".venv"
    python = str(venv_dir / "bin" / "python")

    if venv_dir.exists():
        log(f"Reusing existing venv at {venv_dir}")
        return python

    def pip(*pkgs):
        r = run_cmd(["uv", "pip", "install", "--python", python, *pkgs])
        if r.returncode != 0:
            sys.exit(f"Install failed:\n{r.stderr}")

    log("Creating virtual environment...")
    r = run_cmd(["uv", "venv", str(venv_dir)])
    if r.returncode != 0:
        sys.exit(f"venv creation failed:\n{r.stderr}")

    log("Installing mlx-lm (editable)...")
    pip("-e", str(mlx_lm_dir))

    log("Installing transformers, accelerate, torch...")
    pip("transformers", "accelerate", "torch")

    return python


def download_model(repo_id, python):
    log(f"Downloading {repo_id}...")
    r = run_cmd(
        [python, "-c",
         f"from huggingface_hub import snapshot_download; snapshot_download('{repo_id}')"],
        timeout=1800,
    )
    if r.returncode != 0:
        log(f"Download warning: {r.stderr[:200]}")


def bucket_reference_path(repo_id):
    """The canonical hf:// URL for a model's reference safetensors."""
    slug = repo_id.replace("/", "--")
    return (
        f"hf://buckets/{REFERENCES_BUCKET}/"
        f"{REFERENCES_PREFIX}/{slug}/numerical.safetensors"
    )


def bucket_has_reference(repo_id):
    """Return True if the reference safetensors exists in the canonical bucket."""
    if shutil.which("hf") is None:
        return False
    slug = repo_id.replace("/", "--")
    r = run_cmd(
        ["hf", "buckets", "ls",
         f"{REFERENCES_BUCKET}/{REFERENCES_PREFIX}/{slug}/"],
        timeout=30,
    )
    if r.returncode != 0:
        return False
    for line in r.stdout.splitlines():
        parts = line.split()
        if parts and parts[-1].rsplit("/", 1)[-1] == "numerical.safetensors":
            return True
    return False


def download_reference(repo_id, work_dir):
    """Download the precomputed reference safetensors from the bucket.

    Returns the local path on success. Caller should have verified the
    bucket contents via bucket_has_reference() first — this function will
    sys.exit() if the download fails, since for trust_remote_code models
    there's no useful fallback (live transformers won't run on Apple
    Silicon for models with CUDA-only deps like fla/triton).
    """
    slug = repo_id.replace("/", "--")
    src = bucket_reference_path(repo_id)
    dst_dir = work_dir / "references" / slug
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / "numerical.safetensors"

    if dst.exists():
        log(f"Reusing cached reference at {dst}")
        return str(dst)

    if shutil.which("hf") is None:
        sys.exit("`hf` CLI not on PATH; cannot download reference safetensors. "
                 "Install via `uv pip install huggingface_hub[cli]`.")

    log(f"Downloading reference {src} ...")
    r = run_cmd(["hf", "buckets", "cp", src, str(dst)], timeout=600)
    if r.returncode != 0 or not dst.exists():
        sys.exit(f"Reference download failed:\n{r.stderr.strip()}")
    return str(dst)


def print_reference_instructions(manifest_path, manifest, variant):
    """Regenerate the per-PR capture_cuda_reference.py and print the exact
    `hf jobs uv run` submission command. Called when trust_remote_code=true
    but the bucket doesn't yet have a reference for the variant.
    """
    from generate_reference_script import (
        generate_for_manifest, parse_hardware, pick_flavor, run_hf_hardware,
    )

    repo_id = variant["repo_id"]
    slug = repo_id.replace("/", "--")

    try:
        scripts_path, _ = generate_for_manifest(manifest, variant)
    except RuntimeError as e:
        sys.exit(f"Cannot generate reference script: {e}")

    flavor = "<flavor>"
    text, err = run_hf_hardware()
    if not err:
        picked = pick_flavor(parse_hardware(text), variant["memory_gb"])
        if picked:
            flavor = picked["name"]

    rel_scripts_path = scripts_path.relative_to(TEST_HARNESS_ROOT)
    print()
    print("=" * 72)
    print(f"No reference safetensors found for {repo_id}.")
    print(f"Expected at: {bucket_reference_path(repo_id)}")
    print()
    print("trust_remote_code models need a precomputed reference forward "
          "pass since their HF reference implementation typically requires "
          "CUDA-only deps (fla, triton, mamba_ssm, ...).")
    print()
    print(f"Generated {rel_scripts_path} — submit on HF Jobs with:")
    print()
    print("  hf jobs uv run \\")
    print(f"    -v hf://buckets/{REFERENCES_BUCKET}:/bucket \\")
    print("    -e HF_HUB_CACHE=/bucket/hf-cache \\")
    print(f"    --flavor {flavor} \\")
    print(f"    {rel_scripts_path} \\")
    print(f"    --output /bucket/{REFERENCES_PREFIX}/{slug}/numerical.safetensors \\")
    print("    --trust-remote-code")
    print()
    print("Then re-run the harness.")
    print("=" * 72)


# ---------------------------------------------------------------------------
# Test battery
# ---------------------------------------------------------------------------

PASS_FAIL_TESTS = {"dtype", "quant_dtype"}


def run_test(name, args, output_dir, timeout=300):
    log(f"  {name}...")
    r = run_cmd(args, timeout=timeout)
    save_result(output_dir, name, r)
    if name in PASS_FAIL_TESTS:
        status = "PASS" if r.returncode == 0 else "FAIL"
    else:
        status = "done" if r.returncode == 0 else "errored"
    log(f"  {name}: {status}")
    return r.returncode == 0


def run_battery(variant, python, output_dir, work_dir, quantize,
                trust_remote_code=False, reference_path=None,
                model_path=None):
    """`model_path` overrides the model location passed to all MLX CLI / test
    invocations. Defaults to `variant["repo_id"]`. Set by callers when the
    manifest has `mlx_test_repo` and we should download/test against that
    instead of the canonical source."""
    vtype = variant["type"]
    model = model_path or variant["repo_id"]

    gen_prompt = BASE_GENERATE_PROMPT if vtype == "base" else INSTRUCT_GENERATE_PROMPT
    long_prompt = BASE_LONG_PROMPT if vtype == "base" else INSTRUCT_LONG_PROMPT

    # mlx-lm CLI entry points live next to the venv's python
    venv_bin = Path(python).parent
    mlx_generate = str(venv_bin / "mlx_lm.generate")
    mlx_convert = str(venv_bin / "mlx_lm.convert")

    trc_flag = ["--trust-remote-code"] if trust_remote_code else []
    # Reference-based comparison still loads the MLX side via mlx_lm.load,
    # which needs trust_remote_code for the tokenizer to avoid an interactive
    # prompt on stdout. So pass trc_flag through regardless of reference_path.
    cmp_ref_flag = ["--reference-from", reference_path] if reference_path else []
    cmp_trc_flag = trc_flag

    # Test 1: dtype (run first — fast and decisive)
    run_test("dtype", [
        python, str(HARNESS_DIR / "check_dtype.py"),
        model, variant["expected_dtype"], *trc_flag,
    ], output_dir, timeout=300)

    # Test 2: generation
    run_test("generate", [
        mlx_generate,
        "--model", model, "--prompt", gen_prompt, "--max-tokens", "200",
        *trc_flag,
    ], output_dir, timeout=300)

    # Test 3: numerical comparison (forward pass)
    run_test("predictions", [
        python, str(HARNESS_DIR / "compare_predictions.py"),
        model, NUMERICAL_PROMPT, *cmp_trc_flag, *cmp_ref_flag,
    ], output_dir, timeout=900)

    # Test 4: layer-by-layer comparison
    run_test("layers", [
        python, str(HARNESS_DIR / "compare_layers.py"),
        model, NUMERICAL_PROMPT, *cmp_trc_flag, *cmp_ref_flag,
    ], output_dir, timeout=900)

    # Test 5: long sequence
    run_test("long_sequence", [
        mlx_generate,
        "--model", model, "--prompt", long_prompt, "--max-tokens", "4096",
        *trc_flag,
    ], output_dir, timeout=1800)

    if not quantize:
        return

    # Phase 5: quantize
    quant_dir = work_dir / "quantized" / variant["repo_id"].replace("/", "--")
    if quant_dir.exists():
        shutil.rmtree(quant_dir)
    quant_dir = str(quant_dir)
    ok = run_test("quantize", [
        mlx_convert,
        "--hf-path", model, "-q", "--q-bits", "4", "--mlx-path", quant_dir,
        *trc_flag,
    ], output_dir, timeout=900)

    if not ok:
        return

    run_test("quant_dtype", [
        python, str(HARNESS_DIR / "check_dtype.py"),
        quant_dir, variant["expected_dtype"], *trc_flag,
    ], output_dir, timeout=300)

    # The quantized copy in `quant_dir` already includes the local custom-code
    # files (mlx_lm.convert copies them via trust_remote_code), so generation
    # off the local path still needs the flag for the tokenizer config.
    run_test("quant_generate", [
        mlx_generate,
        "--model", quant_dir, "--prompt", gen_prompt, "--max-tokens", "200",
        *trc_flag,
    ], output_dir, timeout=300)


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def _anchor(repo_id):
    """Convert a repo_id to the GitHub markdown anchor for its detail heading."""
    return repo_id.lower().replace("/", "").replace(".", "").replace(" ", "-")


PREDICTIONS_PATTERNS = {
    "max_diff": re.compile(r"Absolute diff -.*?max:\s*([\d.eE+-]+)"),
    "mean_diff": re.compile(r"Absolute diff -.*?mean:\s*([\d.eE+-]+)"),
    "within_1e-3": re.compile(r"<\s*0\.001:\s*([\d.]+)%"),
    "within_1e-2": re.compile(r"<\s*0\.01:\s*([\d.]+)%"),
    "within_1e-1": re.compile(r"<\s*0\.1:\s*([\d.]+)%"),
    "top1": re.compile(r"Top-1 match:\s*(True|False)"),
    "top5": re.compile(r"Top-5 overlap:\s*(\d+/\d+)"),
    "top10": re.compile(r"Top-10 overlap:\s*(\d+/\d+)"),
}


def parse_predictions(stdout):
    """Extract key metrics from compare_predictions stdout. Missing keys -> '-'."""
    out = {}
    for key, pattern in PREDICTIONS_PATTERNS.items():
        m = pattern.search(stdout)
        out[key] = m.group(1) if m else "-"
    return out


def predictions_table(manifest, results_dir, suffix=""):
    """Return a markdown table with prediction metrics for all variants.

    `suffix` is "" for the unquantized case, "_quant" for the quantized one.
    Returns None if no predictions results were found.
    """
    test_name = f"predictions{suffix}"
    rows = []
    for variant in manifest["variants"]:
        slug = variant["repo_id"].replace("/", "--")
        result_path = results_dir / slug / f"{test_name}.json"
        if not result_path.exists():
            continue
        with open(result_path) as f:
            result = json.load(f)
        if result["exit_code"] != 0:
            rows.append((variant["repo_id"], None, "errored"))
            continue
        rows.append((variant["repo_id"], parse_predictions(result["stdout"]), None))

    if not rows:
        return None

    lines = [
        "| Variant | Max diff | Mean diff | <0.01 | <0.1 | Top-1 | Top-5 | Top-10 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for repo_id, m, error in rows:
        anchor = _anchor(repo_id)
        if error:
            lines.append(f"| [`{repo_id}`](#{anchor}) | — | — | — | — | — | — | _{error}_ |")
        else:
            lines.append(
                f"| [`{repo_id}`](#{anchor}) | {m['max_diff']} | {m['mean_diff']} | "
                f"{m['within_1e-2']}% | {m['within_1e-1']}% | "
                f"{m['top1']} | {m['top5']} | {m['top10']} |"
            )
    return "\n".join(lines)


LAYERS_LINE = re.compile(
    r"^(layer \d+|post-norm|logits)\s+"
    r"([\d.]+)\s+([\d.]+)\s+"
    r"([\d.]+)\s+([\d.]+)\s+"
    r"([\d.]+%)\s+(\w+)"
)


def parse_layers(stdout):
    """Extract per-position metrics from compare_layers stdout."""
    rows = []
    for line in stdout.splitlines():
        m = LAYERS_LINE.match(line.strip())
        if m:
            rows.append({
                "pos": m.group(1),
                "max_diff": m.group(2),
                "rel_diff": m.group(6),
                "status": m.group(7),
            })
    return rows


def layers_table(manifest, results_dir):
    """Return a markdown summary table for the layer comparison.

    Shows: worst-layer rel diff, post-norm rel diff, logits rel diff, status.
    """
    all_rows = []
    for variant in manifest["variants"]:
        slug = variant["repo_id"].replace("/", "--")
        result_path = results_dir / slug / "layers.json"
        if not result_path.exists():
            continue
        with open(result_path) as f:
            result = json.load(f)
        if result["exit_code"] != 0:
            all_rows.append((variant["repo_id"], None, "errored"))
            continue

        rows = parse_layers(result["stdout"])
        if not rows:
            all_rows.append((variant["repo_id"], None, "no output"))
            continue

        layer_rows = [r for r in rows if r["pos"].startswith("layer")]
        post_norm = next((r for r in rows if r["pos"] == "post-norm"), None)
        logits = next((r for r in rows if r["pos"] == "logits"), None)

        worst = max(layer_rows, key=lambda r: float(r["rel_diff"].rstrip("%"))) if layer_rows else None
        diverged = [r for r in layer_rows if r["status"] == "DIVERGED"]

        all_rows.append((variant["repo_id"], {
            "worst_layer": f"{worst['pos']} ({worst['rel_diff']})" if worst else "-",
            "diverged_count": str(len(diverged)),
            "post_norm": post_norm["rel_diff"] if post_norm else "-",
            "logits": logits["rel_diff"] if logits else "-",
            "logits_max_diff": logits["max_diff"] if logits else "-",
        }, None))

    if not all_rows:
        return None

    lines = [
        "| Variant | Worst layer | Diverged | Post-norm | Logits rel | Logits max diff |",
        "|---|---|---|---|---|---|",
    ]
    for repo_id, m, error in all_rows:
        anchor = _anchor(repo_id)
        if error:
            lines.append(f"| [`{repo_id}`](#{anchor}) | — | — | — | — | _{error}_ |")
        else:
            lines.append(
                f"| [`{repo_id}`](#{anchor}) | {m['worst_layer']} | "
                f"{m['diverged_count']} | {m['post_norm']} | "
                f"{m['logits']} | {m['logits_max_diff']} |"
            )
    return "\n".join(lines)


def write_summary(manifest, results_dir, sha):
    pr = manifest["pr"]
    pr_url = f"https://github.com/{pr['repo']}/pull/{pr['number']}"
    commit_url = f"https://github.com/{pr['repo']}/commit/{sha}"

    lines = [
        f"# Test Results: PR #{pr['number']}",
        "",
        f"- **PR:** [{pr['repo']}#{pr['number']}]({pr_url})",
        f"- **Branch:** `{pr['branch']}`",
        f"- **Commit:** [`{sha}`]({commit_url})",
        f"- **Model type:** `{manifest['model_type']}`",
        f"- **Timestamp:** {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
    ]

    # Numerical comparison summary table(s)
    pred_table = predictions_table(manifest, results_dir)
    if pred_table:
        lines += ["## Numerical comparison (transformers vs MLX)", "", pred_table, ""]

    quant_pred_table = predictions_table(manifest, results_dir, suffix="_quant")
    if quant_pred_table:
        lines += ["## Numerical comparison after quantization", "", quant_pred_table, ""]

    # Layer comparison summary table
    layer_table = layers_table(manifest, results_dir)
    if layer_table:
        lines += ["## Layer-by-layer comparison", "", layer_table, ""]

    # Per-variant detail
    for variant in manifest["variants"]:
        slug = variant["repo_id"].replace("/", "--")
        variant_dir = results_dir / slug
        lines.append(f"## {variant['repo_id']}")
        lines.append("")

        if not variant_dir.exists():
            lines.append("No results found.\n")
            continue

        for result_file in sorted(variant_dir.glob("*.json")):
            with open(result_file) as f:
                result = json.load(f)
            name = result_file.stem
            if name in PASS_FAIL_TESTS:
                label = "PASS" if result["exit_code"] == 0 else "FAIL"
            else:
                label = "errored" if result["exit_code"] != 0 else "ran"
            lines.append(f"### {name} — {label}")
            lines.append("")
            lines.append("<details><summary>stdout</summary>")
            lines.append("")
            lines.append("````text")
            lines.append(result["stdout"].strip())
            lines.append("````")
            lines.append("</details>")
            if result["exit_code"] != 0 and result["stderr"].strip():
                lines.append("")
                lines.append("<details><summary>stderr</summary>")
                lines.append("")
                lines.append("````text")
                lines.append(result["stderr"].strip())
                lines.append("````")
                lines.append("</details>")
            lines.append("")

    if manifest.get("notes"):
        lines.append("## Notes")
        lines.append("")
        lines.append(manifest["notes"])
        lines.append("")

    summary = "\n".join(lines)
    summary_path = results_dir / "summary.md"
    summary_path.write_text(summary)
    log(f"Summary written to {summary_path}")
    return summary


def push_results(results_dir, results_repo, pr_num, model_type):
    """Push results to the results repo. Returns the URL to the results folder."""
    results_dir = Path(results_dir)
    timestamp = results_dir.name
    remote_path = f"results/pr-{pr_num}/{timestamp}"
    repo_url = f"https://github.com/{results_repo}.git"

    # Clone the results repo into a temp dir, copy results, push
    with tempfile.TemporaryDirectory(prefix="mlx-results-push-") as tmp:
        tmp = Path(tmp)
        repo_dir = tmp / "repo"

        log(f"Cloning {results_repo}...")
        r = run_cmd(["git", "clone", "--depth", "1", repo_url, str(repo_dir)])
        if r.returncode != 0:
            log(f"Failed to clone results repo:\n{r.stderr}")
            return None

        dest = repo_dir / remote_path
        shutil.copytree(results_dir, dest)

        run_cmd(["git", "add", "."], cwd=repo_dir)
        run_cmd(["git", "commit", "-m",
                 f"Results for PR #{pr_num} ({model_type})"], cwd=repo_dir)
        r = run_cmd(["git", "push"], cwd=repo_dir)
        if r.returncode != 0:
            log(f"Failed to push results:\n{r.stderr}")
            return None

    results_url = f"https://github.com/{results_repo}/tree/main/{remote_path}"
    log(f"Results pushed: {results_url}")
    return results_url


def post_link(manifest, results_url):
    """Post a short comment on the mlx PR linking to the full results."""
    pr_num = manifest["pr"]["number"]
    repo = manifest["pr"]["repo"]
    model_type = manifest["model_type"]

    variants = ", ".join(v["repo_id"] for v in manifest["variants"])
    body = (
        f"**Test harness results** for `{model_type}` "
        f"({variants}):\n\n"
        f"{results_url}"
    )

    log(f"Posting link to {repo}#{pr_num}...")
    r = run_cmd(["gh", "pr", "comment", str(pr_num),
                  "--repo", repo, "--body", body])
    if r.returncode != 0:
        log(f"Failed to post comment: {r.stderr[:200]}")
    else:
        log("Link posted.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Run MLX model conversion tests for a PR")
    parser.add_argument("manifest", help="Path to the test manifest YAML")
    parser.add_argument("--results-dir", default=None,
                        help="Directory for results (default: <test-harness>/results/pr-<N>/<timestamp>)")
    parser.add_argument("--work-dir", default=None,
                        help="Working directory for clone/venv (default: <test-harness>/work/pr-<N>)")
    parser.add_argument("--publish", action="store_true",
                        help="Push results to the results repo and post a link on the PR")
    parser.add_argument("--results-repo", default=DEFAULT_RESULTS_REPO,
                        help=f"GitHub repo for results (default: {DEFAULT_RESULTS_REPO})")
    parser.add_argument("--sha", default=None,
                        help="Run against a specific commit instead of branch HEAD "
                             "(for testing or running against an older commit).")
    args = parser.parse_args()

    with open(args.manifest) as f:
        manifest = yaml.safe_load(f)

    pr_num = manifest["pr"]["number"]

    # cuda_reference: source HF ground truth from a precomputed safetensors
    # in the bucket rather than a live transformers run. Implied by
    # trust_remote_code (custom-code models always ship CUDA-only deps).
    trust_remote_code = manifest.get("trust_remote_code", False)
    cuda_reference = trust_remote_code or manifest.get("cuda_reference", False)

    # Pre-flight bucket check before any expensive setup.
    if cuda_reference:
        for variant in manifest["variants"]:
            if not bucket_has_reference(variant["repo_id"]):
                print_reference_instructions(args.manifest, manifest, variant)
                sys.exit(1)

    # Resolve the branch to a sha so work and results are tied to a specific commit.
    if args.sha:
        sha = args.sha
        log(f"Using provided sha {sha} (branch HEAD not resolved)")
    else:
        sha = resolve_branch_sha(manifest["pr"]["repo"], manifest["pr"]["branch"])
        log(f"Resolved {manifest['pr']['branch']} -> {sha}")
    short_sha = sha[:7]

    # Working directory: one per (pr, sha) so re-pushes don't reuse stale code
    if args.work_dir:
        work_dir = Path(args.work_dir)
    else:
        work_dir = TEST_HARNESS_ROOT / "work" / f"pr-{pr_num}" / short_sha
    work_dir.mkdir(parents=True, exist_ok=True)

    # Results directory: includes sha so each commit's runs are distinguishable
    if args.results_dir:
        results_dir = Path(args.results_dir)
    else:
        timestamp = datetime.now().strftime("%Y-%m-%dT%H%M%S")
        results_dir = TEST_HARNESS_ROOT / "results" / f"pr-{pr_num}" / f"{timestamp}-{short_sha}"
    results_dir.mkdir(parents=True, exist_ok=True)

    # Archive scripts + manifest + write reproduction notes
    archive_scripts(results_dir, args.manifest)
    write_reproduce_md(results_dir, manifest, sha)

    log(f"PR #{pr_num} — {manifest['model_type']} @ {short_sha}")
    log(f"Results: {results_dir}")
    log(f"Work dir: {work_dir}")

    try:
        mlx_lm_dir = clone_pr(manifest, work_dir, sha)
        python = create_venv(work_dir, mlx_lm_dir)
        quantize = manifest.get("quantize", True)
        if trust_remote_code:
            log("trust_remote_code=true — passing --trust-remote-code to "
                "transformers loads and mlx-lm CLI calls.")
        if cuda_reference:
            log("cuda_reference=true — comparison tests will use precomputed "
                "safetensors from the bucket instead of running transformers locally.")

        for variant in manifest["variants"]:
            slug = variant["repo_id"].replace("/", "--")
            output_dir = results_dir / slug
            output_dir.mkdir(parents=True, exist_ok=True)

            mlx_test_repo = variant.get("mlx_test_repo") or variant["repo_id"]
            if mlx_test_repo != variant["repo_id"]:
                log(f"=== {variant['repo_id']} ({variant['type']}) "
                    f"— testing against {mlx_test_repo} ===")
            else:
                log(f"=== {variant['repo_id']} ({variant['type']}) ===")
            download_model(mlx_test_repo, python)

            # Bucket existence pre-checked above for cuda_reference variants.
            reference_path = None
            if cuda_reference:
                reference_path = download_reference(variant["repo_id"], work_dir)

            run_battery(
                variant, python, output_dir, work_dir, quantize,
                trust_remote_code=trust_remote_code,
                reference_path=reference_path,
                model_path=mlx_test_repo,
            )

        write_summary(manifest, results_dir, sha)

        if args.publish:
            results_url = push_results(
                results_dir, args.results_repo, pr_num, manifest["model_type"])
            if results_url:
                post_link(manifest, results_url)

    finally:
        log(f"Work dir preserved at: {work_dir}")

    log("Done.")


if __name__ == "__main__":
    main()
