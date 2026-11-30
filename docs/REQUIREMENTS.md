# Requirement traceability

The first two supplied chat files are byte-identical (SHA-256 `7D71A88261AE803BA940C34E9E645D6F2355CA06F938316D3CADAE8C2B324AA5`). The third repeats the architecture discussion and includes the Week 1–13 project-report narrative. Filename references to six JPGs are present, but the images themselves were not supplied.

| Request/reference | Delivery | Status |
|---|---|---|
| Separate frontend/backend and feature modules | React modules, FastAPI routers, shared main composition | Implemented |
| Login/authentication/authorization/hashing | Argon2id, revocable hashed sessions, role and owner checks, CSRF, password change | Implemented and tested |
| Ollama for live interview now | Existing llama3.1:8b, persisted text dialogue, follow-ups, feedback | Integrated; see verification for live test |
| Resume upload and extraction | PDF/DOCX/TXT; skill evidence, section presence, text persistence | Implemented; no OCR |
| Resume vs job matching | Explicit keyword coverage, missing skills and roadmap | Implemented deterministic baseline; semantic matching not claimed |
| Self-assessment | Ratings saved separately from quiz evidence | Implemented |
| Quizzes | Original 16-question bank, server grading, explanations/history | Implemented foundation level; adaptive difficulty deferred |
| Coding practice | Two Python challenges and isolated Docker adapter | Implemented; Docker engine required |
| Progress/learning recommendations | Dashboard, activity, history/export/delete and role coverage | Implemented rule baseline |
| Learning knowledge base | Original local notes with keyword retrieval | Implemented; vector RAG deferred |
| Plan B | LoRA/optional QLoRA, assistant-only loss, validation metrics | Pipeline implemented; no production fine-tune performed |
| Plan C | BPE tokenizer, custom Transformer, pretrain/resume/generate | Pipeline implemented; smoke test only |
| Custom DL career model from report | Separate structured neural classifier pipeline | Research only; not trained on real student outcomes |
| Decision catalog | ADR-001 through ADR-020 | Included |
| Project report / 13-week plan | Honest report with actual state and proposed milestones | Included; no invented historical completion |
| REA if necessary | Not needed: public APIs and original code suffice | Rationale ADR-015 |
| Kotlin/Firebase | Earlier report architecture, superseded for this delivery by explicit web folders | Not implemented |
| Voice recording / private speech | Text interview and optional browser read-aloud | Local STT/TTS deferred |

Additional safeguards added: record ownership tests, cross-site request protection, login throttling, password-change session revocation, explicit model outage handling, data export/deletion, test/train group separation, and no automatic reuse of resumes for training.

Additional requested live controls are implemented: camera/microphone monitoring, optional local recording, fullscreen, timer, focus-change log and connectivity notices. See [live interview guide](LIVE_INTERVIEW.md). Speech transcription and automated proctoring are not included.
