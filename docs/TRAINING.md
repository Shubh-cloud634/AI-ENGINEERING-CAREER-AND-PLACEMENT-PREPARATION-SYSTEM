# Training guide

The application does not need the ML environment. Research dependencies belong in Python 3.11/3.12, separate from the API. This workspace uses `.mlvenv` with Python 3.12.

## Data preparation

Use JSONL with `messages`, `source`, `license`, `group_id`, and `reviewed: true`. Group all examples from a student, resume, conversation, or source document under one group ID. Do not use real student data without appropriate consent/de-identification. Keep benchmark test examples out of training.

```powershell
.\.mlvenv\Scripts\python.exe -m ml.common.prepare data/samples/placement.jsonl ml/data/placement
```

The preparation tool rejects unreviewed/incomplete records, removes exact duplicate conversations and uses a deterministic hash of group ID to assign 80/10/10 partitions. Small groups may produce unbalanced or empty splits; inspect the manifest. Exact deduplication is not semantic deduplication. The included original fixtures are deliberately tiny and repetitive, only for testing mechanics. Their metrics must not be reported as model quality.

To inspect a public dataset without bulk download:

```powershell
.\.mlvenv\Scripts\python.exe -m ml.common.inspect_dataset DATASET_ID --revision REVIEWED_COMMIT_SHA --split ACTUAL_SPLIT --limit 20 --out ml/data/inspection.jsonl
```

Inspect source schemas before converting to the standard format. The inspection tool marks every downloaded row unreviewed; it does not invent provenance or grant redistribution rights. Dataset registry: DATASETS.md.

## Track B: LoRA / optional QLoRA

```powershell
.\.mlvenv\Scripts\python.exe -m pip install -r ml/requirements.txt
.\.mlvenv\Scripts\python.exe -m ml.track_b.train --model Qwen/Qwen2.5-0.5B-Instruct --revision REVIEWED_MODEL_COMMIT_SHA --data ml/data/placement --out ml/outputs/track-b --epochs 2
```

The default small Qwen model is a tractable baseline, not a claim that it is the best interviewer. Check its model card and pin a revision. The loop masks user/system/padding tokens, optimizes only LoRA parameters, clips gradients, evaluates validation loss before training and after each epoch, and saves the best adapter and tokenizer. Test data is never read by training. Run optional `--qlora` only with a compatible CUDA GPU and a supported separately installed bitsandbytes package. CPU LoRA is supported but large models are slow and memory intensive.

Promote a model only after a separate held-out evaluation comparing factual correctness, rubric agreement, invalid output rate, follow-up relevance, latency and failure handling. No adapter is automatically installed in Ollama. Export/merge and deployment should record model/base revisions and require passing the same regression suite. The production interview adapter stays on the known local model until this is done.

## Track C: custom language model

```powershell
.\.mlvenv\Scripts\python.exe -m ml.track_c.tokenizer --train data/samples/pretrain.txt --out ml/outputs/tokenizer.json --vocab 512
.\.mlvenv\Scripts\python.exe -m ml.track_c.train --train data/samples/pretrain.txt --validation data/samples/validation.txt --tokenizer ml/outputs/tokenizer.json --steps 8 --dim 32 --layers 2 --heads 4 --context 32 --batch 2 --evaluate-every 4 --out ml/outputs/smoke-c
.\.mlvenv\Scripts\python.exe -m ml.track_c.generate --checkpoint ml/outputs/smoke-c/checkpoint.pt --tokenizer ml/outputs/tokenizer.json --prompt 'A technical interview' --tokens 30
```

These commands intentionally run a tiny smoke experiment. Use a reviewed real corpus and a larger budget to study learning. The tokenizer is trained on training text only. Keep independent documents for validation/test and deduplicate across corpora before tokenization. The trainer loads text into RAM and packs it into contiguous causal windows; this is a small-corpus research implementation, not trillion-token streaming infrastructure.

Architecture: tied embeddings, RMSNorm, causal multi-head attention with RoPE, SwiGLU feed-forward layers, residuals and dropout. Optimization: AdamW, warmup/cosine learning rate, gradient clipping, deterministic seed, checkpoint/optimizer/RNG state, token counts, corpus fingerprints and validation perplexity. Use `--resume CHECKPOINT` with matching configuration. CUDA RNG is not currently saved, so bit-identical GPU resume is not promised. Mixed precision/distributed training are not implemented.

A small smoke-trained model will produce poor language. This is expected. Validation loss on repeated fixtures proves neither placement knowledge nor generalization.

## Career classifier

`ml/career/train.py` expects reviewed CSV rows with `group_id`, `role`, and normalized 0..1 features: python, sql, dsa, oop, communication, react, machine_learning, git. It trains a small Dense/ReLU/dropout classifier with group-separated validation and saves role/feature metadata. There is deliberately no fabricated career-outcome dataset. Use genuinely labelled data and assess per-role recall and calibration before considering serving. The current dashboard does not call this untrained classifier.

## Evaluation protocol

- Freeze a test set by source/student group, separately from validation used for tuning.
- Compare base and fine-tuned models with identical prompts, decoding, hardware and task examples.
- Review resume extraction precision/recall and false claims; compare skill matching with expert labels.
- Interview evaluation: rubric agreement, factuality, follow-up relevance and latency; report invalid-output rate.
- Coding: test-case pass rates in a sandbox. Never substitute model opinion for execution.
- Report failure examples and model limitations, not just average scores.
- Store experiment configuration, dependency lock, dataset hashes, model revision, metrics and checkpoint together.

## Track C instruction tuning

After pretraining, use reviewed conversation splits with the custom tokenizer:

```powershell
.\.mlvenv\Scripts\python.exe -m ml.track_c.sft --checkpoint ml/outputs/smoke-c/checkpoint.pt --tokenizer ml/outputs/tokenizer.json --data ml/data/placement --epochs 1 --out ml/outputs/smoke-c-sft
```

This separate stage masks user/system text and computes loss on assistant continuation tokens. It is a small CPU research loop; use the `role: text` format for subsequent generation. It does not turn the smoke corpus into a competent assistant.


## Latest training choice: output head only
The user selected frozen backbone with only lm_head trainable. This supersedes the earlier LoRA recommendation as the default. See [HEAD_ONLY_TRAINING.md](HEAD_ONLY_TRAINING.md) for tied-embedding handling, memory costs and commands. Older LoRA commands must explicitly use --mode lora.
