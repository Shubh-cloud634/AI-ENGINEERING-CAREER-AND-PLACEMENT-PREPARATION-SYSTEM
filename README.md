# Placement Studio

A modular, local-first placement preparation application built from the supplied chat references. The product runs without a commercial LLM API key. Ollama handles interviews; independent research pipelines implement Track B (LoRA/QLoRA) and Track C (from-scratch Transformer).

## Run on Windows

Dependencies have been installed in this workspace. From PowerShell:

```powershell
cd E:\Major-1
.\scripts\start.ps1 -SkipInstall
```

Open http://127.0.0.1:5173 and create your own account. API documentation: http://127.0.0.1:8000/docs. Stop with `scripts/stop.ps1`. If dependencies are missing, run `scripts/start.ps1` without `-SkipInstall` (Python 3.14 and Node 20.19+ required for this setup). See [setup](docs/SETUP.md).

## Structure

```text
frontend/             React + TypeScript; independently composed feature pages
  src/modules/        Auth, Dashboard, Resumes, Interviews, Quizzes, Coding,
                      Assessment, Library, History, Profile, Research
  src/components/     Shared UI primitives and data-loading helper
backend/              FastAPI, SQLAlchemy, Argon2, persistent local SQLite
  app/modules/        Independent feature routers
  app/security.py     Session verification, authorization, hashing, rate limits
  tests/              API behavior and security regression tests
ml/
  common/             Dataset inspection, provenance checks, grouped splits
  track_b/            Assistant-token LoRA training; optional CUDA QLoRA
  track_c/            BPE tokenizer, custom Transformer, training, generation
  career/             Structured skills-to-role neural classifier experiment
  tests/              Dataset split and causal-model tests
data/
  knowledge/          Original learning notes and cited references
  samples/            Small original fixtures, for pipeline smoke tests only
docs/                 Setup, decisions, requirements, report, model/data notes
infra/runner/         Restricted Docker execution image for Python challenges
scripts/              Start/stop, Ollama check, local admin provisioning, smoke test
```

## What works

- Registration, sign-in/out, password changes, Argon2id hashing, hashed opaque session tokens, HttpOnly cookies, CSRF checks, role checks and record ownership.
- Student profile, self-ratings, activity history, JSON export, and individual record deletion.
- PDF/DOCX/TXT parsing; skill-evidence extraction, resume/JD coverage and learning recommendations.
- Persisted Ollama interviews with adaptive follow-ups and schema-validated feedback.
- Four topics with four original MCQs each; server-side answer keys and explanations.
- Python challenges behind a restricted Docker runner; execution fails closed if Docker is unavailable.
- Local keyword learning-note retrieval, evidence-separated dashboard and role skill coverage.
- Executable B/C model research pipelines, a career classifier and provenance-aware data preparation.

## Important boundaries

This is a local development application, not a public deployment. It does not ship a trained specialist model, claim a useful language model from smoke training, or claim hiring predictions. The original report references Android/Firebase; this delivery follows the newer web/frontend/backend request. Original report photographs were not attached, only their filenames and a textual summary.

Local text interviews are implemented. Browser speech recognition and read-aloud are implemented; private local ASR/TTS remain future integrations. Browser speech may use an online provider. Resume matching is keyword coverage, not semantic matching or an ATS prediction. The library is keyword retrieval, not vector RAG. The coding runner is suitable for trusted local development; public hostile-code execution needs a separate hardened worker/VM and queue.

Read [the decision catalog](docs/DECISIONS.md), [requirement mapping](docs/REQUIREMENTS.md), [training guide](docs/TRAINING.md), [project report](docs/PROJECT_REPORT.md) and [verification results](docs/VERIFICATION.md).

Live interview tools: camera/microphone preview and metering, optional local recording, fullscreen, countdown, and focus-change logs. See [the live interview guide](docs/LIVE_INTERVIEW.md). Devices start only on user action; media is never uploaded.


### Qwen update
The default AI runtime is now `qwen2.5:1.5b`. Run `./scripts/setup-ollama.ps1 -Pull`, then restart the app. Qwen coaching panels support resume, coding, quiz, interview and study questions in English/Hindi/Hinglish. See [Qwen training and dataset plan](docs/QWEN_PLAN.md). Public samples remain unreviewed; no production fine-tuning has been performed.


### Question bank
[17 category packs with 800 questions each](data/question-packs/README.md) are available in CSV/JSONL. They are review candidates, not automatically approved fine-tuning data. See [dataset acquisition report](docs/DATASET_EXPANSION.md).


### Current handoff and laptop training
Read [PROJECT_CONTEXT](docs/PROJECT_CONTEXT.md) before continuing. [Detailed decision evidence](docs/DECISION_EVIDENCE.md), [conversation continuity](docs/history/README.md), and [measured GPU results](docs/GPU_VALIDATION.md) record what is implemented, why, and what remains. Real head-adapter training fits the tested RTX 3050 configuration; this is not a claim of completed domain fine-tuning.

### Placement pilot result (25 November 2026)
A separate 102-example editorial pilot was trained locally (68 training, 17 validation, 17 test). The adapter failed release checks and has not replaced Ollama. See [paired evaluation and qualitative findings](docs/PLACEMENT_PILOT_REPORT.md). Bulk review packs remain unapproved for training.

### Voice interviews and timed coding
Mock interviews now read questions aloud and capture editable spoken-answer transcripts. Both interview and coding Start actions request fullscreen and local camera/mic monitoring. Coding offers 322 tasks (32 families with 10 variants plus two originals), topic-based random selection and server-owned deadlines. See [guide](docs/LIVE_INTERVIEW.md), [catalogue](data/coding-practice/README.md), and [validation](docs/VOICE_CODING_VALIDATION.md).
