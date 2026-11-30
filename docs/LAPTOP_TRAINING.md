# Laptop training: frozen Qwen with output-head LoRA

24 November 2026. Hardware inspected: RTX 3050 Laptop GPU, 4 GB VRAM, approximately 16 GB RAM (only about 2.8 GB free at inspection). Existing .mlvenv has CPU-only Torch. A separate .gpuvenv keeps CUDA dependencies isolated from the web app and previous ML environment.

## Profile

- Qwen2.5-1.5B-Instruct, pinned snapshot in ml/models/qwen-1.5b; source.json records the revision.
- Frozen NF4 double-quantized transformer weights; BF16 quantized compute. Not every tensor is 4-bit: embeddings and output projection remain floating point.
- Rank-4 LoRA on lm_head only, alpha 8. Base head, input embeddings and all transformer blocks stay frozen. This modifies the earlier full-output-head approach while retaining last-layer-only adaptation.
- 613,888 trainable parameters instead of 233,373,696. Parameter/optimizer savings do not equal total VRAM savings.
- Context 128, microbatch 1, accumulation 16 (effective batch up to 16), one epoch, initial LR 1e-4. These are starting settings, not optimized quality claims.
- No backbone gradient checkpointing or input gradient hook in head-adapter mode: backbone does not need backward propagation. Full-head mode remains available explicitly.
- Save only LoRA matrices, retaining a small artifact. Reload as a PEFT adapter on the exact base. Do not directly merge into tied embeddings: it can change the frozen input embedding. GGUF conversion/promotion is a separate validated step, not automatic.

## Run

```powershell
./scripts/setup-gpu.ps1
./scripts/train-laptop.ps1 -Smoke
# Only after reviewed answers are normalized into train/validation messages:
./scripts/train-laptop.ps1 -Data ml/data/qwen-placement
```

Smoke uses two original synthetic training examples and two validation examples. It checks feasibility, finite loss, optimizer update and saving; it does not train a useful placement model. The 13,600-question packs remain review-only and cannot be passed directly as SFT data.

Close other GPU-heavy apps and avoid concurrent Ollama inference during training. If needed, `ollama stop qwen2.5:1.5b` unloads that model; it loads again on the next interview. The scripts do not close unrelated apps. At context 128, long prompts/answers may be truncated or skipped; check train_examples/validation_examples. Increase context only after measuring headroom. If OOM persists, Qwen2.5-0.5B-Instruct is a smaller experimental fallback, with a new adapter and separate evaluation.

Metrics record peak GPU allocated/reserved MiB, trainable names/count, dataset counts and validation loss. An actual small-run fit is not a guarantee for longer sequences or concurrent programs. The deployed app keeps the baseline until quality evaluation and export are complete.

Sources: https://huggingface.co/docs/bitsandbytes/installation ; https://huggingface.co/docs/peft/package_reference/lora ; https://pytorch.org/get-started/previous-versions/ . The head-adapter reload regression checks that only LoRA matrices change and shared base embeddings remain unchanged. The PEFT tied-weight warning is expected; merging is deliberately not used.


## Measured result, 25 November 2026
The real Qwen 1.5B GPU smoke, 33-example fixture run, and exact 256-token adapter reload/update test succeeded. Stress peak allocated VRAM: 2006.788 MiB. See [GPU_VALIDATION.md](GPU_VALIDATION.md) for evidence and limits. This establishes local feasibility, not placement-domain model quality.
