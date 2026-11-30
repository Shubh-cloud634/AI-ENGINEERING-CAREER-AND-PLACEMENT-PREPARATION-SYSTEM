# Decision evidence and rationale

Maintained 25 November 2026. This expands ADR-001 through ADR-028. Historical validation refers to saved reports and is not claimed to have been rerun today. Current GPU run details are in GPU_VALIDATION.md. Every quality limitation is part of the decision, not a hidden exception.

## ADR-001: Local web app

**Reason and constraints:** The latest request called for frontend/backend directories; older reference text proposed Android/Firebase. A browser UI also supports camera and fullscreen on the laptop.

**Alternatives:** Native Android would satisfy the old report but not the latest requested structure.

**Implementation:** frontend/src/App.tsx; backend/app/main.py; docs/PROJECT_REPORT.md

**Validation evidence:** Historical app/browser checks: docs/VERIFICATION.md. Native Android was not built.

**Limits and revisit trigger:** Local deployment only; do not describe the result as an Android application.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-002: Domain module boundaries

**Reason and constraints:** Independent interview, resume, coding and profile modules keep features testable and avoid one monolithic page. Shared identity and AI boundaries reduce inconsistent enforcement.

**Alternatives:** One large route/component would be quicker initially but harder to test and change.

**Implementation:** frontend/src/modules; backend/app/modules; backend/app/ai.py

**Validation evidence:** Source structure and API/frontend regression suites; see VERIFICATION.md.

**Limits and revisit trigger:** Shared helpers can become coupled; keep domain rules inside modules.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-003: React/Vite/TypeScript

**Reason and constraints:** Private authenticated dashboard has no demonstrated server-rendering or SEO requirement. Separate FastAPI already owns business logic.

**Alternatives:** Next.js adds another server layer; plain JavaScript weakens compile-time contracts.

**Implementation:** frontend/package.json; frontend/src

**Validation evidence:** TypeScript/Vite build passed on 24 November; recorded in VERIFICATION.md.

**Limits and revisit trigger:** Development server is not a production deployment; reverse proxy/TLS remain deployment work.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-004: SQLite behind SQLAlchemy

**Reason and constraints:** Single-user local setup should run without a separate DB service. ORM isolates storage access.

**Alternatives:** PostgreSQL is appropriate for concurrent hosted use but adds setup and migration work.

**Implementation:** backend/app/db.py; backend/app/config.py

**Validation evidence:** Historical persistence and ownership API tests; SQLite tests do not prove PostgreSQL compatibility.

**Limits and revisit trigger:** Concurrent/multi-instance scaling and schema migrations need explicit work.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-005: Original Llama runtime

**Reason and constraints:** Existing Llama model avoided an initial model download and gave an Ollama integration baseline.

**Alternatives:** Downloading Qwen initially was unnecessary before the user changed the model requirement.

**Implementation:** Historical config; superseded by ADR-023

**Validation evidence:** Historical real Llama interview check in VERIFICATION.md.

**Limits and revisit trigger:** Superseded for current default; retaining the installed old model does not mean it is still used.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-006: Separate research tracks

**Reason and constraints:** Plan B adapts pretrained models; Plan C constructs a tiny decoder. Neither belongs in a web request.

**Alternatives:** Inline training could block API requests and exhaust device memory.

**Implementation:** ml/track_b; ml/track_c

**Validation evidence:** Tiny research smoke metrics; not domain-quality results.

**Limits and revisit trigger:** Track C remains a research prototype. Laptop profile now uses head LoRA under ADR-026.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-007: Transparent resume coverage

**Reason and constraints:** No calibrated ATS model or hiring labels exist. Recognized-skill coverage is inspectable and null when there is no meaningful denominator.

**Alternatives:** A generated percentage could sound authoritative without evidence.

**Implementation:** backend/app/modules/resumes.py

**Validation evidence:** Historical known-input coverage and missing-skill tests.

**Limits and revisit trigger:** Keyword coverage misses synonyms/context and is not an employability score.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-008: Server-graded curated quizzes

**Reason and constraints:** Measured results need stable answer keys and protection against client answer manipulation.

**Alternatives:** Generated MCQs are useful candidates but require review before grading.

**Implementation:** backend/app/modules/quizzes.py

**Validation evidence:** Answer-key leakage and repeat-submission tests in backend/tests/test_api.py.

**Limits and revisit trigger:** Large downloaded question packs have not replaced the small live bank.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-009: Opaque sessions and Argon2id

**Reason and constraints:** Revocation and password protection are needed; cookie sessions avoid storing bearer tokens in localStorage.

**Alternatives:** JWTs add revocation complexity; reversible password storage is unacceptable.

**Implementation:** backend/app/security.py; backend/app/modules/auth.py

**Validation evidence:** Hash, cookie, CSRF, logout/password-change tests in backend/tests/test_api.py.

**Limits and revisit trigger:** Local HTTP config needs secure cookies/TLS for hosted deployment; no independent penetration audit claimed.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-010: Server-side authorization

**Reason and constraints:** Hiding UI buttons cannot prevent unauthorized API access. Every user record must be checked by owner.

**Alternatives:** Client-only permissions are insufficient.

**Implementation:** backend/app/records.py; backend/app/security.py

**Validation evidence:** Cross-owner and admin-role denial tests.

**Limits and revisit trigger:** New routes must retain ownership checks; tests cover existing boundaries, not all hypothetical attacks.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-011: Bounded resume parsing

**Reason and constraints:** Parse only supported formats with explicit size/expansion limits and store necessary text.

**Alternatives:** Keeping arbitrary uploads would increase storage and parsing exposure.

**Implementation:** backend/app/modules/resumes.py

**Validation evidence:** Unsupported, invalid and oversized upload tests.

**Limits and revisit trigger:** OCR and arbitrary document fidelity are not implemented.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-012: Docker coding runner

**Reason and constraints:** User code should execute outside the API process with restricted privileges/resources.

**Alternatives:** Host execution directly risks application/system state.

**Implementation:** backend/app/modules/coding.py; infra/runner/Dockerfile

**Validation evidence:** Historical real Docker correct/incorrect submissions and limits checks.

**Limits and revisit trigger:** Containers are not a complete hostile multi-tenant sandbox; public hosting needs stronger isolation.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-013: Separate self-rating and measured results

**Reason and constraints:** Confidence, quiz correctness and AI feedback have different meanings and calibration.

**Alternatives:** A blended opaque score would hide uncertainty and mislead progress tracking.

**Implementation:** Dashboard/Assessment modules; backend knowledge/profile routes

**Validation evidence:** Historical dashboard checks and separate recorded quiz/self-rating data.

**Limits and revisit trigger:** Do not convert formative AI scores into hiring or readiness guarantees.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-014: Local keyword retrieval

**Reason and constraints:** Small original learning notes do not require an embedding service or vector database.

**Alternatives:** RAG/vector infrastructure adds dependency and evaluation work before a demonstrated need.

**Implementation:** data/knowledge; library module

**Validation evidence:** Historical exact-topic and empty-search UI checks.

**Limits and revisit trigger:** Semantic retrieval/RAG remains unimplemented.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-015: No unnecessary reverse engineering

**Reason and constraints:** Documented APIs were sufficient to implement the requested behaviors.

**Alternatives:** Reconstructing competitor artifacts adds unnecessary scope and does not validate this design.

**Implementation:** Ollama API adapter and primary-source links

**Validation evidence:** Implementation uses source/API contracts; no reverse-engineering claim.

**Limits and revisit trigger:** A specific future interoperability problem may justify revisiting this decision.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-016: Report historical claims honestly

**Reason and constraints:** User-provided timeline and report text are requirements, not execution evidence.

**Alternatives:** Copying proposed completion statements would misrepresent the work.

**Implementation:** docs/PROJECT_REPORT.md; docs/references

**Validation evidence:** Report separates supplied proposal from actual implementation/testing.

**Limits and revisit trigger:** Original image contents were not available merely from filenames.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-017: No automatic student-data training

**Reason and constraints:** Private app content is not automatically a permitted/reviewed training corpus. Dataset quality and provenance need an explicit gate.

**Alternatives:** Training directly from all history risks personal data and incorrect labels.

**Implementation:** ml/common/prepare.py; dataset review flags

**Validation evidence:** Data preparation test rejects unreviewed/malformed records.

**Limits and revisit trigger:** Review flag is a process marker, not proof of legal or label correctness.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-018: Text interview with optional read-aloud

**Reason and constraints:** Local text inference was the implemented model interface. Browser synthesis adds optional playback.

**Alternatives:** Speech transcription/TTS pipelines need separate models, device tests and integration.

**Implementation:** frontend interview modules

**Validation evidence:** Historical text interview checks; physical device testing remains user-dependent.

**Limits and revisit trigger:** Partially extended by ADR-021: mic/camera controls exist, but speech-to-text is still absent.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-019: Tiny decoder research architecture

**Reason and constraints:** RoPE, RMSNorm and SwiGLU align the scratch research track with the supplied plan.

**Alternatives:** Training a useful model from scratch requires a much larger reviewed corpus and compute.

**Implementation:** ml/track_c

**Validation evidence:** Causality/gradient/generation unit tests and tiny training smoke.

**Limits and revisit trigger:** No benchmark-quality language ability claimed.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-020: Optional career classifier

**Reason and constraints:** Real reviewed career labels are unavailable; deterministic skill gaps remain live.

**Alternatives:** Shipping an uncalibrated neural recommendation as a decision would overstate evidence.

**Implementation:** ml/career/train.py

**Validation evidence:** Research implementation and separate documented data prerequisites.

**Limits and revisit trigger:** No automated hiring or definitive career prediction.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-021: Opt-in local media

**Reason and constraints:** User requested camera/microphone controls for practice. Keep capture explicit and browser-local.

**Alternatives:** Uploading recordings introduces storage/privacy requirements not requested.

**Implementation:** InterviewMonitor.tsx; LIVE_INTERVIEW.md

**Validation evidence:** Mock device cleanup/permission/toggle tests; physical hardware not certified.

**Limits and revisit trigger:** No transcription, emotion recognition or camera-based competence scoring.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-022: Neutral fullscreen/focus events

**Reason and constraints:** User requested window switching/fullscreen monitoring; events can support self-review without pretending to observe other windows.

**Alternatives:** Cheating verdicts or blocking Escape would overstate browser capabilities.

**Implementation:** InterviewSessionTools.tsx

**Validation evidence:** Deduplication, timer and repeated fullscreen request tests.

**Limits and revisit trigger:** Events cannot establish attention, intent or misconduct.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-023: Shared compatible Qwen

**Reason and constraints:** User explicitly changed the model requirement. Qwen3 download returned 412 on existing Ollama; Qwen2.5 1.5B is compatible and smaller.

**Alternatives:** Upgrade runtime and use Qwen3 later; keep Llama only as historical baseline.

**Implementation:** backend/app/ai.py; coach.py; QwenCoach.tsx

**Validation evidence:** Real Qwen question/feedback and coach requests worked. Tests also observed language, reasoning and grading errors.

**Limits and revisit trigger:** Prompts do not guarantee truth or calibration; installed baseline remains live until a candidate passes evaluation.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-024: Balanced review packs

**Reason and constraints:** User clarified 800-1,000 per category. Deliver 800 across 17 declared categories with provenance and answer availability.

**Alternatives:** Counting all downloaded rows would not prove category coverage; fabricating verified answers would be misleading.

**Implementation:** data/question-packs; download_catalog.py; build_question_packs.py

**Validation evidence:** verification.json: 13,600 rows, zero normalized exact question duplicates, hash/MCQ/sequence checks.

**Limits and revisit trigger:** Many scenario variants share templates; reference answers unverified; 59,046 raw rows are not all usable training data.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-025: Full-head-only option

**Reason and constraints:** Interpret last layer as lm_head. Shared embedding/output weights must be separated to avoid changing frozen input embeddings.

**Alternatives:** Last decoder block is a different interpretation; updating tied weights silently violates frozen embeddings.

**Implementation:** ml/track_b/freeze.py; HEAD_ONLY_TRAINING.md

**Validation evidence:** Regression: initial logits preserved; only head changes; reload keeps weights untied.

**Limits and revisit trigger:** 233,373,696 trainable weights make this expensive on 4 GB VRAM; laptop profile superseded by ADR-026.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-026: Head LoRA with NF4 frozen base

**Reason and constraints:** Rank 4 adds 613,888 trainable weights while preserving last-layer-only adaptation. Quantization reduces frozen backbone storage; no input gradients are needed.

**Alternatives:** Full-head training has large optimizer state. Attention LoRA can be useful but would change the agreed adaptation scope. CPU is slower fallback; 0.5B is smaller alternative.

**Implementation:** train.py --mode head-lora; train-laptop.ps1; .gpuvenv

**Validation evidence:** Head-adapter update/reload tests passed. Real GPU 2-example run allocated 1991.928 MiB; larger fixture status in GPU_VALIDATION.md.

**Limits and revisit trigger:** Tied-base PEFT adapter must not be merged blindly. Short-fixture fit is not full-dataset quality or long-context feasibility.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-027: Verified resumable CUDA dependency setup

**Reason and constraints:** Existing Torch was CPU-only, while ordinary large downloads stalled. Save ranged chunks and verify the complete official wheel hash before installing.

**Alternatives:** Repeated full downloads lost progress; installing an unverified partial wheel would fail integrity and cannot establish a working environment.

**Implementation:** scripts/download_cuda_torch.py; scripts/setup-gpu.ps1

**Validation evidence:** Torch 2.8.0+cu128 official SHA256 0ad925202387f4e7314302a1b4f8860fa824357f9b1466d7992bf276370ebcff; GPU detected; pip check passed.

**Limits and revisit trigger:** Download cache uses disk; installer is specifically Windows x64/Python 3.12, not a portable Linux script.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-028: Explicit continuity record

**Reason and constraints:** User requested persistent chat/decision context. Separate current state, chronological requests and decision evidence so older choices do not silently overwrite newer ones.

**Alternatives:** A single vague summary loses validation status; a fabricated full transcript is worse than a labelled partial record.

**Implementation:** AGENTS.md; PROJECT_CONTEXT.md; history/CHAT_RECORD.jsonl

**Validation evidence:** Record format and file references checked at final handoff.

**Limits and revisit trigger:** Cannot recover unavailable verbatim turns or guarantee automatic reading outside this repository; never log secrets.

**Rollback:** Retain the prior working configuration/checkpoint; apply a deliberate change at the module boundary. Never discard user records or promote a training candidate automatically.

## ADR-029: Separate reviewed pilot and reversible MCQ balancing

**Status/date:** Implemented, 25 November 2026.

**Reason and constraints:** Source sampling exposed incorrect reference answers and severe option-position bias. Volume alone is not sufficient supervision.

**Alternatives:** Bulk automatic approval would train known errors; discarding all public material would lose useful review prompts.

**Implementation:** data/curated-pilot-v1 has 102 individually authored targets; build_question_packs.py balances shuffled options and stores source mappings. Bulk flags remain false.

**Validation evidence:** audit.json verifies split structure and executable targets; verification.json verifies 13,600 records and mapping integrity; answer-position-audit.json records counts.

**Limits and revisit trigger:** Assistant editorial review is not independent human annotation; source correctness and semantic leakage need further review.

**Rollback:** Regenerate derived options from raw sources; retain old manifests when changing datasets. Do not train unreviewed records.

## ADR-030: Reject target truncation

**Status/date:** Implemented, 25 November 2026.

**Reason and constraints:** Small laptop contexts can silently remove the supervised answer and corrupt the intended training task.

**Alternatives:** Silent truncation loses targets; increasing every context automatically risks GPU memory exhaustion.

**Implementation:** ml/track_b/train.py rejects oversized examples with row ID and required token count.

**Validation evidence:** The complete 68/17 pilot fits context 256 and completed two epochs; regression tests cover overflow and unreviewed rows.

**Limits and revisit trigger:** Future longer examples need editorial splitting or a separately measured context budget.

**Rollback:** Adjust reviewed examples or explicit context after memory validation; never silently remove targets.

## ADR-031: Reject pilot promotion after paired evaluation

**Status/date:** Implemented, 25 November 2026.

**Reason and constraints:** User requested laptop training, which is now demonstrated; releasing a weak adapter would misrepresent quality.

**Alternatives:** Automatic deployment after a successful optimizer run ignores answer correctness; changing the agreed trainable layers silently violates scope.

**Implementation:** evaluate_pilot.py compares identical frozen base and adapter on 17 held-out tasks; saved artifacts remain separate from Ollama.

**Validation evidence:** Loss improves only 0.1053%, diagnostics stay 10/17, and qualitative inspection finds fabricated-experience advice and SQL errors. See PLACEMENT_PILOT_REPORT.md.

**Limits and revisit trigger:** Keyword diagnostics have false positives; 17 examples cannot estimate domain performance. This inspected set must not become a repeated optimization target.

**Rollback:** Live baseline remains unchanged. A future candidate needs fresh independently reviewed evaluation and explicit validated export.

## ADR-032: Session expiry tied to the requesting session

**Status/date:** Implemented, 25 November 2026.

**Reason and constraints:** Expired protected requests should return users to sign-in, but an old response must not invalidate a newer login.

**Alternatives:** Redirecting every 401 conflates invalid login credentials and expiry, and creates a stale-response race.

**Implementation:** api.ts snapshots the CSRF identity and emits expiry only for the current protected session; App handles the event and displays a message.

**Validation evidence:** session-expiry.test.tsx covers real App transition, stale 401 and wrong credentials. Frontend 12 tests and production build passed.

**Limits and revisit trigger:** Browser-local state is not an authorization boundary; backend cookies and ownership checks remain authoritative.

**Rollback:** Revert the UI listener independently of backend session controls if needed; refresh remains fallback.

## ADR-033: Browser voice interview over local Qwen

**Status/date:** Implemented, 25 November 2026.

**Context and rationale:** Extend ADR-018: user now requests spoken questions and spoken answers. Qwen2.5 text inference does not itself transcribe audio.

**Alternatives considered:** Local Whisper would add a separate model/runtime and hardware load; browser speech supports a small frontend integration but has provider/network dependencies.

**Implementation:** VoiceAnswer.tsx speaks questions then starts bounded recognition; final segments append to editable transcript. User explicitly submits reviewed text through the existing interview API; language is validated/persisted.

**Validation:** Speech lifecycle and actual page submission tests pass; real typed-fallback Qwen feedback saved. Speech accuracy with a human microphone remains unvalidated.

**Limitations and revisit trigger:** Provider privacy is disclosed; preview mute is not recognition mute. Hindi/Hinglish quality varies. Do not claim offline voice.

**Rollback:** Disable Voice mode to use the existing text pipeline without changing Ollama.

## ADR-034: Shared session monitoring and start-triggered fullscreen

**Status/date:** Implemented, 25 November 2026.

**Context and rationale:** Extend ADR-021/022 to interviews and coding. Fullscreen needs the Start click activation, and monitoring must follow the actual session lifecycle.

**Alternatives considered:** Keeping an independent manual timer does not synchronize monitoring with practice; attempting fullscreen only after model generation loses user activation.

**Implementation:** PracticeEnvironment requests fullscreen before network awaits, logs focus locally and composes InterviewMonitor. Explicit cancellation, late-permission rejection and controlled completion guards protect cleanup.

**Validation:** StrictMode, cancellation and completion regression tests; browser countdown, fullscreen recovery, device preview/audio-level observation and explicit stop.

**Limitations and revisit trigger:** Browser can deny fullscreen/device access. Focus is not a cheating detector. Physical transcription and recording quality still need manual acceptance.

**Rollback:** Use the text/editor fallback and stop devices; old standalone session tools remain in source.

## ADR-035: 322 executable coding variants with honest family counts

**Status/date:** Implemented, 25 November 2026.

**Context and rationale:** Unverified downloaded answers cannot safely become graded coding exercises merely to meet a volume target.

**Alternatives considered:** Importing all CodeAlpaca prompts lacks reliable tests and includes known reference errors; relabelling variants as distinct algorithms overstates coverage.

**Implementation:** 32 original parameterized families x10 plus2 existing tasks; 11 topics,322 IDs,2389 server-only test cases, public export with provenance/hash.

**Validation:** Catalogue count/uniqueness/answer-key absence tests and independent edge checks; one real generated problem passed7/7 in Docker.

**Limitations and revisit trigger:** Variants share algorithms; no independent expert review and no claim all2389cases ran in real containers. More algorithm families can replace variants later.

**Rollback:** Regenerate the export from versioned source; maintain stable problem IDs for saved attempts.

## ADR-036: Server-owned timed random coding attempts

**Status/date:** Implemented, 25 November 2026.

**Context and rationale:** Question-dependent timing must survive refresh and not trust the browser countdown.

**Alternatives considered:** A client-only timer resets on navigation and can be bypassed. Strict proctoring is outside a self-practice product.

**Implementation:** Persist owner/problem/deadline; prefer unseen recent questions by topic; serialize starts in one process, claim run token atomically and refuse late/mismatched submissions. Restore active attempts and tab-local code drafts.

**Validation:** Backend owner/deadline/problem checks pass; frontend double start and expiry tests pass; browser refresh kept question/draft and continued timer.

**Limitations and revisit trigger:** Single-process startup lock is not a multi-worker DB constraint. Timely submitted runs may finish after deadline; tab drafts can be cleared by browser.

**Rollback:** End attempt then choose another topic; retain history and code, do not change prior results.
