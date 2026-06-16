# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "accelerate>=1.13.0",
#     "flash-linear-attention>=0.5.0",
#     "safetensors>=0.7.0",
#     "torch>=2.11.0",
#     "transformers==4.56.2",
# ]
# ///
"""
Usage (local CUDA box):
    uv run capture_cuda_reference.py \\
        --model inclusionAI/Ling-2.6-flash \\
        --output refs/inclusionAI--Ling-2.6-flash/numerical.safetensors \\
        --trust-remote-code

Usage (HF Jobs, with persistent model cache in the bucket):
    hf jobs uv run \\
        -v hf://buckets/pcuenq/cuda-references:/bucket \\
        -e HF_HUB_CACHE=/bucket/hf-cache \\
        --flavor h200x2 \\
        capture_cuda_reference.py \\
        --model inclusionAI/Ling-2.6-flash \\
        --output /bucket/refs/inclusionAI--Ling-2.6-flash/numerical.safetensors \\
        --trust-remote-code
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from safetensors.numpy import save_file
from transformers import AutoModelForCausalLM, AutoTokenizer

# === GENERATOR-PLACEHOLDERS-START ===
# generate_reference_script.py rewrites this block from the manifest. Edit
# the values here if invoking capture_cuda_reference.py directly; they will
# be overwritten on the next regeneration.
DEFAULT_MODEL = None
NUMERICAL_PROMPT = (
    "The quick brown fox jumps over the lazy dog. This sentence contains every"
    " letter of the English alphabet at least once and has been used as a typing"
    " exercise for over a century. In the world of computing, pangrams like this"
    " one serve a practical purpose beyond mere amusement. They help test fonts,"
    " keyboards, and text rendering systems by exercising the full range of"
    " characters that a system must support. Similar sentences"
)
# === GENERATOR-PLACEHOLDERS-END ===

def _module_version(name: str) -> str:
    try:
        return __import__(name).__version__
    except Exception:
        return "unknown"

def main():
    parser = argparse.ArgumentParser(
        description="Save HF transformers reference hidden states + logits.")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        required=DEFAULT_MODEL is None,
                        help="HF repo id or local path. Required unless a "
                             "default has been baked in by the generator.")
    parser.add_argument("--prompt", default=NUMERICAL_PROMPT,
                        help="Prompt to forward (default: harness "
                             "NUMERICAL_PROMPT).")
    parser.add_argument("--output", required=True,
                        help="Output .safetensors path.")
    parser.add_argument("--trust-remote-code", action="store_true")
    parser.add_argument("--dtype", default="bfloat16",
                        choices=["float32", "bfloat16", "float16"],
                        help="Compute dtype for the forward pass. The output "
                             "is always float32 for portability. Default "
                             "bfloat16 matches most models' native dtype and "
                             "halves VRAM vs float32.")
    parser.add_argument("--device-map", default="auto",
                        help="device_map argument for from_pretrained "
                             "(default 'auto' so accelerate handles "
                             "multi-GPU / offload for large models).")
    args = parser.parse_args()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"Model: {args.model}")
    print(f"Compute dtype: {args.dtype}")
    print(f"trust_remote_code: {args.trust_remote_code}", flush=True)

    torch_dtype = getattr(torch, args.dtype)

    print("Loading tokenizer...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(
        args.model, trust_remote_code=args.trust_remote_code)
    input_ids = tokenizer.encode(args.prompt)
    print(f"Token count: {len(input_ids)}", flush=True)

    print("Loading model...", flush=True)
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        dtype=torch_dtype,
        device_map=args.device_map,
        trust_remote_code=args.trust_remote_code,
    )
    model.eval()

    device = next(model.parameters()).device
    inputs = torch.tensor([input_ids], dtype=torch.long, device=device)

    print("Forward pass with output_hidden_states=True...", flush=True)
    with torch.no_grad():
        outputs = model(inputs, output_hidden_states=True)

    # transformers' all_hidden_states for the "append-before-layer + append
    # post-norm" convention (used by BailingMoeV2_5 and Llama-style models):
    #   hidden_states[0]               = embedding (input to layer 0)
    #   hidden_states[i] for i=1..N-1  = input to layer i (= output of layer i-1)
    #   hidden_states[N]               = post-final-norm
    #   hidden_states[N+1..]           = optional extras appended after
    #                                    (e.g. MTP layer outputs in
    #                                    BailingMoeV2_5)
    # MLX's collect_mlx_states wraps the N decoder layers, captures their N
    # outputs, REPLACES the last with post-norm in-place, then appends logits.
    # Result: N+1 entries [layer_0_out, ..., layer_{N-2}_out, post_norm, logits].
    # To match, we save N-1 un-normed layer states (post_layer_0..N-2) plus
    # post_norm (indexed explicitly to avoid grabbing trailing extras like
    # MTP outputs) plus logits.
    num_hidden_layers = model.config.num_hidden_layers
    hidden_states = outputs.hidden_states

    tensors = {"input_ids": np.asarray(input_ids, dtype=np.int64)}
    for i in range(num_hidden_layers - 1):
        tensors[f"post_layer_{i}"] = (
            hidden_states[i + 1][0].float().cpu().numpy())
    tensors["post_norm"] = (
        hidden_states[num_hidden_layers][0].float().cpu().numpy())
    tensors["logits"] = outputs.logits[0].float().cpu().numpy()

    metadata = {
        "model": args.model,
        "prompt": args.prompt,
        "compute_dtype": args.dtype,
        "transformers_version": _module_version("transformers"),
        "torch_version": _module_version("torch"),
        "num_hidden_layers": str(num_hidden_layers),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    print(f"Saving {len(tensors)} arrays to {out_path}...", flush=True)
    save_file(tensors, str(out_path), metadata=metadata)
    size_mb = out_path.stat().st_size / 1024 / 1024
    print(f"Wrote {size_mb:.1f} MB.")
    print("Metadata:")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
