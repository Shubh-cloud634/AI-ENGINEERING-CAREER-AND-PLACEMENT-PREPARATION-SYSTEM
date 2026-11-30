# Placement Studio (`Major-1`) — Concise Technical Reference for Claude AI

**Purpose:** Factual, code-verified technical knowledge base for preparing a B.Tech CSE final-year report on **Placement Studio (Project Ref: `PSB4`)**. Every path, symbol, metric, and equation below is directly extracted from `c:\Users\shubh\OneDrive\Desktop\Major-1`. Unimplemented/unverified features are explicitly marked.

---

## 1. Objectives, Problem & Proposed vs. Existing System

**Problem:** Students lack a unified, privacy-preserving placement prep environment; cloud LLM APIs add cost/latency/privacy risks, while uncalibrated AI scores and unverified datasets mislead learners.

**Core Objectives:** (1) Decouple frontend (`React + TS + Vite`), backend (`FastAPI + SQLite`), local LLM (`Ollama qwen2.5:1.5b`), sandboxed runner (`Docker`), and offline PyTorch pipelines (`ml/`). (2) Separate deterministic grading (MCQs, Docker tests, keyword coverage) from formative AI feedback. (3) Provide browser-local camera/mic preview, RMS metering, fullscreen, and neutral focus logs without media uploads or cheating/emotion inference. (4) Support browser voice interviews and 322 timed random Python challenges. (5) Benchmark 4 GB VRAM laptop fine-tuning (`Qwen2.5-1.5B` head-LoRA) and a from-scratch Transformer (`TinyLM`).

| Aspect | Existing / Earlier Proposal (`ADR-001`, `ADR-016`) | Implemented System (`Placement Studio`) |
|---|---|---|
| **Architecture** | Monolithic scripts or Kotlin/Firebase plan | React 19 SPA + FastAPI REST API + SQLite (`ADR-001`, `ADR-004`) |
| **LLM Inference** | Paid cloud LLM APIs | Local `Ollama` (`qwen2.5:1.5b` Q4_K_M), semaphore gate=1, Pydantic JSON validation (`ADR-023`) |
| **Code Execution** | Client JS or unsafe `exec()` | Fail-closed Docker (`placement-runner:local`, `--network none`, `--read-only`, 96 MB, 0.5 CPU, 8s) (`ADR-012`) |
| **Resume Matching** | Black-box "ATS %" | Transparent `matched / required` regex coverage (`null` if 0 required recognized) (`ADR-007`) |
| **Monitoring** | Cloud video upload / proctoring claims | Browser-local `getUserMedia` + Web Audio RMS + optional 10-min/40 MB local recording (`ADR-021`, `ADR-034`) |
| **ML Fine-Tuning** | Unconstrained full tuning / unreviewed data | `reviewed: true` gate, SHA-256 group splits, frozen NF4 base + rank-4 `lm_head` LoRA (`ADR-026`–`031`) |

---

## 2. System Architecture & Workflows

### 2.1 Overall Architecture & Frontend–Backend Security Flow
```mermaid
flowchart LR
    U["Browser (React 19 + Vite :5173)\nVoiceAnswer | PracticeEnv | InterviewMonitor | QwenCoach"] -->|"/api + HttpOnly Cookie + X-CSRF-Token"| MW["FastAPI Middleware (:8000)\nOrigin + 3MB Cap + Security Headers"]
    MW --> Sec["security.py\nArgon2id | SHA256 Session | CSRF | Rate Limit"]
    Sec --> Routers["Routers: auth, profile, resumes, quizzes, interviews, coding, knowledge, coach"]
    Routers --> DB[("SQLite (placement.db)\nusers, sessions, records")]
    Routers --> AI["ai.py (Semaphore=1, 180s)"] --> Ollama["Ollama (:11434) qwen2.5:1.5b"]
    Routers --> Docker["Docker (placement-runner:local)"]
    Offline["Offline ML (ml/common, track_b, track_c, career)"] -.->|"Manual verified promotion only"| Ollama
```

```mermaid
sequenceDiagram
    actor U as Student
    participant F as React (api.ts)
    participant B as FastAPI (auth.py / security.py)
    participant DB as SQLite
    U->>F: Login / Register
    F->>B: POST /api/auth/login (Origin verified)
    B->>DB: Argon2id verify (DUMMY_HASH if missing) + Insert Session(sha256(token), csrf, 24h)
    B-->>F: Set-Cookie: placement_session (HttpOnly, SameSite=strict) + {user, csrf in JS memory}
    U->>F: Protected Mutation (snapshot requestCsrf)
    F->>B: Request + Cookie + X-CSRF-Token
    B->>DB: Verify session expiry, compare_digest(csrf), and Record.user_id == user.id
    alt 401 & requestCsrf === current csrf
        F->>F: Clear csrf & emit placement:session-expired -> Sign-in
    end
```

### 2.2 Prediction / Runtime Flows (Voice Interview & Timed Coding)
```mermaid
flowchart LR
    subgraph VoiceInterview["Mock Interview (Interviews.tsx + VoiceAnswer.tsx)"]
        IS["Click Start -> requestPracticeFullscreen() BEFORE await"] --> IA["POST /api/interviews/start -> Ollama qwen2.5:1.5b"]
        IA --> Speak["speechSynthesis.speak(question)"] --> Rec["SpeechRecognition (120s cap) -> Editable Transcript"]
        Rec --> SubI["POST /api/interviews/{id}/answer -> CAS Update + Pydantic Feedback(0..5)"]
    end
    subgraph TimedCoding["Timed Coding (Coding.tsx + coding.py)"]
        CS["Select Topic (11) -> Start -> Fullscreen + InterviewMonitor"] --> Lock["POST /api/coding/start (START_LOCK, unseen preferred)"]
        Lock --> Ed["Python Editor + sessionStorage draft + Server Deadline"] --> Gate{"Owner + Problem +\nDeadline + run_token CAS"}
        Gate -->|Pass| Run["Docker per test: type(val)==type(exp) & val==exp"] --> SaveC["Save coding score %"]
    end
```

### 2.3 Data Preprocessing, Model Architectures & Training Pipeline
```mermaid
flowchart LR
    HF["HF Hub (17 repos, rev-pinned)"] -->|download_catalog.py| Cat["59,046 raw rows (reviewed:false)"]
    Cat -->|build_question_packs.py| Packs["17 x 800 = 13,600 packs\n(MCQ A/B/C/D balanced)"]
    Pilot["curated-pilot-v1 (102 authored)\n68 train / 17 val / 17 test"] -->|examples(): reject len > ctx\nmask non-assistant to -100| Collate["collate() padded batches"]
    Samples["samples/placement.jsonl"] -->|prepare.py: SHA256 dedup\ngroup_id mod 100 80/10/10| Collate
    Collate --> TB["Track B: Qwen2.5-1.5B (NF4 frozen)\n+ rank-4 lm_head LoRA (613,888 params)\nGrad Accum + Clip(1.0) + AdamW"]
    TB -->|Save best val adapter (2.34 MiB)| Eval["evaluate_pilot.py (17 test tasks)\n0.1053% gain (<2%), 10/17 diag -> REJECTED"]
```

```mermaid
flowchart TB
    subgraph TrackB["Track B: Qwen2.5-1.5B-Instruct (head-lora)"]
        B1["IDs (B,T)"] --> B2["Frozen embed_tokens (151936x1536)"] --> B3["28x Frozen NF4 Blocks (GQA 12Q/2KV, RoPE theta=1e6, SwiGLU 8960, RMSNorm)"]
        B3 --> B4["Frozen lm_head (1536->151936)"]
        B3 --> B5["Trainable lora_A(1536->4) -> lora_B(4->151936), scale=2"]
        B4 --> B6(("+"))
        B5 --> B6
    end
    subgraph TrackC["Track C: TinyLM (Scratch)"]
        C1["BPE IDs"] --> C2["embed(Vxd, tied)"] --> C3["Lx(RMSNorm->RoPE Attn->Drop->RMSNorm->SwiGLU(4d)->Drop)"] --> C4["RMSNorm -> head(dxV, tied)"]
    end
    subgraph Career["CareerModel (Research Only)"]
        M1["8 Skill Features"] --> M2["Linear(8->32)+ReLU+Drop(0.2)"] --> M3["Linear(32->16)+ReLU"] --> M4["Linear(16->R)"]
    end
```

---

## 3. Dataset Analysis (Exact Repository Statistics)

1. **Raw Catalog (`ml/common/download_catalog.py`, `docs/dataset-catalog-snapshots.json`):** Acquired 24 Nov 2026 via revision-pinned HF streaming; **59,046 rows** across 14 completed sources (`reviewed: false`).
   - *Included/Completed:* `sql` (`b-mc2/sql-create-context`, 10,000), `aptitude_math` (`openai/gsm8k`, 7,473), `aptitude_placement` (`Prathamesh25/aptitude-qa-dataset`, 1,766; 3 exact dups removed), `mcq_easy` (`ai2_arc/ARC-Easy`, 2,251, CC-BY-SA-4.0), `mcq_challenge` (`ai2_arc/ARC-Challenge`, 1,119, CC-BY-SA-4.0), `interview_bank` (`asked_before_cs_interview_questions`, 1,770, question-only), `placement_mcq` (`rudrakumargupta`, 5,699), `hinglish` (`hinglish-instruct-10k`, 5,000), `system_design` (`ai-system-design-instruct`, 60), `hr_competency` (`hr-ops-tools`, 8,621 — contains unrelated legal/tool rows), `resume` (`candidate-matching-synthetic`, 10,000), `coding_alpaca` (`CodeAlpaca-20k`, 5,000), `systems_eval` (`ml-systems-interview-bench`, 30, eval-only), `coding_eval` (`mbpp/sanitized`, 257, eval-only).
   - *Excluded/Incomplete:* `nvidia/OpenCodeInstruct` & `OpenAssistant/oasst1` timed out (100-row inspection samples retained in `ml/data/qwen-review/`); `MUGILAN33/hr-interview-dataset` quarantined/excluded (missing license, ~1.2 GB).
2. **Balanced Question Packs (`data/question-packs/`, `build_question_packs.py`, `verify_question_packs.py`):** **13,600 rows = 17 categories × 800 questions** (`mcq_ai_ml`, `mcq_frontend`, `mcq_devops`, `mcq_sap`, `coding`, `sql`, `aptitude`, `technical_cs`, `behavioral`, `system_design`, `verbal`, `hr`, `project_discussion`, `study_planning`, `logical_reasoning`, `resume_jd`, `communication_hinglish`).
   - **7,795** with reference answers (`source-provided-unverified` or 172 `programmatically-verified` arithmetic sequences); **5,805** question-only; **3,944** original programmatic variants (`CC0-1.0`).
   - **Zero** within/cross-category normalized exact duplicates; `mbpp` & `ml-systems-interview-bench` strictly excluded; all `reviewed: false`.
   - **MCQ Bias Fix (`answer-position-audit.json`):** Original MCQs had `798–800/800` answer `A` bias; deterministic shuffling (`Random('placement-option-balance-v1:' + category)`) balanced `mcq_ai_ml/frontend/devops/sap` to **A=200, B=200, C=200, D=200** (`verbal`: 169/169/169/168; `logical_reasoning`: 137 each) with reversible `option_mapping_new_to_source`.
3. **Curated Pilot (`data/curated-pilot-v1/`, `audit_pilot.py`):** **102** assistant-editorially-reviewed examples (6 per category × 17 categories; `independent_human_review: false`): **68 train / 17 validation / 17 test**. Zero cross-split group/prompt duplicates; cross-split word-Jaccard $\ge 0.65$ = **0 pairs**; arithmetic & SQLite SQL targets verified.
4. **Coding Practice Bank (`backend/app/coding_bank.py`, `data/coding-practice/`):** **322 runnable Python tasks** across **11 topics** (32 parameterized families × 10 variants $k \in [2..11]$ + `two-sum` + `balanced`) with **2,389** server-only hidden test cases. Topics: Arrays (70), Sliding window (40), Sorting & search (40), Strings (40), Hashing (31), Math (30), DP (20), Matrices (20), Stacks (11), Graphs (10), Prefix sums (10). Limits: Easy 12m, Medium 22m, Hard 35m, Foundational 15m.
5. **Smoke Fixtures & App Banks:** `data/samples/placement.jsonl` (40 rows) $\to$ `ml/data/placement/` (**33 train / 2 val / 5 test**); `pretrain.txt` (11,520 B) & `validation.txt` (5,280 B); app Quiz Bank (16 MCQs: DSA/SQL/Python/OOP × 4); Knowledge Notes (`data/knowledge/*.md`, 4 files).

---

## 4. Deep Learning & Machine Learning Models

*(Note: CNNs/image inputs do not apply; all models operate on text tokens or 8 tabular skill features.)*

1. **Live Inference LLM (`Ollama qwen2.5:1.5b`):** `Qwen/Qwen2.5-1.5B-Instruct` (`Q4_K_M`, ~986 MB), `num_ctx=4096`, `num_predict=700`, `temperature=0.3`, `180s` timeout, `asyncio.Semaphore(1)`. Supersedes `llama3.1:8b` (`ADR-023`).
2. **Track B (`Qwen/Qwen2.5-1.5B-Instruct`, rev `989aa798...`, `model.safetensors` 3,087,467,144 B):**
   - `Qwen2ForCausalLM`: $V=151,936$, $d=1,536$, $L=28$ layers, $d_{\text{ff}}=8,960$ (SiLU SwiGLU), $H_q=12, H_{kv}=2$ (GQA, $d_h=128$), RoPE ($\theta=10^6$), RMSNorm ($\epsilon=10^{-6}$), tied `embed_tokens`/`lm_head` ($233,373,696$ weights), ~1.54B logical params.
   - **Modes (`ml/track_b/train.py`, `freeze.py`):**
     - `head-only` (`ADR-025`): Unties `lm_head` via `.detach().clone()`; `233,373,696` trainable params (~3.48 GiB FP32 head+Adam alone; exceeds 4 GB VRAM).
     - `head-lora` (**Laptop Profile**, `ADR-026`): Frozen NF4 double-quantized base (`bfloat16` compute) + LoRA ($r=4, \alpha=8$, dropout $0.05$) on `lm_head` only $\to$ `lora_A` $(4 \times 1536 = 6,144)$ + `lora_B` $(151,936 \times 4 = 607,744)$ = **613,888** trainable params (`889,230,336` packed NF4 storage elements). Saved artifact: `adapter_model.safetensors` (**2,455,800 B / 2.34 MiB**).
     - `lora` (`ADR-023`): Standard `q_proj, v_proj` LoRA (opt-in, not laptop default).
3. **Track C (`ml/track_c/model.py` — `TinyLM` + `tokenizer.py` BPE):**
   - Custom Byte-Level BPE tokenizer (`['[UNK]', '[EOS]', '[PAD]']`; `smoke-c` vocab $V=459$).
   - Decoder Transformer: `embed` (tied with `head`, $\mathcal{N}(0, 0.02^2)$) $\to L \times$ (`RMSNorm` $\to$ RoPE Causal Attention $\to$ `Dropout` $\to$ `RMSNorm` $\to$ SwiGLU $4d$ $\to$ `Dropout`) $\to$ `RMSNorm` $\to$ `head`.
   - Exact param count: $Vd + L(16d^2 + 2d) + d$. Default `Config(V=2048, d=128, L=4, H=4, ctx=128, drop=0.1)` = **1,311,872** params; `smoke-c(V=459, d=32, L=2, H=4, ctx=32)` = **47,616** params (`checkpoint.pt` 596,405 B).
4. **Career Classifier (`ml/career/train.py` — `CareerModel`):** `Linear(8,32) -> ReLU -> Dropout(0.2) -> Linear(32,16) -> ReLU -> Linear(16,R)` ($816 + 17R$ params), `CrossEntropyLoss`, `AdamW(lr=1e-3)`, 100 epochs, `group_id` mod 5 split. **Research-only; no dataset CSV shipped; not called by live API.**

---

## 5. Mathematical Formulations (Implemented vs. Theoretical)

### Part A: Directly Implemented in Source Code
1. **RMSNorm (`ml/track_c/model.py:16`):** $\text{RMS}(x) = \sqrt{\frac{1}{d}\sum_{i=1}^d x_i^2 + \epsilon}$, $y_i = \frac{x_i}{\text{RMS}(x)}\gamma_i$ ($\epsilon=10^{-6}$). *Ex:* $x=[3,-4], \gamma=\mathbf{1} \Rightarrow \text{RMS}\approx 3.5355, y\approx[0.8485, -1.1314]$.
2. **RoPE (`model.py:22-27`):** $\theta_j = \text{base}^{-2j/d_h}$ ($\text{base}=10^4$ Track C, $10^6$ Qwen2.5), $\phi_{m,j}=m\theta_j$, $(x'_{2j}, x'_{2j+1}) = (x_{2j}\cos\phi_{m,j} - x_{2j+1}\sin\phi_{m,j}, \; x_{2j}\sin\phi_{m,j} + x_{2j+1}\cos\phi_{m,j})$. *Ex:* $m=1, \theta_0=1, (1,0) \mapsto (0.5403, 0.8415)$.
3. **Causal Attention (`model.py:30`):** $\text{Attn}(Q,K,V) = \text{softmax}\left(\frac{\tilde{Q}\tilde{K}^\top}{\sqrt{d_h}} + M\right)V$, $M_{ij}=-\infty$ for $i<j$, $0$ otherwise.
4. **SwiGLU (`model.py:35,38`):** $\text{SiLU}(z) = \frac{z}{1+e^{-z}}$, $\text{SwiGLU}(h) = (\text{SiLU}(hW_{\text{gate}}) \odot (hW_{\text{up}}))W_{\text{down}}$. *Ex:* $z=2, u=3 \Rightarrow \text{SiLU}(2)\cdot 3 \approx 1.7616 \cdot 3 = 5.2848$.
5. **Assistant-Masked Cross-Entropy & Perplexity (`track_b/train.py:23,80-83,100`, `track_c/sft.py:20,38`):**
   $$\mathcal{L}_{\text{SFT}} = \frac{\sum_{t=1}^{T-1} \mathbb{I}(y_{t+1} \neq -100)\left(-\log \frac{\exp(\ell_{t,y_{t+1}})}{\sum_v \exp(\ell_{t,v})}\right)}{\sum_{t=1}^{T-1} \mathbb{I}(y_{t+1} \neq -100)}, \qquad \text{PPL} = \exp(\min(\mathcal{L}_{\text{val}}, 30))$$
   *Ex:* $\mathcal{L}_{\text{val}} = 4.1989 \Rightarrow \text{PPL} \approx 66.61$.
6. **Head-LoRA (`track_b/train.py:63`):** $W_{\text{eff}} = W_0 + \frac{\alpha}{r}BA$ ($r=4, \alpha=8 \Rightarrow \text{scale}=2.0$, dropout $0.05$, $B_0=\mathbf{0}$).
7. **Partial-Window Accumulation & Gradient Clipping (`track_b/train.py:93-99`):** $g_{\text{size}} = \min(A, N_{\text{batches}} - \lfloor s/A\rfloor A)$, $\tilde{\mathcal{L}}_s = \mathcal{L}_s / g_{\text{size}}$; clip global norm $\|\mathbf{g}\|_2 \le 1.0$.
8. **Warmup + Cosine LR (`track_c/train.py:30`):** $\eta(s) = \eta_{\max}\min\left(1, \frac{s+1}{\max(1, \lfloor S/10\rfloor)}\right)\cdot \frac{1}{2}\left(1+\cos\left(\frac{\pi s}{S}\right)\right)$.
9. **Temperature Sampling (`track_c/model.py:55`):** $p_v = \text{softmax}(\ell_v / \max(\tau, 0.01))$.
10. **Pilot Evaluation Gate (`evaluate_pilot.py:44-45`):** $\Delta_{\text{rel}} = \frac{\mathcal{L}_{\text{base}}-\mathcal{L}_{\text{adapter}}}{\mathcal{L}_{\text{base}}}$; passes iff $\Delta_{\text{rel}}\ge 0.02$, $D_{\text{adapter}}/N \ge 0.90$, $D_{\text{adapter}} \ge D_{\text{base}}$, truncation $=0$. *Pilot:* $(3.632853-3.629028)/3.632853 = 0.001053\,(0.1053\%) < 0.02 \Rightarrow \text{Fail}$.
11. **Group Split & Jaccard Audit (`prepare.py:20-21`, `audit_pilot.py:21`):** $\text{int}(\text{SHA256}(g)_{[0:8]}, 16) \bmod 100$ ($<80$ train, $80..89$ val, $\ge 90$ test); $J(S_x, S_y) = \frac{|S_x \cap S_y|}{|S_x \cup S_y|} < 0.65$.
12. **App Metrics:** Resume coverage $= \text{round}(100|F \cap R|/|R|)$ (`null` if $|R|=0$, `resumes.py:22`; e.g., $2/3 \to 67\%$); Role coverage $= \text{round}(100|K \cap S_r|/|S_r|)$ (`profile.py:40`); Quiz/Coding $= \text{round}(100 N_{\text{ok}}/N_{\text{tot}})$; Web Audio RMS (`InterviewMonitor.tsx:29`): $\text{Level}=\min(100,\text{round}(500\sqrt{\frac{1}{256}\sum_{k=0}^{255}(\frac{v_k-128}{128})^2}))$.

### Part B: Theoretical Formulas (Handled by PyTorch / PEFT / bitsandbytes)
- **AdamW** ($\beta_1=0.9, \beta_2=0.999, \epsilon=10^{-8}, \lambda=0.01$ or $0.1$), **Chain rule** terminating at `lm_head.lora_{A,B}` (zero backbone gradients), **GQA** ($6:1$ Q-to-KV sharing), **NF4** 16-bin quantile quantization.
- **Not Implemented in Code:** Precision, Recall, F1-score, Confusion Matrix, Specificity, Sensitivity, and AUC-ROC are **not** computed anywhere in the codebase (only Accuracy in `CareerModel`, loss/PPL in Track B/C, and binary keyword diagnostics in `evaluate_pilot.py`).

---

## 6. Model Training & Experimental Results

**Hardware:** NVIDIA GeForce RTX 3050 Laptop GPU (4 GB VRAM), ~16 GB RAM, `.gpuvenv` (Python 3.12, `torch==2.8.0+cu128`, `transformers==4.57.6`, `peft==0.21.2`, `bitsandbytes==0.50.2`, `accelerate==1.15.0`).

| Run / Artifact | Mode & Model | Data (Tr / Val / Te) | Key Hyperparams | Peak VRAM (Alloc/Res) | Measured Metrics | Outcome |
|---|---|---|---|---|---|---|
| **`placement-pilot-v1`** (`docs/validation/placement-pilot-training.json`) | Track B `head-lora` CUDA NF4, `r=4, α=8`, 613,888 trainable | `curated-pilot-v1` (68 / 17 / 17) | `ep=2, b=1, acc=16, ctx=256, lr=1e-4` | **1991.93 / 2058 MiB** | Val Loss: `4.2021` $\to$ Ep1 `4.2008` $\to$ Ep2 **`4.1989`** (PPL `66.61`) | Trained locally; **rejected** |
| **`placement-pilot-evaluation`** (`placement-pilot-evaluation.json`) | Paired `base` vs `placement-pilot-v1` | `curated-pilot-v1` test (17) | `do_sample=False, max_new=128` | CUDA | Base `3.632853` (`10/17`) vs Adapter `3.629028` (`10/17`), **0.1053%** gain, 0 trunc | **Failed Gate** (`ADR-031`) |
| **`qwen-laptop-stability`** | Track B `head-lora` CUDA | `ml/data/placement` (33 / 2) | `ep=1, b=1, acc=16, ctx=256, lr=1e-4` | **1991.93 / 2056 MiB** | Val Loss: `3.7472` $\to$ `3.7404` (PPL `42.12`) | VRAM stability check |
| **`qwen-laptop-smoke`** | Track B `head-lora` CUDA | `ml/data/placement` (2 / 2) | `ep=1, b=1, acc=2, ctx=128, lr=1e-4` | **1991.93 / 2056 MiB** | Val Loss: `3.7472` $\to$ `3.7450` (PPL `42.31`) | Smoke check |
| **`gpu-stress-result`** (`validate_gpu_adapter.py`) | Reloaded `qwen-laptop-stability` | Synthetic 256-tok (128 sup) | 1 step, `lr=1e-4, b=1` | **2006.79 / 2056 MiB** | Loss `0.5218`; frozen grads `None`; embeddings unchanged | Verified reload & headroom |
| **`head-only-smoke`** / **`head-lora-fixture`** / **`qwen-pipeline-check`** / **`smoke-b`** | CPU `random-baseline` (tiny 1L Qwen2) | `ml/data/placement` (33/2 or 2/2) | `ep=1, ctx=128, lr=2e-4` | CPU | Val Loss: `4.0129` $\to$ `3.9822` / `4.0122` / `4.0115` / `4.0117` | Code-flow smoke checks |
| **`smoke-c`** & **`smoke-c-sft`** | Track C `TinyLM` (47,616 params) CPU | `pretrain.txt`/`validation.txt`; SFT on `ml/data/placement` | Pre: `steps=8, ctx=32, b=2, lr=3e-4`; SFT: `ep=1, lr=1e-4` | CPU | Pretrain Val `6.0812` (PPL `437.54`, 512 tok); SFT Val `5.9203` | Scratch plumbing checks |

**Why Pilot Failed (`PLACEMENT_PILOT_REPORT.md`):** Only 68 examples × 2 epochs tuning 613,888 `lm_head` LoRA parameters over a frozen backbone shifted loss by 0.1053%. Qualitative inspection found fabricated-achievement encouragement (`behavioral-6`), false `COUNT(*)` NULL claims (`sql-6`), hallucinated Docker advice (`resume_jd-6`), recommending training on test answers (`mcq_ai_ml-6`), English answers to Hinglish prompts (`communication_hinglish-6`), and keyword-diagnostic false positives.

---

## 7. Code-Level Reference, Stack & Verification

- **Database (`backend/app/db.py`):** `users` (`id, email, name, password_hash, role, profile`), `sessions` (`token_hash, user_id, csrf, expires`), `records` (`id, user_id, kind, data, created`).
- **API Endpoints (`/api`, `backend/app/modules/`):**
  - `auth.py`: `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `POST /auth/logout`, `POST /auth/password` (revokes all sessions).
  - `profile.py`: `PUT /profile`, `POST /assessments`, `GET /dashboard`, `GET /history`, `DELETE /history/{id}`, `GET /admin/summary` (admin role).
  - `resumes.py`: `POST /resumes/parse` (PDF $\le 20$p / DOCX $\le 10$ MB expanded / TXT, 2 MB cap), `POST /resumes/analyze`, `GET /resumes`.
  - `quizzes.py`: `GET /quizzes/topics`, `POST /quizzes/start`, `POST /quizzes/{id}/submit` (atomic CAS `quiz-pending -> quiz`).
  - `interviews.py`: `GET /interviews/status`, `POST /interviews/start`, `GET /interviews`, `POST /interviews/{id}/answer` (CAS + Pydantic `Feedback`).
  - `coding.py`: `GET /coding`, `GET /coding/attempt/active`, `POST /coding/start` (`START_LOCK`), `POST /coding/attempt/{id}/end`, `POST /coding/submit` (deadline + `run_token` CAS + Docker).
  - `knowledge.py`: `GET /knowledge`; `coach.py`: `POST /coach`; `main.py`: `GET /health`.
- **Taxonomy (`taxonomy.py`):** 20 skills (`Python, JavaScript, TypeScript, Java, SQL, React, Git, Docker, Machine learning, Deep learning, NLP, DSA, OOP, Operating systems, Networking, Communication, FastAPI, Kotlin, Firebase, Testing`); 4 roles (`Frontend developer`, `Backend developer`, `ML engineer`, `Android developer`).
- **Coding Families (`coding_bank.py`, 32 × 10 + 2):** `count-threshold, sum-threshold, filter-multiples, rotate, chunks, clamp, run` (Arrays); `window-sum, window-max, window-distinct, vowel-window` (Sliding window); `subarray-sum, pair-count, frequency` + `two-sum` (Hashing); `kth, topk, lower-bound, distance` (Sorting/search); `reverse-chunks, caesar, repeat-filter, distinct-substrings` (Strings); `remove-runs` + `balanced` (Stacks); `base-digits, divisors, mod-powers` (Math); `stairs, coin-change` (DP); `matrix-threshold, matrix-clamp` (Matrices); `islands` (Graphs); `prefix-mod` (Prefix sums).
- **Exact Locked Stack:** Backend (`.venv`, Python 3.14): `fastapi==0.162.0`, `SQLAlchemy==2.1.6`, `pydantic==2.14.1`, `argon2-cffi==25.1.0`, `httpx==0.28.1`, `pypdf==6.21.2`, `python-docx==1.2.0`, `uvicorn==0.54.0`, `pytest==9.1.1`. Frontend (Node 24): `react@^19.0.0`, `typescript@~5.7.2`, `vite@^6.0.7`, `vitest@^4.1.12`, `@testing-library/react@^16.3.0`. ML (`.gpuvenv`, Python 3.12): `torch==2.8.0+cu128`, `transformers==4.57.6`, `peft==0.21.2`, `bitsandbytes==0.50.2`, `accelerate==1.15.0`.
- **Verified Tests & Acceptance (`VERIFICATION.md`, `VOICE_CODING_VALIDATION.md`):** Backend **15/15** tests passed; Frontend **20/20** tests + production build passed; ML **5/5** test suites passed; real Docker challenge passed **7/7** with refresh timer/draft restoration; real Ollama Qwen interview + browser camera/mic/fullscreen acceptance verified.
- **Key Limitations & Future Work:** Pilot adapter not promoted (baseline `qwen2.5:1.5b` has observed reasoning/Hinglish errors); 13,600 packs remain `reviewed: false`; browser `SpeechRecognition` may use vendor servers (no offline Whisper); single-worker local locks (`SQLite`, `START_LOCK`, `_gate`); `CareerModel` lacks real dataset; OCR, vector RAG, Postgres migration, and GGUF export remain unimplemented.

---

## 8. Reproduction Commands & Ethical Safeguards

```powershell
# Run app
.\scripts\setup-ollama.ps1 -Model qwen2.5:1.5b -Pull
docker build -t placement-runner:local infra/runner
.\scripts\start.ps1 -SkipInstall

# Run tests
.\.venv\Scripts\python.exe -m pytest backend/tests ml/tests/test_data.py -q
npm.cmd --prefix frontend test && npm.cmd --prefix frontend run build
.\.gpuvenv\Scripts\python.exe -m pytest ml/tests -q

# Laptop GPU pilot & evaluation
.\scripts\setup-gpu.ps1
.\.gpuvenv\Scripts\python.exe -m ml.track_b.train --mode head-lora --device cuda --qlora --rank 4 --model ml/models/qwen-1.5b --data data/curated-pilot-v1 --out ml/outputs/placement-pilot-v1 --batch 1 --context 256 --accumulation 16 --epochs 2 --lr 0.0001
.\.gpuvenv\Scripts\python.exe -m ml.track_b.evaluate_pilot
```

**Ethics & Continuity (`AGENTS.md`, `DECISIONS.md`):** No automated hiring/cheating verdicts; no training on private student records or browser recordings; all 36 ADRs (`ADR-001`–`ADR-036`) and `docs/history/CHAT_RECORD.jsonl` preserve verifiable evidence boundaries.
