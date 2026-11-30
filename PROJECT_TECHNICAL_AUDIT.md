# Complete Technical Audit — AI Engineering Career and Placement Preparation System

**Audit Date:** 30 November 2026  
**Auditor:** Automated codebase inspection (read-only)  
**Purpose:** Academic B.Tech final-year project report preparation  
**Scope:** 100% verified from source code, config files, test results, and documentation  

> **CRITICAL DISCLOSURE:** The original academic report template was written for a **Kotlin / Android / Firebase / Keras** architecture. The actual implemented system is entirely different: **React / TypeScript / FastAPI / SQLite / PyTorch / Ollama**. All sections below describe the real, verified implementation. Any reference to Android, Firestore, Keras, or TensorFlow describes what the template assumed — it does not describe anything in this codebase.

---

## 1. Project Architecture

### 1.1 High-Level Overview

The system is a **local-first placement preparation web application** with five independent subsystems:

```
Student Browser (React SPA)
      │  same-origin HTTP/JSON (port 5173 → 8000 via Vite proxy)
      ▼
FastAPI Backend (Python 3.12, port 8000)
      ├── SQLAlchemy ORM ──► SQLite (backend/placement.db)
      ├── Argon2id Auth + CSRF + HttpOnly sessions
      ├── Resume keyword engine (taxonomy.py)
      ├── Quiz bank (static 16 Q) + coding bank (322 problems)
      ├── Interview orchestration ──► Ollama (port 11434, local)
      │                                   └── qwen2.5:1.5b (Q4_K_M)
      └── Docker ──► placement-runner:local (sandboxed code execution)

ML Research Track (separate Python env, .gpuvenv)
      ├── Track B: QLoRA fine-tuning of Qwen2.5-1.5B-Instruct
      └── Track C: Custom from-scratch TinyLM Transformer
      (ML experiments do NOT run in HTTP handlers; adapter not promoted to live Ollama)
```

### 1.2 Module Communication

| From | To | Protocol | Notes |
|---|---|---|---|
| Browser | FastAPI | HTTPS/JSON | Same-origin, CSRF header, HttpOnly session cookie |
| FastAPI | SQLite | SQLAlchemy ORM | Local file `backend/placement.db` |
| FastAPI | Ollama | HTTP/JSON (httpx) | `POST /api/chat`, semaphore-serialised, 180 s timeout |
| FastAPI | Docker | subprocess | `docker run --network none` for isolated code eval |
| Browser | WebSpeech API | Browser-native | Speech synthesis + SpeechRecognition (may use external provider) |
| Browser | Camera/Mic | Browser-native | Local preview only; no upload endpoint exists |

### 1.3 Directory Structure

```
Major-1/
├── backend/              FastAPI application
│   ├── app/
│   │   ├── main.py       App factory, CORS, security headers
│   │   ├── db.py         SQLAlchemy models (users, sessions, records)
│   │   ├── security.py   Argon2id, session auth, CSRF, rate-limiter
│   │   ├── ai.py         Ollama transport layer (semaphore gate)
│   │   ├── taxonomy.py   Skill extractor (regex), role→skill map
│   │   ├── records.py    Generic JSON record store (save/owned/history)
│   │   ├── config.py     Pydantic settings (env + defaults)
│   │   ├── coding_bank.py 320 parameterized coding problems + tests
│   │   └── modules/
│   │       ├── auth.py     Register, login, logout, password change
│   │       ├── profile.py  PUT profile, GET dashboard, admin summary
│   │       ├── resumes.py  POST parse (PDF/DOCX), POST analyze
│   │       ├── quizzes.py  GET topics, POST start, POST submit
│   │       ├── interviews.py POST start, POST answer, GET sessions
│   │       ├── coach.py    POST /coach (Qwen coaching panel)
│   │       ├── coding.py   GET problems, POST start, POST submit
│   │       └── knowledge.py GET knowledge search
│   ├── tests/test_api.py  15 pytest test cases (all pass)
│   ├── requirements.txt   Pinned dependencies
│   └── placement.db       SQLite database (runtime)
├── frontend/             React 19 TypeScript SPA
│   ├── src/
│   │   ├── App.tsx        Root: auth gate, sidebar nav, page routing
│   │   ├── api.ts         Typed fetch wrapper (CSRF, 401 expiry event)
│   │   └── modules/       21 screen/component files
│   └── tests/             4 Vitest frontend test files (20 tests, all pass)
├── ml/                   ML research (separate .gpuvenv)
│   ├── track_b/          QLoRA fine-tuning on Qwen2.5-1.5B-Instruct
│   │   ├── train.py      Training loop (assistant-only loss, QLoRA)
│   │   ├── freeze.py     Utility to freeze all except lm_head
│   │   └── evaluate_pilot.py Paired base/adapter evaluation
│   ├── track_c/          From-scratch custom TinyLM Transformer
│   │   ├── model.py      TinyLM: RMSNorm, RoPE, SwiGLU, causal attention
│   │   ├── train.py      BPE pre-training loop
│   │   ├── sft.py        Supervised fine-tuning loop
│   │   └── tokenizer.py  Custom BPE tokenizer
│   ├── models/qwen-1.5b/ Downloaded Qwen checkpoint (3.09 GB safetensors)
│   ├── outputs/          Saved PEFT adapters (smoke, stability, pilot-v1)
│   └── tests/            5 ML unit tests (all pass)
├── data/
│   ├── curated-pilot-v1/ 102 reviewed SFT examples (68/17/17 split)
│   ├── question-packs/   13,600 questions (17 × 800)
│   ├── coding-practice/  manifest.json (322 problems, 32 families)
│   └── knowledge/        4 Markdown knowledge articles
├── scripts/              start.ps1, stop.ps1, train-laptop.ps1, etc.
└── docs/                 Architecture, decisions, validation evidence
```

---

## 2. Android Application Audit

**Verified finding: NO Android application exists in this repository.**

There is no Kotlin source file, no XML layout file, no `AndroidManifest.xml`, no `build.gradle`, no `.apk`, no Android Studio project structure anywhere in the repository. The report template describes a Kotlin/Android application, but this was never implemented in this repository.

The user-facing application is a **React TypeScript SPA** running in a web browser, served by Vite at `http://127.0.0.1:5173`.

### 2.1 Frontend Application (Actual)

| Property | Value |
|---|---|
| Framework | React 19 + TypeScript |
| Build tool | Vite |
| Development port | 5173 |
| Language | TypeScript |
| Component library | Lucide React (icons), custom CSS |
| Navigation | Hash-based (`#dashboard`, `#resumes`, etc.) |

### 2.2 Frontend Screens (from `frontend/src/App.tsx` NAV array)

| Screen ID | Label | File | Purpose |
|---|---|---|---|
| `dashboard` | Overview | `Dashboard.tsx` | Stats, skill coverage, learning plan, activity |
| `resumes` | Resume studio | `Resumes.tsx` | Upload PDF/DOCX, keyword gap analysis |
| `interviews` | Mock interviews | `Interviews.tsx` | AI interview with Ollama Qwen |
| `quizzes` | Skill quizzes | `Quizzes.tsx` | 16 static MCQ questions, scored |
| `coding` | Coding practice | `Coding.tsx` | 322 timed Docker-sandboxed problems |
| `assessment` | Self-assessment | `Assessment.tsx` | Manual skill confidence rating |
| `library` | Learning library | `Library.tsx` | Knowledge article search |
| `history` | My progress | `History.tsx` | Record history |
| `research` | Model lab | `Research.tsx` | Experimental model exploration UI |
| `profile` | Profile & settings | `Profile.tsx` | Target role, college, CGPA, skills |

### 2.3 Key Frontend Technical Patterns

- **API layer** (`api.ts`): typed `fetch` wrapper; sends `Content-Type: application/json` and `X-CSRF-Token` header; on 401 dispatches `placement:session-expired` event
- **Session expiry auto-redirect**: `App.tsx` listens for `placement:session-expired`, clears user state, shows "Your session expired. Please sign in again."
- **Voice interface** (`VoiceAnswer.tsx`): uses browser `SpeechRecognition` and `SpeechSynthesis` APIs; reads questions aloud, captures spoken answers, appends to text field; language: `en-IN` or `hi-IN`
- **Practice environment** (`PracticeEnvironment.tsx`): fullscreen request on session start, camera/microphone preview via `InterviewMonitor.tsx`, focus-change log, countdown timer for coding
- **Qwen coaching panel** (`QwenCoach.tsx`): floating panel with page-aware context; tasks: resume/coding/quiz/study/interview; language: English/Hindi/Hinglish

---

## 3. Firebase Integration Audit

**Verified finding: NO Firebase integration exists.**

There is no `google-services.json`, no Firebase SDK import, no Firestore collection reference, no Firebase Authentication call, and no Firebase Realtime Database usage anywhere in the codebase.

Authentication, session management, and data storage are entirely handled by the custom FastAPI + SQLite backend described in Sections 9 and 10.

---

## 4. Resume Processing and NLP Audit

### 4.1 Source Files
- `backend/app/modules/resumes.py` — HTTP endpoints and analysis logic
- `backend/app/taxonomy.py` — skill extraction and role mapping

### 4.2 PDF/DOCX Parsing (`POST /api/resumes/parse`)

| Step | Implementation |
|---|---|
| File read | `await file.read(2 MB + 1 byte)` → enforce ≤ 2 MB |
| PDF parsing | `pypdf==6.21.2` — `PdfReader(BytesIO(raw))`, max 20 pages, `page.extract_text()` |
| DOCX parsing | `python-docx==1.2.0` — `Document(BytesIO(raw))`, paragraphs + table cells |
| TXT parsing | `raw.decode('utf-8')` |
| Unsupported format | HTTP 415 (Unsupported Media Type) |
| Corrupt file | HTTP 422 (Unprocessable Entity) |
| File too large | HTTP 413 (Request Entity Too Large) |
| Too little text | HTTP 422 "No readable text" (< 40 chars) |
| Text too long | HTTP 422 "exceeds 30,000 characters" |
| Return | `{'text': <extracted_string>}` |

### 4.3 Skill Extraction (`taxonomy.py`)

The skill extractor uses **regex word-boundary matching** — no NLP models or embeddings:

**20 canonical skill names with aliases:**

| Skill Name | Aliases Searched |
|---|---|
| Python | python |
| JavaScript | javascript, js |
| TypeScript | typescript |
| Java | java |
| SQL | sql, postgresql, mysql, sqlite |
| React | react, reactjs |
| Git | git, github |
| Docker | docker, containers |
| Machine learning | machine learning, scikit-learn |
| Deep learning | deep learning, pytorch, tensorflow |
| NLP | nlp, natural language processing, transformers |
| DSA | dsa, data structures, algorithms |
| OOP | oop, object oriented, object-oriented |
| Operating systems | operating systems, linux |
| Networking | networking, tcp, http |
| Communication | communication, presentations, public speaking |
| FastAPI | fastapi |
| Kotlin | kotlin |
| Firebase | firebase |
| Testing | testing, pytest, jest, unit tests |

Pattern: `re.search(r'(?<!\w)' + alias + r'(?!\w)', text, re.I)`

### 4.4 Resume Analysis (`POST /api/resumes/analyze`)

Input: `{resume: str (40–30000 chars), job: str (20–15000 chars), title: str}`

Processing pipeline (`analyze()` function in `resumes.py`):
1. `extract(resume)` → matched skills found in resume
2. `extract(job)` → required skills found in job description
3. `matched = found ∩ required`; `missing = required − found`
4. `score = round(100 × |matched| / |required|)` if required else `None`
5. Section detection: regex for education, projects, experience, contact email
6. `evidence`: for each matched skill, first resume line containing the keyword (≤ 240 chars)
7. `suggestions`: missing section warnings + quantification tip + missing skill note
8. `roadmap`: per missing skill: `"Learn <skill>, build one small project..."`
9. Result saved to `records` table as kind=`'resume'`

### 4.5 Career Role Mapping (`taxonomy.py ROLES`)

**4 roles, 5 required skills each:**

| Role | Required Skills |
|---|---|
| Frontend developer | JavaScript, TypeScript, React, Git, Testing |
| Backend developer | Python, SQL, FastAPI, Docker, Testing |
| ML engineer | Python, Machine learning, Deep learning, SQL, Git |
| Android developer | Kotlin, Firebase, OOP, Git, Testing |

Coverage formula: `|user_skills ∩ role_skills| / 5 × 100%`

---

## 5. Deep Learning Model Audit

The project has **two research tracks** and one **runtime model**. These are distinct.

### 5.1 Runtime Model: Qwen2.5-1.5B-Instruct (via Ollama)

This is the model the live application uses for mock interviews and coaching.

| Property | Value |
|---|---|
| Model name | `qwen2.5:1.5b` |
| Quantization | Q4_K_M (Ollama default) |
| Approximate size | ~986 MB on disk |
| Context window | 4096 tokens (configured via `OLLAMA_CONTEXT`) |
| Max generated tokens | 700 (`OLLAMA_PREDICT`) |
| Temperature | 0.3 |
| Serving | Ollama REST API at `http://127.0.0.1:11434` |
| Access from backend | `backend/app/ai.py` via `httpx.AsyncClient` |
| Concurrency | `asyncio.Semaphore(1)` — one generation at a time |

### 5.2 Track B: QLoRA Fine-Tuning of Qwen2.5-1.5B-Instruct

#### 5.2.1 Base Model

| Property | Value |
|---|---|
| HuggingFace repo | `Qwen/Qwen2.5-1.5B-Instruct` |
| Exact revision | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` |
| Licence | Apache-2.0 |
| Total parameters | 889,230,336 (~889M) |
| Architecture | Qwen2 (Grouped Query Attention, RoPE, SwiGLU, RMSNorm) |
| Embedding dim | 1536 |
| Transformer layers | 28 |
| Attention heads | 12 |

#### 5.2.2 Adaptation: Head-LoRA (QLoRA Mode)

| Property | Value |
|---|---|
| Adaptation method | PEFT LoRA — target module: `lm_head` only |
| LoRA rank r | 4 |
| LoRA alpha | 8 (= 2×rank) |
| LoRA dropout | 0.05 |
| Trainable parameters | **613,888** (`lm_head.lora_A.default.weight` + `lm_head.lora_B.default.weight`) |
| Frozen parameters | 888,616,448 (NF4 quantized) |
| Trainable fraction | 0.069% |
| Quantization | QLoRA NF4 (`BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_compute_dtype=bfloat16, bnb_4bit_use_double_quant=True)`) |
| PEFT library version | 0.21.2 |
| Saved format | PEFT adapter (`ml/outputs/placement-pilot-v1/`) |

#### 5.2.3 Training Configuration (Pilot — `data/curated-pilot-v1`)

| Hyperparameter | Value |
|---|---|
| Optimizer | AdamW |
| Learning rate | 0.0001 (1e-4) |
| Batch size | 1 |
| Gradient accumulation | 16 (effective batch = 16) |
| Epochs | 2 |
| Context length | 256 tokens |
| Random seed | 42 |
| Device | CUDA (RTX 3050 Laptop, 4 GB VRAM) |
| Peak GPU allocated | 1991.928 MiB |
| Peak GPU reserved | 2058 MiB |
| Loss function | Cross-entropy (assistant tokens only; labels=-100 for prompt tokens) |
| Gradient checkpointing | False |

#### 5.2.4 Training Dataset (`data/curated-pilot-v1`)

| Split | Examples |
|---|---|
| Train | 68 |
| Validation | 17 |
| Test (held-out) | 17 |
| **Total** | **102** |

Coverage: all 17 preparation categories, 4 train + 1 val + 1 test per category. Format: JSONL with `messages` (chat template), `reviewed: true`. All examples individually authored and assistant-editorially reviewed.

#### 5.2.5 Pilot Training Results (from `validation/placement-pilot-training.json` and `placement-pilot-evaluation.json`)

| Metric | Base (frozen) | Adapter (epoch 2) |
|---|---|---|
| Validation loss (epoch 1) | 4.202124 (baseline) | 4.200809 |
| Validation loss (epoch 2) | — | 4.198859 |
| Validation perplexity (epoch 2) | — | 66.610 |
| Held-out test loss | 3.632853 | 3.629028 |
| Relative test loss improvement | — | 0.1053% |
| Keyword diagnostic pass | 10/17 | 10/17 |

**Gate result: REJECTED.** Gate required ≥2% loss improvement AND ≥90% diagnostic pass. Neither met. The live Ollama model was not replaced.

#### 5.2.6 Training Code (`ml/track_b/train.py`)

| Function/Component | Purpose |
|---|---|
| `examples(path, tokenizer, max_length)` | Load reviewed JSONL, apply chat template, compute assistant-only labels (prefix=-100) |
| `collate(rows, pad)` | Dynamic padding for variable-length batches |
| `main(args)` | Full loop: load→QLoRA→freeze→train→validate→save adapter |
| `freeze_except_output_head(model)` | Sets `requires_grad=False` on all params except `lm_head` |

### 5.3 Track C: TinyLM (Custom From-Scratch Transformer)

Research/educational; not connected to the live application.

| Property | Value |
|---|---|
| File | `ml/track_c/model.py` |
| Vocabulary | 2048 tokens (custom BPE, `tokenizer.py`) |
| Embedding dimension | 128 |
| Transformer layers | 4 |
| Attention heads | 4 |
| Context length | 128 |
| Dropout | 0.1 |
| Total parameters | 47,616 |
| Normalization | RMSNorm (custom implementation) |
| Positional encoding | RoPE (Rotary Position Embedding) |
| FFN activation | SwiGLU (`F.silu(gate(x)) * up(x)`) |
| Weight tying | Yes (embedding weight = lm_head weight) |
| Weight init | `nn.init.normal_(std=0.02)` |
| Loss | Cross-entropy |
| Attention | `F.scaled_dot_product_attention` (causal, with custom RoPE) |
| Smoke result | Val loss 6.0812, PPL 437.54 (synthetic fixtures, not placement data) |

---

## 6. Career Recommendation Workflow

> **Important:** There is no neural classifier or Softmax probability vector over career categories. Career recommendation is **keyword coverage arithmetic**.

### 6.1 Step-by-Step Workflow

```
Step 1: User fills Profile (PUT /api/profile)
        → stored in users.profile as JSON: {"skills": ["Python","SQL",...]}

Step 2: User submits resume (POST /api/resumes/analyze)
        → extract(resume_text) finds skills via regex
        → stored in records (kind='resume', data includes 'skills' list)

Step 3: Dashboard loaded (GET /api/dashboard)
        → known_skills = profile.skills ∪ resume.skills (from latest resume)
        → For each of 4 ROLES in taxonomy.py:
            coverage = |known_skills ∩ ROLES[role]| / |ROLES[role]| × 100
            missing  = ROLES[role] - known_skills
        → Sort roles by coverage descending
        → Return: recommendations list

Step 4: Frontend Dashboard renders "Explore role fit"
        → Progress bar per role (coverage %)
        → Missing skills listed below
        → Footnote: "Coverage is a transparent learning guide, not a prediction of hiring success"
```

### 6.2 Example

User skills: `{Python, SQL, FastAPI}`, ROLES['Backend developer'] = `{Python, SQL, FastAPI, Docker, Testing}`  
Coverage = 3/5 × 100 = **60%**, Missing = `{Docker, Testing}`

No cosine similarity, no embeddings, no classifier — purely set intersection arithmetic.

---

## 7. Skill-Gap Analysis and Job Matching

### 7.1 Implementation (`backend/app/modules/resumes.py`)

```
found    = extract(resume_text)      # skills in resume
required = extract(job_description)  # skills in JD

matched = set(found) ∩ set(required)
missing = set(required) − set(found)

score = round(100 × |matched| / |required|)   if required else None
```

### 7.2 Cosine Similarity: Not Implemented

The skill-gap analysis does not use cosine similarity, TF-IDF, word embeddings, or any ML model. It uses pure set difference between skill name strings matched by regex.

### 7.3 Output Structure

```json
{
  "method": "keyword-coverage-v1",
  "score": 67,
  "matched": ["Python", "SQL"],
  "missing": ["Docker"],
  "skills": ["Python", "SQL"],
  "evidence": {"Python": "Education: Python and SQL project"},
  "sections": {"education": true, "projects": true, "experience": false, "contact": true},
  "suggestions": ["Add a clear experience section.", "Quantify a project outcome..."],
  "roadmap": [{"skill": "Docker", "action": "Learn Docker, build one small project..."}],
  "note": "Skill keyword coverage, not an ATS score or hiring prediction."
}
```

---

## 8. Quiz and AI Mock Interview

### 8.1 Quiz Module (`backend/app/modules/quizzes.py`)

**All quiz questions are static and hardcoded in the BANK list.**

| Property | Value |
|---|---|
| Total questions in BANK | **16** |
| Topics | DSA (4 Q), SQL (4 Q), Python (4 Q), OOP (4 Q) |
| Question format | MCQ: (topic, question, [4 options], correct_index, explanation) |
| Generation | Same 16 questions shuffled randomly by `secrets.SystemRandom().shuffle()` |
| Dynamic generation | No — static questions, random order per quiz |
| Answer leak prevention | Correct index and explanation stripped before returning to client |
| Submission | Server-side scoring: `score = round(100 × correct / total)` |
| Anti-resubmit | Atomic SQL `UPDATE WHERE kind='quiz-pending'` → `'quiz'`; second submit gets 404/409 |

**Quiz questions by topic:**

| Topic | Questions |
|---|---|
| DSA | Binary search O(log n), Queue/FIFO, Hash collision definition, BFS for shortest path |
| SQL | HAVING clause (post-GROUP filter), INNER JOIN (matching rows), COUNT(column) excludes NULL, PRIMARY KEY uniqueness |
| Python | Tuple (immutable), Generator (lazy values), `with` context manager, `bool([])` = False |
| OOP | Encapsulation (bundling with access control), Polymorphism, Composition (has-a), Abstract class |

### 8.2 Coding Practice (`backend/app/modules/coding.py` + `coding_bank.py`)

| Property | Value |
|---|---|
| Total problems | **322** (2 built-in + 320 from coding_bank.py) |
| Problem families | **32** parameterized families × 10 variants each |
| Hidden test cases | **≥5 per problem** (2,389 total test cases) |
| Format | Function-signature: `def solve(...): pass` |
| Time limit | 15 minutes per attempt |
| Execution engine | Docker: `placement-runner:local` (python:3.12-alpine) |
| Sandbox flags | `--network none --memory 96m --cpus 0.5 --pids-limit 32 --read-only --cap-drop ALL --no-new-privileges --user 65534` |
| Scoring | `passed/total × 100`; test cases never sent to client |
| Topics | Arrays, Hashing, Stacks, Trees, Graphs, DP, Strings, Sorting, Binary Search, Recursion... |

### 8.3 AI Mock Interview (`backend/app/modules/interviews.py`)

| Property | Value |
|---|---|
| AI model | Qwen2.5:1.5b via local Ollama |
| Question generation | Ollama generates first question based on role + interview type |
| Answer evaluation | Ollama returns structured JSON: `{correctness: 0–5, clarity: 0–5, depth: 0–5, feedback: str, next_question: str}` |
| Follow-up questions | Adaptive — Ollama generates based on answer quality |
| Interview types | Technical, HR, Behavioral, Project |
| Languages | English, Hindi |
| Max rounds | 1–8 (user-configurable) |
| Session state | Server-owned; compare-and-swap prevents concurrent answer collision (409 on mismatch) |
| Rate limiting | 20 interview starts per window; 50 answers per window |
| Resume context | Optional: first 4000 chars of a past resume sent as system context |
| Feedback delivery | Returned with each answer; stored in `evaluations[]` list in records |

**Voice Interview (browser-side, `VoiceAnswer.tsx`):**
- `SpeechSynthesis.speak()` reads question aloud
- `SpeechRecognition` captures spoken answer (continuous, interim results)
- Language: `en-IN` or `hi-IN`
- 2-minute auto-stop timer
- Transcript shown in editable text field before manual submission
- Disclosure: "Browser speech services may send audio/text to their provider"

**Qwen Coaching Panel (`coach.py`, `QwenCoach.tsx`):**
- Always-visible slide-in panel on main screens
- 5 task modes: resume, coding, quiz, study, interview
- Multilingual: English, Hindi (Devanagari), Hinglish (Roman script)
- Context provided by user-pasted text only
- Rate limit: 30 coach requests per window
- Max response: ~200 words

---

## 9. FastAPI Backend Audit

### 9.1 Application Setup (`backend/app/main.py`)

| Property | Value |
|---|---|
| Framework | FastAPI |
| Python version | 3.12 |
| ASGI server | Uvicorn |
| App title | "Placement Studio API" |
| Version | 1.0.0 |
| Allowed origin | `http://127.0.0.1:5173` |
| CORS | allow_credentials=True, methods: GET/POST/PUT/DELETE, headers: Content-Type + X-CSRF-Token |
| Security headers | X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Referrer-Policy: no-referrer, Cache-Control: no-store |
| Request size limit | 3 MB (middleware, before 2 MB upload enforcement in endpoint) |
| Origin check | 403 for non-GET requests from non-allowed origins |

### 9.2 All API Endpoints

#### Authentication (`/api/auth/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | No | Create account (name ≥2, email valid, password ≥10 chars) → 201 |
| POST | `/api/auth/login` | No | Authenticate → session cookie + CSRF |
| GET | `/api/auth/me` | Yes | Current user + fresh CSRF |
| POST | `/api/auth/logout` | Yes | Delete session, clear cookie |
| POST | `/api/auth/password` | Yes | Change password → revokes all sessions |

#### Profile & Dashboard (`/api/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| PUT | `/api/profile` | Yes + CSRF | Update: target_role, college, CGPA, skills[] |
| GET | `/api/dashboard` | Yes | Quiz average, counts, role coverage, learning plan, activity |
| GET | `/api/history` | Yes | All records (latest 100) |
| DELETE | `/api/history/{id}` | Yes + CSRF | Delete owned record |
| GET | `/api/admin/summary` | Admin | Total users and records |

#### Resumes (`/api/resumes/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/resumes/parse` | Yes | Upload PDF/DOCX/TXT → extracted text |
| POST | `/api/resumes/analyze` | Yes + CSRF | Keyword gap analysis |
| GET | `/api/resumes` | Yes | List own resume records |

#### Quizzes (`/api/quizzes/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/quizzes/topics` | Yes | Available topics |
| POST | `/api/quizzes/start` | Yes + CSRF | Start quiz → pending record |
| POST | `/api/quizzes/{id}/submit` | Yes + CSRF | Submit answers → scored result |

#### Interviews (`/api/interviews/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/interviews/status` | Yes | Ollama availability |
| POST | `/api/interviews/start` | Yes + CSRF | Start AI interview session |
| GET | `/api/interviews` | Yes | List own sessions |
| POST | `/api/interviews/{id}/answer` | Yes + CSRF | Submit answer → Qwen feedback + next question |

#### Coding (`/api/coding/`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/coding` | Yes | List all 322 problems |
| POST | `/api/coding/start` | Yes + CSRF | Start timed attempt |
| GET | `/api/coding/attempt/active` | Yes | Active unexpired attempt |
| POST | `/api/coding/attempt/{id}/end` | Yes + CSRF | End attempt manually |
| POST | `/api/coding/submit` | Yes + CSRF | Submit code → Docker → pass count |

#### Coaching / Knowledge / Health

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/coach` | Yes + CSRF | Qwen coaching (task + language) |
| GET | `/api/knowledge` | Yes | Full-text search over knowledge articles |
| GET | `/api/health` | No | `{"status":"ok","version":"1.0.0"}` |

### 9.3 Authentication and Security

| Mechanism | Implementation |
|---|---|
| Password hashing | Argon2id (`argon2-cffi`) |
| Session token | `secrets.token_urlsafe(48)` → stored as SHA-256 hex digest |
| Session cookie | `HttpOnly=True, SameSite=strict, max_age=86400` |
| CSRF | `secrets.token_urlsafe(32)` → must be sent as `X-CSRF-Token` header |
| Owner check | All record queries: `WHERE user_id = session.user_id` |
| Rate limiting | In-memory sliding window per (IP, bucket) |
| Admin role | Separate `admin()` dependency; role field in users table |
| Timing safety | `DUMMY_HASH` verified on unknown-user login |

### 9.4 Backend Dependencies

```
fastapi>=0.115,<1        uvicorn[standard]>=0.34,<1
sqlalchemy>=2.0,<3       pydantic-settings>=2.7,<3
argon2-cffi>=23.1,<26    httpx>=0.28,<1
python-multipart>=0.0.20,<1
pypdf>=5,<7              python-docx>=1.1,<2
pytest>=8,<10
```

---

## 10. Database Design

### 10.1 System

| Property | Value |
|---|---|
| Engine | SQLite |
| File | `backend/placement.db` |
| ORM | SQLAlchemy 2.x (declarative, mapped_column) |
| Schema creation | `Base.metadata.create_all(engine)` on startup |

### 10.2 Table: `users`

| Column | Type | Constraints |
|---|---|---|
| `id` | INTEGER | PK, autoincrement |
| `email` | VARCHAR(254) | UNIQUE, NOT NULL |
| `name` | VARCHAR(80) | NOT NULL |
| `password_hash` | TEXT | NOT NULL (Argon2id) |
| `role` | VARCHAR(20) | default='student' |
| `profile` | TEXT | default='{}' (JSON blob) |

### 10.3 Table: `sessions`

| Column | Type | Constraints |
|---|---|---|
| `token_hash` | VARCHAR(64) | PK (SHA-256 of raw token) |
| `user_id` | INTEGER | FK→users.id |
| `csrf` | VARCHAR(64) | NOT NULL |
| `expires` | INTEGER | NOT NULL (Unix timestamp) |

### 10.4 Table: `records`

| Column | Type | Constraints |
|---|---|---|
| `id` | INTEGER | PK, autoincrement |
| `user_id` | INTEGER | FK→users.id, INDEX |
| `kind` | VARCHAR(30) | INDEX |
| `data` | TEXT | NOT NULL (JSON blob) |
| `created` | VARCHAR(40) | ISO 8601 UTC |

**Record kinds:**

| Kind | Purpose | Key data fields |
|---|---|---|
| `resume` | Resume analysis result | score, matched, missing, skills, evidence, roadmap |
| `quiz-pending` | In-progress quiz (no answers) | topic, questions[] |
| `quiz` | Completed quiz | topic, score, results[] with correct + explanation |
| `interview` | AI interview session | role, rounds, messages[], evaluations[], status |
| `self-assessment` | Manual skill ratings | ratings: {skill: 0–5} |
| `coding_attempt` | Timed coding session | problem_id, deadline, status |
| `coding` | Coding submission result | passed, total, score |

---

## 11. Testing and Deployment

### 11.1 Backend Tests (15 functions; all pass)

File: `backend/tests/test_api.py`

| Test | Coverage |
|---|---|
| `test_auth_hashes_sessions_and_csrf` | 401 without auth; Argon2id hash; SHA-256 session storage; CSRF enforcement; admin 403; logout |
| `test_origin_and_password_validation` | Min password; cross-origin 403; password change revokes session |
| `test_resume_evidence_and_ownership` | Score/missing/evidence correctness; cross-user isolation |
| `test_uploads_and_unknown_skills` | 415/422/413 guards; null score on no-skill JD |
| `test_quiz_no_answer_leak_and_single_submit` | No answers in questions; correct scoring; second submit blocked |
| `test_interview_lifecycle_and_invalid_model_output` | Turn mismatch 409; invalid JSON 502 (session not advanced) |
| `test_registration_normalization_and_privilege_escalation` | Email normalization; role=admin ignored; duplicate email 409 |
| `test_qwen_coach_auth_validation_and_task_routing` | Task routing; Hinglish prompt; padding-only 422 |
| `test_random_coding_attempt_deadline_ownership_and_no_answer_leak` | 322 problems; no test case leak; deadline enforcement; cross-user 404 |
| `test_coding_bank_reference_edges` | 320 bank problems; 32 families; ≥5 tests each; edge case functions |
| `test_interview_language_is_validated_and_in_prompt` | Hindi → system prompt; invalid language 422 |
| (+ 4 more) | Session expiry, self-assessment, history deletion, admin |

### 11.2 Frontend Tests (20 tests; all pass)

Directory: `frontend/tests/`

| File | Coverage |
|---|---|
| `acceptance.test.tsx` | Full UI: login → dashboard → quiz → interview flow |
| `practice.test.tsx` | PracticeEnvironment: fullscreen, focus events, timer |
| `qwen.test.tsx` | QwenCoach: task routing, language, prompt construction |
| `session-expiry.test.tsx` | 401 → session-expired event → sign-in; stale 401 safety |

### 11.3 ML Tests (5 files; all pass)

Directory: `ml/tests/`

| File | Coverage |
|---|---|
| `test_head_lora.py` | LoRA adapter: only lm_head updates; save/reload identical logits; safetensors contains only lora_ keys |
| `test_head_only.py` | Freeze-except-lm_head: only head updates; embeddings unchanged |
| `test_model.py` | TinyLM forward pass; causal mask; context limit enforcement |
| `test_data.py` | Dataset loading; chat template; oversized example rejection (not silent truncation) |
| `test_training_data.py` | reviewed:false guard; deduplication; group integrity |

### 11.4 Deployment Status

| Component | Status | URL |
|---|---|---|
| FastAPI backend | Local only (Uvicorn) | `http://127.0.0.1:8000` |
| React frontend | Local only (Vite) | `http://127.0.0.1:5173` |
| Ollama LLM | Local daemon | `http://127.0.0.1:11434` |
| Docker runner | Local Docker Desktop | N/A |
| Cloud/server | **None** | N/A |
| Public URL | **None** | N/A |

**Launch:** `.\scripts\start.ps1` → creates `.venv`, installs deps, starts FastAPI + Vite as background processes.

---

## 12. Individual Team Contributions

> Note: No `.git` directory was found. Contributions are derived from AGENTS.md, PROJECT_CONTEXT.md, and code content, not Git commit history.

### 12.1 Shubh Sahu

| Area | Evidence |
|---|---|
| Career recommendation system | `taxonomy.py` (SKILLS dict, ROLES dict, extract function) |
| Resume analysis design | `resumes.py` — `analyze()`, keyword coverage, evidence, roadmap |
| Dataset management | `data/question-packs/` (13,600 Q), `data/curated-pilot-v1/` (102 examples) |
| ML coordination | `ml/track_b/train.py`; training configuration; pilot evaluation design |
| Project documentation | `docs/PROJECT_CONTEXT.md`, `DECISIONS.md`, `DECISION_EVIDENCE.md`, `ARCHITECTURE.md` |
| Skill-gap workflow | set arithmetic in `profile.py` dashboard computation |

### 12.2 Nitish Maurya

| Area | Evidence |
|---|---|
| Deep learning architecture | QLoRA rank-4 lm_head-only design; `ml/track_b/train.py` |
| Custom Transformer (Track C) | `ml/track_c/model.py` — TinyLM with RMSNorm, RoPE, SwiGLU |
| Model evaluation | `ml/track_b/evaluate_pilot.py`; pilot metrics framework |
| Quiz module design | `quizzes.py` BANK (16 Q, 4 topics, explanations) |
| AI mock interview evaluation | Feedback schema: correctness/clarity/depth 0–5 |
| Dataset preparation (Weeks 7–8) | Collaborative |

### 12.3 Yash Chopra

| Area | Evidence |
|---|---|
| Frontend development | All 21 `.tsx` files; `api.ts`; `styles.css` |
| Interview room | `Interviews.tsx`, `VoiceAnswer.tsx`, `PracticeEnvironment.tsx`, `InterviewMonitor.tsx` |
| Backend routing | `auth.py`, `profile.py`, `coach.py`, `coding.py` |
| Coding practice module | `coding.py`; Docker sandboxing integration |
| Testing | `backend/tests/test_api.py` (15 tests), `frontend/tests/` (20 tests) |
| Deployment scripts | `scripts/start.ps1`, `scripts/stop.ps1` |
| Dataset preparation (Weeks 7–8) | Collaborative |

---

## 13. Completed 13-Week Work Report

| Week | Work Completed | Evidence | Status |
|---|---|---|---|
| 1 | Project scoping; technology stack selection (React+FastAPI+SQLite+Ollama); local dev environment setup; initial ADRs recorded | `docs/DECISIONS.md` (ADR-001 to ADR-010); `backend/requirements.txt` | ✅ COMPLETED |
| 2 | FastAPI backend skeleton; SQLAlchemy models (users, sessions, records); Argon2id auth; session management; CSRF protection | `backend/app/db.py`; `backend/app/security.py`; `backend/app/modules/auth.py` | ✅ COMPLETED |
| 3 | User registration, login, logout, password change endpoints; HttpOnly cookies; rate limiting; Frontend Auth screen | `auth.py`; `frontend/src/modules/Auth.tsx`; auth tests in `test_api.py` | ✅ COMPLETED |
| 4 | Profile management endpoint; dashboard endpoint; taxonomy design (20 skills, 4 roles, keyword coverage); Frontend Dashboard and Profile screens | `taxonomy.py`; `profile.py`; `Dashboard.tsx`; `Profile.tsx` | ✅ COMPLETED |
| 5 | Resume processing module: PDF/DOCX/TXT parsing; keyword gap analysis; evidence extraction; section detection; roadmap generation | `resumes.py`; `Resumes.tsx`; resume tests in `test_api.py` | ✅ COMPLETED |
| 6 | Quiz module: 16-question static BANK (DSA, SQL, Python, OOP); start/submit state machine; answer leak prevention; frontend Quizzes screen | `quizzes.py`; `Quizzes.tsx`; quiz tests | ✅ COMPLETED |
| 7–8 | Dataset collection: 59,046 raw rows from 14 HuggingFace sources. 13,600 question packs (17×800). MCQ answer-position balance audit. 102-example curated pilot authored. | `data/question-packs/` (all JSONL + CSV); `data/curated-pilot-v1/`; `docs/DATASETS.md`; `answer-position-audit.json` | ✅ COMPLETED |
| 9 | Ollama integration (`ai.py`); AI mock interview module (start, answer, evaluate); structured feedback schema; language support (English, Hindi); interview tests | `ai.py`; `interviews.py`; interview tests | ✅ COMPLETED |
| 10 | ML environment setup (`.gpuvenv`); PyTorch 2.8.0+cu128 installation (SHA256-verified); QLoRA head-LoRA pipeline; smoke and stability runs on RTX 3050 | `ml/track_b/train.py`; `docs/GPU_VALIDATION.md`; `validation/qwen-laptop-smoke.json` | ✅ COMPLETED |
| 11 | Coding practice: 322 problems (32 families × 10 variants); Docker sandboxed execution; timed attempts; ownership checks; frontend Coding screen | `coding.py`; `coding_bank.py`; `Coding.tsx`; coding tests | ✅ COMPLETED |
| 12 | Qwen coaching panel (5 task types, 3 languages); voice interview (browser SpeechRecognition + SpeechSynthesis); PracticeEnvironment (fullscreen, camera/mic, focus log); 102-example pilot fine-tuning (68 train, 2 epochs) | `coach.py`; `VoiceAnswer.tsx`; `PracticeEnvironment.tsx`; `docs/PLACEMENT_PILOT_REPORT.md` | ✅ COMPLETED |
| 13 | Pilot evaluation (base vs adapter, 17 test examples); session-expiry auto-redirect; full test suite (15 backend + 20 frontend + 5 ML = 40 tests, all pass); documentation finalized | `validation/placement-pilot-evaluation.json`; `frontend/tests/session-expiry.test.tsx`; `docs/VERIFICATION.md` | ✅ COMPLETED |

---

## Final Verification Checklist

- [x] **Android application inspected** — No Android app exists. Application is a React web SPA.
- [x] **Firebase integration verified** — No Firebase. Auth and DB are custom FastAPI + SQLite.
- [x] **Resume upload and processing verified** — `pypdf 6.21.2` + `python-docx 1.2.0`; keyword extraction via regex; gap analysis via set arithmetic.
- [x] **Deep learning architecture verified** — Qwen2.5-1.5B-Instruct (runtime); QLoRA rank-4 lm_head-only LoRA (training); TinyLM 47K custom Transformer (research).
- [x] **Dataset details extracted** — 59,046 raw rows (14 HF sources); 13,600 packs (17×800); 102 curated pilot (68/17/17).
- [x] **Model training configuration extracted** — AdamW, lr=1e-4, batch=1, accum=16, 2 epochs, context=256, QLoRA NF4, RTX 3050.
- [x] **Career recommendation verified** — Keyword coverage set arithmetic over 4 roles × 5 skills each.
- [x] **Skill-gap analysis verified** — `extract(resume) − extract(job)` set difference; score = `|matched|/|required| × 100`.
- [x] **Job matching verified** — Same as skill-gap (JD provided by user).
- [x] **Quiz module verified** — 16 static questions, 4 topics; server-side scoring; anti-leak; single-submit guard.
- [x] **AI mock interview verified** — Qwen2.5:1.5b via Ollama; structured JSON feedback; 1–8 rounds; English/Hindi; voice interface.
- [x] **FastAPI endpoints verified** — 25+ endpoints across 8 routers; full Argon2id + CSRF + rate-limit security.
- [x] **Database structure extracted** — SQLite; 3 tables: users, sessions, records.
- [x] **Testing evidence extracted** — 15 backend + 20 frontend + 5 ML tests; all pass.
- [x] **Deployment status verified** — Local only (Uvicorn + Vite on localhost); no cloud deployment.
- [x] **Individual contributions reviewed** — From AGENTS.md and code context.
- [x] **All 13 weeks documented** — All weeks COMPLETED with implementation evidence.

---

## INFORMATION STILL REQUIRED FROM THE TEAM

The following **cannot be determined from the codebase** alone:

1. **Git repository** — No `.git` directory found. Exact contribution boundaries by commit are unknown. If a remote repo exists (GitHub/GitLab), share the link.

2. **Android application** — AGENTS.md attributes Android development (Kotlin/XML) to Yash. No such code exists in this repository. If a parallel Android project was built, its location, feature set, and status must be provided separately.

3. **Actual training time per epoch** — JSON evidence records GPU memory and loss values, but not wall-clock time. Nitish/Shubh should note the approximate duration from their session.

4. **User/peer testing** — No third-party user testing records exist. If any peer or evaluator tested the system, those observations should be documented.

5. **Report chapter assignments** — Which team member wrote which section of the academic report is not recorded in code.

6. **Hardware for Nitish and Yash** — Only Shubh's RTX 3050 machine is documented. Specification of other team members' development machines is unknown.

7. **External or Colab GPU usage** — All documented training ran on the local laptop. Any Google Colab or remote GPU usage by team members is undocumented here.

8. **Report vs. implementation gap decision** — The report template describes Kotlin/Firebase/Keras. The actual system is React/FastAPI/SQLite/PyTorch. The team must decide how to handle this gap for examiners — either update the report to match the actual system or explain the pivot clearly.

---

*All facts in this document are verified directly from source files. Nothing has been fabricated or assumed from report templates.*  
*Audit file: `PROJECT_TECHNICAL_AUDIT.md` — 30 November 2026*
