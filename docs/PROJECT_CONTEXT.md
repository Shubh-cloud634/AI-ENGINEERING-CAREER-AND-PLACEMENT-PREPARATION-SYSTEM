# Current project handoff

Updated 25 November 2026 (Asia/Calcutta). This is the authoritative handoff for repository work, not a complete transcript. Read alongside DECISIONS.md, DECISION_EVIDENCE.md and history/CHAT_RECORD.jsonl. Current user instructions always take precedence.

## User intent and agreed direction

Build a modular local placement-preparation app with secure identity, resume preparation, quizzes, coding, interview practice and progress tracking. Use Qwen for generative help. Keep frontend/backend/ML/infrastructure separate. Maintain rationale for material decisions and persistent chat context. User clarified 800-1,000 questions per category; delivered 800 in each of 17 categories. User asked for frozen layers with last-layer adaptation; assistant explicitly interpreted last layer as lm_head. For laptop feasibility, the agreed follow-up implementation is a rank-4 LoRA adapter on the head, not full-head training. Only the adapter matrices are trainable; base embeddings/transformer/head stay frozen.

## Implemented application

React/TypeScript/Vite frontend; FastAPI/SQLAlchemy/SQLite backend. Argon2id passwords, opaque sessions, CSRF and ownership checks. Local Ollama Qwen2.5 1.5B interviews and coaching panels. Deterministic quiz grading and keyword resume coverage remain separate from model advice. Docker executes coding exercises. Camera/mic preview, metering, optional browser-local recording, fullscreen/timer and neutral focus events are implemented. Browser speech transcription is now available (ADR-033); no local/offline ASR, emotion inference or automated hiring decisions. Physical camera/mic validation remains device/user-dependent. Earlier tests/build/browser flows are documented in VERIFICATION.md; do not pretend they were all rerun during the training setup.

## Training and hardware

RTX 3050 Laptop GPU, 4 GB VRAM; approximately 16 GB RAM. .venv is the API environment; .mlvenv is the CPU ML/research environment; .gpuvenv is the working CUDA training environment. Do not install CUDA packages into the web API environment.

Qwen checkpoint: ml/models/qwen-1.5b. Exact Hub revision in source.json: 989aa7980e4cf806f80c7fef2b1adb7bc71aa306. .gpuvenv uses verified official Torch 2.8.0+cu128, Transformers 4.57.6, PEFT 0.21.2, Accelerate 1.15.0 and bitsandbytes. requirements-gpu.lock records the resolved environment. Large direct downloads stalled; scripts/download_cuda_torch.py resumes 8 MiB chunks and checks the official whole-wheel SHA256. Keep this recovery method if reinstalling.

The two-example real GPU smoke and 33-example stability training both completed with finite loss and saved head adapters. Peak allocated GPU memory in those runs was 1991.928 MiB; reserved 2056 MiB. They use original synthetic pipeline fixtures, not the 13,600 question packs. Trainable parameters: 613,888. See GPU_VALIDATION.md and JSON evidence for final stress/reload results. Training quality is not established. The live Ollama model was not replaced.

Commands:
```powershell
./scripts/setup-gpu.ps1
./scripts/train-laptop.ps1 -Smoke
# See PLACEMENT_PILOT_REPORT.md for the completed reviewed pilot.
# Future training requires reviewed SFT data; bulk question packs are not approved.
```

Do not merge the head adapter into a tied embedding model blindly. Reload via PEFT against the exact base. Export/GGUF and live model promotion remain separate validated work. Full-head mode remains available but is not the laptop launcher default. Lower-level trainer CLI still defaults to head-only for historical compatibility; always pass the mode explicitly.

## Dataset inventory

Raw completed catalog: 59,046 rows; metadata in docs/dataset-catalog-snapshots.json. Final packs: data/question-packs/*.jsonl and *.csv, 17 x 800 = 13,600. Reference answers on 7,795 items; 3,944 original programmatic variants. Every pack row is reviewed:false. Counts/structural integrity and global exact-question deduplication passed, not semantic correctness or near-duplicate independence. Group template families into a single partition. The original synthetic training fixture is separately labelled; never mark all downloaded/generated questions reviewed to satisfy the training gate.

Missing license HR source excluded. Expanded OpenCodeInstruct/OASST downloads timed out; earlier 100-row samples remain; CodeAlpaca supplies the final coding pack. Benchmarks are excluded from training packs. Question-only HR/behavioral/project prompts still need reviewed answer/rubric targets for supervised tuning. Large raw HR-ops collection contains unrelated legal/tool-calling material; filter by task before any use.

## Latest completed work (25 November 2026)

A separate 102-example assistant-editorially-reviewed placement pilot was created, audited and trained: 68 train, 17 validation, 17 test; all 17 categories. Two GPU epochs completed, rank-4 lm_head LoRA only, peak 1991.928 MiB allocated / 2058 reserved. Saved adapter: ml/outputs/placement-pilot-v1. See PLACEMENT_PILOT_REPORT.md and validation/placement-pilot-training.json.

Paired base/candidate evaluation completed. Test loss 3.632853 -> 3.629028 (0.1053% relative improvement); narrow diagnostics 10/17 each. The candidate fails the predeclared quantitative gate and qualitative inspection. Keyword checks have false positives, so these counts are not accuracy. No promotion; do not tune against this inspected test set. Full generated answers: validation/placement-pilot-evaluation.json.

MCQ option positions balanced with reversible source mappings; four full MCQ packs have 200 correct letters each A/B/C/D. Content correctness remains unverified and all 13,600 bulk rows stay reviewed:false. Training now rejects oversized targets rather than silently truncating them.

Session-expiry auto-redirect is implemented and regression-tested, including stale 401 and invalid-login cases. Frontend 12 tests and production build passed; backend/data 13 tests passed; two frozen-weight regression tests passed. Earlier blocked session-expiry status is superseded.

## Remaining work, not claimed complete

1. Independent content review of source answers, semantic duplicates and benchmark overlap; answer targets for question-only examples.
2. Representative domain train/validation/test sets and larger placement fine-tuning. The actual small pilot above establishes feasibility, not useful specialization.
3. Independent semantic evaluation for correctness, score agreement, language quality and latency before export/promotion. Create a fresh untouched test set for subsequent model selection.
4. Human spoken-answer accuracy and recording quality acceptance. Browser speech-to-text is implemented; local/offline ASR is not. Camera preview/audio detection were observed, but device/browser support varies.

## Continuity rules

Append a user-request/outcome entry in docs/history/CHAT_RECORD.jsonl for material changes. Exact messages and summaries are explicitly distinguished; unavailable earlier transcript is not reconstructed as exact quotes. Maintain supersession links: ADR-005 -> 023, ADR-018 extended by 021, ADR-025 laptop profile -> 026. Record evidence and limitations in DECISION_EVIDENCE.md. Do not store account passwords, tokens, personal student records or recordings in the continuity files.

## Latest voice and coding delivery (25 November 2026)

VoiceAnswer handles question read-aloud, speech recognition, editable transcript and local Qwen submission. Browser speech may use an online provider; UI discloses this separately from browser-local monitoring. PracticeEnvironment composes session-triggered fullscreen, camera/mic and focus events in both pages. Late permission and completion cleanup are guarded.

Coding now contains 322 runnable tasks (32 families x10 labelled variants +2 original tasks), 11 topics and 2,389 reference-generated test cases. Backend persists random topic-selected attempts and deadlines; late/wrong-owner/mismatched runs fail. Active attempts and browser-tab drafts restore after refresh. See data/coding-practice/manifest.json, VOICE_CODING_VALIDATION.md and ADR-033 through 036. No training scope or model promotion changed.

Validation: backend 15 tests; frontend 20 tests; production build. Real Docker random challenge 7/7; real Qwen typed-fallback question/answer/feedback completed. Human voice transcription accuracy remains unverified. Screenshot at validation/voice-interview-acceptance.jpg.
