# Qwen integration and specialization plan

Updated 24 November 2026. This supersedes the earlier Llama runtime choice. Qwen is now the shared generative backend for interviews and a coaching panel on overview, resume, quiz, coding, assessment and library pages. Coaching uses only explicitly pasted context and is not persisted or used for training. Authentication, authorization, keyword coverage and executable test scores remain deterministic. Camera/microphone are monitoring controls, not model inputs; transcription is not implemented.

## Model decision

The inspected machine has an NVIDIA RTX 3050 with 4 GB VRAM. Qwen3 4B Instruct was considered, but the installed Ollama rejected it with HTTP 412 (newer runtime required). Use `qwen2.5:1.5b` (Q4_K_M, approximately 986 MB) now. Corresponding training base: `Qwen/Qwen2.5-1.5B-Instruct`, Apache-2.0 listed. This is a hardware/compatibility baseline, not a claim of best model quality. Optional later comparison: Qwen3 4B Instruct after an Ollama upgrade. Do not mix adapters across bases.

Model sources: https://ollama.com/library/qwen2.5:1.5b and https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct. Runtime limits: 4096 context, 700 generated tokens, temperature 0.3, one generation at a time. Long pasted text can exhaust the context: use concise excerpts. Set OLLAMA_MODEL in backend/.env to an evaluated replacement; restart the backend.

## Dataset shortlist

| Source | Intended use | Card license checked | Decision |
|---|---|---|---|
| https://huggingface.co/datasets/nvidia/OpenCodeInstruct | Coding instruction/solutions, explanations | CC-BY-4.0 | Sample first. Preserve attribution. Validate candidate code in isolation; source test scores alone do not establish correctness. Split by problem, remove benchmark overlap. |
| https://huggingface.co/datasets/michaelozon/candidate-matching-synthetic | Resume skills and JD matching | MIT | Synthetic source; inspect actual schema. `resumes` split is confirmed. Join entity tables only using documented identifiers. Never treat synthetic match labels as hiring truth. |
| https://huggingface.co/datasets/OpenAssistant/oasst1 | Small conversation/instruction retention subset | Apache-2.0 | Filter quality/language, reconstruct parent chains, split by message_tree_id, inspect personal data. Not a placement grading dataset. |
| https://huggingface.co/datasets/google-research-datasets/mbpp | Coding evaluation | CC-BY-4.0 | Evaluation only. Keep test problems and near duplicates out of training. |
| https://huggingface.co/datasets/anuj6316/Interview_Questions | Earlier interview candidate | Unverified | Fetch returned 401 during review; excluded pending accessible source and license evidence. |

No single discovered dataset covers adaptive interviewing, rubric scoring, truthful resume editing and Hinglish coaching. Create an original reviewed placement corpus: interviewer turns, strong/partial/incorrect answers, correctness/clarity/depth labels (0..5), evidence-based feedback and follow-up questions. Include prompt injection, uncertainty, and incomplete-answer cases. Avoid real student personal data. Human-review generated examples; do not automatically train on Qwen's own answers.

Initial 5,000-example target (not yet acquired/labelled): 1,250 technical Q&A, 1,000 interview follow-ups, 1,000 labelled answer reviews, 750 resume/JD explanations, 500 quiz explanations, 500 behavioral examples. Language coverage target: 70% English, 20% Hinglish, 10% Hindi, subject to human review. This is a proposed mixture, not a dataset inventory.

## Reproducible acquisition and review

From the repository root:

```powershell
./.mlvenv/Scripts/python.exe -m ml.common.acquire_qwen --source coding --limit 100
./.mlvenv/Scripts/python.exe -m ml.common.acquire_qwen --source resume --limit 100
./.mlvenv/Scripts/python.exe -m ml.common.acquire_qwen --source conversation --limit 100
./.mlvenv/Scripts/python.exe -m ml.common.acquire_qwen --source evaluation --limit 100
```

Each acquisition resolves an exact Hub revision and writes it with raw rows under ml/data/qwen-review. All rows remain reviewed:false. Inspect source attribution, correctness, PII and near duplicates; normalize approved examples into messages/source/license/group_id/reviewed JSONL. Dataset snippets are evidence for review, not training-ready data. The existing preparation script rejects unreviewed rows. Its exact deduplication must be supplemented by near-duplicate and benchmark-overlap review before training.

```powershell
./.mlvenv/Scripts/python.exe -m ml.common.prepare data/private/reviewed-qwen.jsonl ml/data/qwen-placement
```

Group by problem/conversation/candidate and use 80/10/10 splits. Confirm nonempty splits and review the manifest. Synthetic fixtures are only pipeline tests.

## Training and optimization

Start with the unmodified Qwen baseline on a fixed human-reviewed test set. For QLoRA, use a separate CUDA-capable ML environment with compatible bitsandbytes and accelerate. The 4 GB card is constrained; the following is an experimental starting profile, not a guaranteed fit. Stop Ollama inference while training. On OOM reduce context or use a larger GPU. No cloud job or paid service is provisioned.

```powershell
./.mlvenv/Scripts/python.exe -m ml.track_b.train --model Qwen/Qwen2.5-1.5B-Instruct --revision EXACT_MODEL_COMMIT --data ml/data/qwen-placement --out ml/outputs/qwen-placement --mode lora --qlora --gradient-checkpointing --context 512 --batch 1 --accumulation 8 --epochs 2 --lr 0.0001
```

Trainer uses assistant-only loss, q/v LoRA rank 8, NF4 in QLoRA mode, gradient clipping, accumulation and optional checkpointing. Pin the model revision from the Hub before a real run. Track held-out loss, JSON schema pass rate, rubric agreement against human labels, coding pass rate, factual error rate, multilingual quality, latency and peak memory. Compare base versus adapter using identical prompts. Do not use test results to repeatedly tune hyperparameters; keep a final untouched set.

For deployment, merge the adapter into the exact base, convert using a compatible llama.cpp converter and quantize a copy to Q4_K_M. Validate conversion and rerun the held-out suite before creating a separate Ollama model tag. These export/promotion steps are a documented future workflow, not implemented or completed training. Retain the baseline for rollback. Plan C scratch code remains available for research but is not the app's AI backend.


## Latest training choice: output head only
The user selected frozen backbone with only lm_head trainable. This supersedes the earlier LoRA recommendation as the default. See [HEAD_ONLY_TRAINING.md](HEAD_ONLY_TRAINING.md) for tied-embedding handling, memory costs and commands. Older LoRA commands must explicitly use --mode lora.
