# Decision catalog

Current rationale/evidence: [DECISION_EVIDENCE.md](DECISION_EVIDENCE.md). Latest handoff: [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md). ADR-005 is superseded by ADR-023; ADR-018 is extended by ADR-021; ADR-025 remains an optional mode while ADR-026 is the laptop profile. Historical entries below are retained, not all current defaults.

Each entry states why the choice was made, where it lives, and its current limitation. Date: 27 October 2026.

| ID | Decision and rationale | Implementation and tradeoff |
|---|---|---|
| ADR-001 | Deliver a local web application. The latest request explicitly asks for frontend/backend folders; the supplied chat proposes web, while the older report says Kotlin/Firebase. | React frontend + FastAPI backend. Android and Firebase are not silently claimed as implemented. API can support an Android client later. |
| ADR-002 | Separate domain modules and compose only at the application entry point. | `frontend/src/modules`, `backend/app/modules`, `App.tsx`, `main.py`. Shared auth/data helpers avoid duplicated controls. |
| ADR-003 | Use React/Vite + TypeScript instead of Next.js. This private dashboard does not need SSR or SEO, and FastAPI already owns server behavior. | Independent typed frontend, Vite development proxy and reproducible build. Hosting later needs a reverse proxy/static server. |
| ADR-004 | Use SQLite for a zero-service local setup; preserve a SQLAlchemy database boundary. | Persistent local file, SQLAlchemy models. PostgreSQL needs its driver, migrations and deployment configuration before migration. |
| ADR-005 | Reuse the existing Ollama `llama3.1:8b` instead of downloading another large model. | Backend adapter, readiness endpoint, per-process generation gate, timeout. Existing installed version rejects schema objects, so JSON mode plus server validation is used. |
| ADR-006 | Keep B and C as distinct research pipelines, outside request handling. | `ml/track_b` uses PEFT adapters; `ml/track_c` owns tokenizer/model/training. Neither silently replaces the working interview model. |
| ADR-007 | Prefer transparent rules where there is no trained, calibrated model. | Resume skill coverage = matched recognized required skills / all recognized required skills. No recognized skills produces null, not a misleading zero. Evidence is shown; no ATS or placement guarantee. |
| ADR-008 | Use a curated quiz bank with authoritative server-side grading. | Answer keys never appear in an unanswered quiz payload. Submission completes the pending record once. No unvalidated generated MCQs. |
| ADR-009 | Use opaque revocable cookie sessions rather than browser-stored JWTs. | Random token, SHA-256 token digest in DB, HttpOnly/SameSite cookies, CSRF token in memory. Passwords use Argon2id, not reversible encryption or plain SHA hashing. |
| ADR-010 | Enforce authorization at each data boundary. | Owner-filtered records, admin dependency, student-only public registration. Tests attempt cross-user reads/deletes and admin access. |
| ADR-011 | Parse uploads in memory and store only needed text. | PDF/DOCX/TXT, 2 MB file limit, 20 PDF pages, DOCX expansion limit. Scanned PDF OCR is not implemented. File-type/parse errors are explicit. |
| ADR-012 | Use a Docker execution adapter and fail closed when unavailable. | Candidate Python never runs in the API interpreter. Non-root/no-network/read-only/resource-limited containers. Public adversarial execution still requires stronger isolation. |
| ADR-013 | Keep self-confidence and observed performance separate. | Dashboard shows self-rating versus quiz averages. AI coaching scores are labelled uncalibrated and excluded from measured quiz averages. |
| ADR-014 | Begin with local keyword retrieval. | Original knowledge notes under data/knowledge. Vector embeddings and RAG are future upgrades, not disguised by a UI label. |
| ADR-015 | Do not copy or reverse engineer a competitor without a concrete technical need. | The documented Ollama API and standard open-source interfaces satisfy this implementation. No shipped-artifact behavior needed REA; no competitor code/assets copied. |
| ADR-016 | Treat supplied progress-report language as a proposal, not evidence of historical completion. | Report distinguishes the supplied Week 1â€“6 narrative, proposed Week 7â€“13 plan, and actual work/tests in this workspace. Original image content is unavailable. |
| ADR-017 | No automatic training on student content. | Dataset preparation requires review/provenance/license/group metadata. UI records remain private DB data. User-controlled export does not imply training consent. |
| ADR-018 | Start with text interviews; expose optional browser read-aloud transparently. | Browser speech synthesis only, with locality caveat. Whisper/Piper integration and microphone permissions remain out of scope for the current Ollama setup. |
| ADR-019 | Train Track C with RoPE, RMSNorm and SwiGLU to match the research plan. | Custom PyTorch causal model, tied embeddings, AdamW, cosine schedule, gradient clipping, validation perplexity and checkpoint resume. Small smoke fixtures cannot measure language competence. |
| ADR-020 | Keep the career classifier optional until real reviewed labels exist. | Dense/ReLU/dropout experiment with group-separated validation. Live role recommendations remain rule-based coverage. |

## References used for implementation

- Ollama chat API: https://docs.ollama.com/api/chat
- PEFT quick tour: https://huggingface.co/docs/peft/main/en/quicktour
- Qwen small baseline model card: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct

No paid inference service, model API key, hosted authentication provider, or external training-data upload is required by the application.

## Live interview additions

Camera/microphone preview and metering, opt-in browser-local recording, fullscreen, an adjustable timer, focus-change notices and a local session log are implemented. These are self-review controls, not automated proctoring or speech transcription. See LIVE_INTERVIEW.md. Modules: `InterviewMonitor.tsx` and `InterviewSessionTools.tsx`. Browser permissions require an explicit user action; media and focus logs are never sent to the backend.

ADR-021: Keep camera/microphone monitoring browser-local and opt-in. Explicit start/stop, muted preview, metering, bounded optional recording, URL/track/audio-context cleanup. No facial, emotional or hiring inference.

ADR-022: Record fullscreen/focus changes as neutral events during an active practice timer. Preserve Escape and normal browser controls, deduplicate away intervals, and never penalize or label events as cheating. Export logs only on user action.


## ADR-023: Shared Qwen generation (24 November 2026)
User requested Qwen for AI features. Centralize Ollama transport in backend/app/ai.py and reuse it for interviews and task-specific coaching. Keep measured scores and identity outside generation. Choose Qwen2.5 1.5B for the inspected 4 GB GPU and existing Ollama compatibility; Qwen3 pull failed with HTTP 412. Add bounded revision-pinned dataset sampling and memory-saving gradient accumulation/checkpointing. See QWEN_PLAN.md for sources, review gates and evaluation before promotion. No model is claimed fine-tuned.


## ADR-024: Balanced placement question review packs
User requested 800-1,000 questions per category. Build 17 packs at 800 each from revision-pinned public data and original scenario variants. Keep reference-answer presence, provenance and template-family groups explicit. Exclude benchmarks and unlicensed HR source from packs; all reviewed flags remain false. Preserve source cards and licenses. Use CodeAlpaca after expanded OpenCodeInstruct downloads repeatedly timed out. See DATASET_EXPANSION.md and data/question-packs/README.md.


## ADR-025: Freeze backbone; train output head only
User requested only the final layer be trainable. Interpret final layer as lm_head and make head-only the default training mode. Untie cloned output weights from the input embeddings before freezing, preserving initial predictions. Keep all transformer parameters frozen and optimize only output-head parameters. Save full untied checkpoints; reject QLoRA/checkpointing flags in this mode. Document the substantial 233M-weight head memory cost and leave LoRA available explicitly. See HEAD_ONLY_TRAINING.md.


## ADR-026: Laptop-sized last-layer adaptation
Use a rank-4 lm_head LoRA adapter over a frozen NF4 backbone as the laptop profile. This replaces full-head updates in that profile, reducing trainable weights from 233,373,696 to 613,888. Isolate CUDA dependencies in .gpuvenv; do not enable tied adapter updates or input gradients. Keep head-only as an explicit alternative. Save/reload adapters without merging into tied embeddings. Measure peak VRAM with a bounded real-model smoke before making fit claims. See LAPTOP_TRAINING.md.


## ADR-027: Verified resumable GPU setup
Use official wheel SHA-256 verification and resumable chunks after ordinary downloads stalled. Isolated Windows/Python 3.12 CUDA environment; see DECISION_EVIDENCE.md.

## ADR-028: Conversation and decision continuity
Maintain current handoff, explicit user-request records, source references and validation-linked rationale. Distinguish summaries from exact text; never invent missing turns or include secrets. Root AGENTS.md establishes the read/update workflow.

## Validated updates - 25 November 2026

### ADR-029: Separate reviewed pilot and reversible MCQ balancing

Source sampling exposed incorrect reference answers and severe option-position bias. Volume alone is not sufficient supervision. data/curated-pilot-v1 has 102 individually authored targets; build_question_packs.py balances shuffled options and stores source mappings. Bulk flags remain false. See DECISION_EVIDENCE.md and PLACEMENT_PILOT_REPORT.md.

### ADR-030: Reject target truncation

Small laptop contexts can silently remove the supervised answer and corrupt the intended training task. ml/track_b/train.py rejects oversized examples with row ID and required token count. See DECISION_EVIDENCE.md and PLACEMENT_PILOT_REPORT.md.

### ADR-031: Reject pilot promotion after paired evaluation

User requested laptop training, which is now demonstrated; releasing a weak adapter would misrepresent quality. evaluate_pilot.py compares identical frozen base and adapter on 17 held-out tasks; saved artifacts remain separate from Ollama. See DECISION_EVIDENCE.md and PLACEMENT_PILOT_REPORT.md.

### ADR-032: Session expiry tied to the requesting session

Expired protected requests should return users to sign-in, but an old response must not invalidate a newer login. api.ts snapshots the CSRF identity and emits expiry only for the current protected session; App handles the event and displays a message. See DECISION_EVIDENCE.md and PLACEMENT_PILOT_REPORT.md.

## ADR-033: Browser voice interview over local Qwen (25 November 2026)

Extend ADR-018: user now requests spoken questions and spoken answers. Qwen2.5 text inference does not itself transcribe audio. VoiceAnswer.tsx speaks questions then starts bounded recognition; final segments append to editable transcript. User explicitly submits reviewed text through the existing interview API; language is validated/persisted. Evidence and limitations: VOICE_CODING_VALIDATION.md.

## ADR-034: Shared session monitoring and start-triggered fullscreen (25 November 2026)

Extend ADR-021/022 to interviews and coding. Fullscreen needs the Start click activation, and monitoring must follow the actual session lifecycle. PracticeEnvironment requests fullscreen before network awaits, logs focus locally and composes InterviewMonitor. Explicit cancellation, late-permission rejection and controlled completion guards protect cleanup. Evidence and limitations: VOICE_CODING_VALIDATION.md.

## ADR-035: 322 executable coding variants with honest family counts (25 November 2026)

Unverified downloaded answers cannot safely become graded coding exercises merely to meet a volume target. 32 original parameterized families x10 plus2 existing tasks; 11 topics,322 IDs,2389 server-only test cases, public export with provenance/hash. Evidence and limitations: VOICE_CODING_VALIDATION.md.

## ADR-036: Server-owned timed random coding attempts (25 November 2026)

Question-dependent timing must survive refresh and not trust the browser countdown. Persist owner/problem/deadline; prefer unseen recent questions by topic; serialize starts in one process, claim run token atomically and refuse late/mismatched submissions. Restore active attempts and tab-local code drafts. Evidence and limitations: VOICE_CODING_VALIDATION.md.
