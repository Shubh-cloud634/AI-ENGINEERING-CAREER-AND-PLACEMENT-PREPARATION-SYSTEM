# Verification record

Date: 27 October 2026. Tests use synthetic data; no student personal content was uploaded to an external service.

## Completed checks

- Frontend TypeScript checking and Vite production build succeeded after adding the media and focus-control modules.
- API/data tests cover authentication, Argon2id storage, hashed session tokens, logout/password-change revocation, CSRF, disallowed origins, student/admin access, cross-user ownership, file validation, transparent match scores, quiz answer secrecy, repeat submissions, invalid model feedback, interview turn conflicts, self-ratings, knowledge lookup and login throttling.
- Coding-adapter tests verify fail-closed behavior with no Docker and validate invocation of no-network/read-only/non-root/resource-limit flags and cleanup using a mocked process. This is not a real-container security test.
- ML tests passed: deterministic grouped splitting/deduplication, causal attention (future tokens do not affect earlier outputs), finite loss/backpropagation, tied embeddings, context limits and generation shape.
- A real BPE tokenizer and tiny custom Transformer pretraining run completed on the included smoke fixtures: 8 optimizer steps, 512 training tokens. Validation loss was about 6.081. These deliberately inadequate fixtures establish only that training/checkpointing works.
- Track C assistant-only instruction tuning completed one smoke epoch with validation loss about 5.920. This is not evidence of interview competence.
- Track B LoRA completed one offline smoke epoch using a tiny randomly initialized Qwen-shaped model and local tokenizer, with validation loss about 4.012. This verifies adapter training/saving; it is not fine-tuning of the real pretrained Qwen model and is not a production adapter.
- ML dependency check reported no broken requirements. Dependency locks are saved for frontend, backend and ML environments.
- Live Ollama integration passed using the installed `llama3.1:8b`: authenticated session start, generated interview question, answer evaluation, validated coaching feedback and persisted completed status.
- The installed Ollama rejected schema objects in `format`; the adapter now uses compatible JSON mode, concrete output instructions and strict Pydantic validation. Invalid output remains retryable without advancing a session.
- In-app browser inspection confirmed the application renders, navigates to interviews and shows the local-model connection. Fullscreen entry/exit, timer start/pause/end, and event-log display were exercised.
- A screenshot of the interview controls is stored as `docs/interview-preview.png`.

## Not verified or intentionally not claimed

- Physical camera/microphone permission, capture and hardware quality are not tested. Users must explicitly grant browser permission and run the checklist in LIVE_INTERVIEW.md. Recording playback/download and real focus loss across applications require a manual device acceptance pass.
- Docker Desktop is installed, but its Linux engine did not respond, including after a startup attempt. Real coding-container execution is not verified. Start Docker Desktop and build `placement-runner:local` before running challenges.
- No large pretrained model fine-tuning, meaningful scratch-model pretraining, CUDA QLoRA, real-data career classifier, model promotion or production deployment was performed.
- No scanned-PDF OCR, semantic vector RAG, voice transcription, Android/Firebase implementation or production security audit is claimed.
- Browser layout was visually inspected at the available desktop viewport; CSS includes mobile breakpoints, but a complete multi-device accessibility audit was not performed.
- The API test client emits a dependency deprecation warning concerning future httpx2 usage; tests pass with the locked current environment.

Use `backend/tests`, `ml/tests` and the scripts in TRAINING.md to reproduce checks. Smoke checkpoints/metrics live under ignored `ml/outputs/` and are clearly named `smoke-*`.

## End-user acceptance recheck

- Exercised the running UI with the synthetic QA account: wrong-password rejection, successful repeated-click login, invalid CGPA rejection, repeated profile save, empty resume validation, repeated resume analysis, quiz navigation/start/submission, history, dashboard, self-assessment, library search and coding practice.
- A quiz containing one deliberately wrong answer scored 75%, with the correct explanation; only one quiz record appeared after repeated submission.
- A resume containing Python and SQL against a Python/SQL/Docker job scored 67%, with Docker listed as missing; only one review was saved after the tested double-click.
- Found and fixed a real interview metadata collision: interview type previously overwrote record category, breaking history labels/dashboard counts. Serialization now reserves record metadata, exposes interview_type separately, and supports old saved sessions. Regression coverage added.
- Strengthened quiz submission with an atomic pending-to-completed update, locked overlapping fullscreen requests, added password confirmation, and prevented whitespace-only registration names.
- Added seven frontend regression tests: password confirmation mismatch, pending-login double-click prevention, media start/mute/floating preview/cleanup, late-permission cleanup after navigation, denied-permission recovery, focus-event deduplication/pause, and fullscreen request locking.
- Docker became available during this recheck. Built the local runner image and verified real browser-to-API-to-container execution: correct balanced-bracket solution 5/5; constant-False solution 2/5. Earlier Docker unavailability above is resolved. This is a functional execution check, not a hostile-code security audit.
- Patched the newly installed test tooling; npm audit reports zero known vulnerabilities at this check.
- Floating camera preview is now implemented; earlier approval-review unavailability was temporary and the edit was subsequently approved/applied.
- Physical camera/microphone capture and recording remain a manual permission/hardware acceptance check. Unit tests use mock devices and do not activate hardware.


## Qwen update: 24 November 2026

- Installed qwen2.5:1.5b after qwen3:4b-instruct was rejected by the existing Ollama (HTTP 412). Authenticated status confirms Qwen is ready.
- Backend/data suite: 13 passed; frontend: 9 passed including coach double submission and error recovery; TypeScript/Vite production build passed.
- Shared Qwen interviews returned a question and schema-valid feedback; a coaching request returned in 3.48 seconds after model warmup. These are individual local measurements, not benchmarks.
- Tiny random Qwen-shaped fixture trained one epoch with gradient accumulation 3 and checkpointing enabled (validation loss 4.0115). This validates code flow only, not pretrained Qwen adaptation or GPU QLoRA memory fit.
- Four public sources downloaded at 100 rows each. Exact revisions and purposes are in qwen-dataset-snapshots.json. All remain unreviewed. Coding, conversation and resume schemas inspected; no training approval inferred.
- Quality failures observed: small Qwen initially over-scored an unrelated technical answer, ignored Hinglish instructions, and produced an incorrect binary-search walkthrough. Tightened task/language/relevance prompts, but prompts are not correctness guarantees. A subsequent off-topic answer was recognized; its depth score still exceeded the requested cap. Human-labelled relevance/feedback data, multilingual examples and algorithmic verification are priority dataset work. Do not present model scores as calibrated assessments.
- Model outputs can reach the token cap; concise-response guidance was added. No real model fine-tuning, quality certification, benchmark sweep, or GGUF export has been completed.


## Laptop training and continuity, 25 November 2026
See GPU_VALIDATION.md for successful real-GPU smoke/stability/reload tests. Decision rationale is expanded in DECISION_EVIDENCE.md; PROJECT_CONTEXT.md and history/CHAT_RECORD.jsonl preserve current state and decision-relevant user requests. Original historical browser checks above were not rerun as part of GPU setup.

## Placement pilot and session handling - 25 November 2026

Completed 68-example, two-epoch domain pilot; 17 validation and 17 held-out test cases. Candidate rejected for promotion: 0.1053% loss improvement, 10/17 narrow diagnostics with documented false positives. Full qualitative review and evidence are in PLACEMENT_PILOT_REPORT.md.

Session-expiry fix: frontend 12 tests and production build passed. Backend/data 13 tests and frozen-weight/reload two tests passed. Additional training-data boundary tests passed (2): oversized targets rejected without silent truncation; unreviewed examples rejected. Pilot split/arithmetic/SQL audit passed; all 13,600 pack hashes and source option mappings passed; answer-position audit matches regenerated packs. No bulk review approval. API health and frontend HTTP reachability passed; no new physical-device acceptance claimed.

## Voice interviews and timed coding - 25 November 2026

Backend 15 tests and frontend 20 tests passed; TypeScript/Vite build passed after the final controlled-session media guard. The final build fixed a TypeScript ref-narrowing diagnostic without changing guard semantics. Exporter now writes canonical UTF-8 bytes to prevent Windows newline translation invalidating its SHA256; public catalogue hash and 322-row count verified. Continuity IDs remain unique. Detailed acceptance and limitations: VOICE_CODING_VALIDATION.md. Real Docker generated challenge passed 7/7; refresh preserved question, draft and deadline. Real local Qwen typed-fallback interview completed and saved feedback. Camera preview and mic level observed; devices explicitly stopped. Human voice recognition accuracy remains a manual check. Updated app services restarted and both health and frontend HTTP checks passed.
