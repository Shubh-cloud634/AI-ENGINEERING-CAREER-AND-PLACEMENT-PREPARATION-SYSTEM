# Output-layer-only Qwen training

User decision, 24 November 2026: freeze all weights except the final output projection, lm_head. This means the output vocabulary projection, not the last transformer decoder block. Inference still runs the full model.

`ml.track_b.train` now defaults to `--mode head-only`. Attention, MLP, normalization and input embeddings are frozen. Qwen2.5-1.5B-Instruct ties the output head to input embeddings, so the head is cloned before enabling gradients and config.tie_word_embeddings is disabled. Initial predictions stay identical. Optimizer sees only head parameters. Frozen backbone remains in evaluation mode. Head-only checkpoints are complete Transformers models, not LoRA adapters; the untied configuration survives save/reload. The existing LoRA workflow remains opt-in with --mode lora.

## Memory and limits

Official Qwen config: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/main/config.json specifies hidden_size=1536, vocab_size=151936 and tie_word_embeddings=true. Thus the head has 233,373,696 weights. FP32 head weights, gradients and two Adam moments alone use about 3.48 GiB, before the frozen base, activations, logits and temporary allocations. Freezing is not quantization. This implementation loads floating-point weights; it does not make head-only training fit the local 4 GB GPU. Use CPU with sufficient RAM for experiments or a larger GPU; CPU can be slow. QLoRA and gradient-checkpointing flags are rejected in head-only mode. No hidden LoRA modules are trained.

A frozen backbone can limit new domain reasoning; evaluate against the unchanged baseline. Head training can also degrade language quality. Keep the baseline for rollback. Do not assume head-only is smaller or more capable than LoRA.

## Command after data review

The question packs are not SFT-ready: question-only items need reviewed target responses, and source answers need validation. Do not set reviewed=true automatically. Supply normalized reviewed train/validation JSONL and an exact model revision:

```powershell
./.mlvenv/Scripts/python.exe -m ml.track_b.train --mode head-only --device cpu --model Qwen/Qwen2.5-1.5B-Instruct --revision EXACT_MODEL_COMMIT --data ml/data/qwen-placement --out ml/outputs/qwen-head-only --context 256 --batch 1 --accumulation 8 --epochs 1 --lr 0.00001
```

This is an initial experimental profile, not optimized hyperparameters. No real Qwen training job was started. The installed Ollama model remains the baseline until a reviewed checkpoint is evaluated and exported. The trainer prints trainable parameter names/counts and records them in metrics.json. Do not overwrite a LoRA output directory with a full checkpoint.

## Verification

The regression test uses a tiny tied Qwen2 model: initial logits must be unchanged after separating weights; an optimizer step must change only lm_head.weight; every other parameter must remain bit-identical without gradients. Save/reload must preserve the updated head, frozen embedding values and logits. A separate one-epoch synthetic-fixture smoke exercises the training/checkpoint loop. Neither test establishes production model quality or memory fit.

```powershell
./.mlvenv/Scripts/python.exe -m pytest ml/tests/test_head_only.py -q
```
