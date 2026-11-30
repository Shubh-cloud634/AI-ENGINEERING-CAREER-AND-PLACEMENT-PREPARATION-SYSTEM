# Project report: AI Engineering Career and Placement Preparation System

Project reference: PSB4 (as supplied in the pasted report). Implementation date: 27 October 2026.

## Abstract

Placement Studio is a modular local application that helps students practice interviews, inspect resume-to-job skill coverage, take quizzes, solve coding challenges and reflect on progress. A locally hosted language model provides interview dialogue. Deterministic assessment components provide inspectable evidence. Two independent research tracks explore parameter-efficient specialization and language-model pretraining from scratch.

## Problem and objectives

Students need repeated practice and specific feedback, while commercial inference services introduce cost and connectivity dependencies. This project aims to provide a personally controlled preparation workflow, preserve assessment history, explain scoring, protect accounts and establish reproducible model-development pipelines. It does not automate hiring or predict placement success.

## Architecture

The React/TypeScript frontend composes feature modules in a single authenticated workspace. FastAPI exposes domain-specific routers and verifies every authenticated record operation. SQLAlchemy persists users, sessions and preparation records to SQLite. Argon2id hashes passwords. Ollama runs locally and is called only by the backend. Python code challenges use restricted Docker containers. PyTorch research jobs run outside the web API in a separate environment.

The older supplied report describes Kotlin/Firebase. This implementation deliberately follows the user's newer frontend/backend web request. No Android integration, Firebase connectivity or historic deployment is claimed.

## Module descriptions

1. Identity: account registration, login/logout, password changes, session expiry/revocation, CSRF and roles.
2. Profile: target role, optional academic details and declared skills.
3. Resume studio: document parsing, skill evidence, job requirement coverage and suggestions.
4. Interview room: technical/HR/behavioral/project sessions, resume context, adaptive questions and formative feedback.
5. Quizzes: original question bank, server-side grading and explanations.
6. Coding practice: Python solutions evaluated by hidden deterministic tests in isolated containers.
7. Reflection and analytics: self-ratings remain separate from completed quiz performance; persisted history and export.
8. Knowledge: local curated notes and keyword search.
9. Model lab: separate Track B, Track C and structured career-model code, with explicit training status.

## Methodology and evaluation

Development follows requirement mapping, modular implementation, security-boundary testing, frontend build validation, local integration tests and a small model smoke experiment. Interview outputs are not treated as authoritative assessments: feedback is schema-validated and labelled model-generated. Resume scores are defined as recognized skill coverage, not hidden ATS estimates. Real model claims require independent held-out data, baseline comparisons and human rubric review.

## Week 1–13 plan and evidence status

Weeks 1–6 below summarize the supplied text; the original images were unavailable. Weeks 7–13 remain a proposed academic schedule, not a backdated statement of work completed. Dates in the original chat are not used as proof of completion.

| Week | Supplied or proposed milestone | Evidence to collect |
|---|---|---|
| 1 | Requirement analysis, survey and problem definition | Approved scope, cited literature matrix |
| 2 | Functional/non-functional requirements and architecture | Traceability matrix and architecture diagram |
| 3 | Database/UI design; earlier Android plan | Schema and versioned interface designs |
| 4 | Identity/data integration; earlier Firebase plan | Authentication tests and access-control review |
| 5 | Student profile and persistence | Profile workflow and owner-isolation tests |
| 6 | Placement dashboard | Usability review and integration screenshots |
| 7 | Collect and preprocess reviewed datasets | Source registry, licenses, fingerprints, split manifest |
| 8 | Build custom model architecture and baseline | Model configuration, causal-attention tests, parameter count |
| 9 | Train initial models | Checkpoints, training curves, token/compute budget |
| 10 | Evaluate and tune | Held-out results, per-task error analysis, ablations |
| 11 | Integrate an approved model through backend APIs | Model version, API contract, regression benchmarks |
| 12 | Recommendations and skill-gap workflow | Transparent scoring and student usability feedback |
| 13 | System testing and documentation | Security/integration results, reproducible setup, limitations |

## Current deliverable and limitations

Application source and research pipelines are provided. Actual verification belongs in VERIFICATION.md. No reviewed large placement corpus or production specialist checkpoint has been trained as part of this build. Fixtures only validate mechanics. Microphone transcription, vector retrieval, calibrated semantic resume matching, email recovery, adaptive quiz difficulty, production distributed infrastructure and Android are future work. Docker must be available to run coding challenges.

## Future research

Collect consented, de-identified, expert-reviewed examples; split by student/source document to prevent leakage. Compare the base model, a LoRA adapter and the small from-scratch model using consistent prompts and budgets. Report rubric agreement, invalid JSON rate, question relevance, factuality and latency. For career classification, assess class imbalance, per-role recall and calibration; do not use protected traits or infer hiring eligibility.

## Conclusion

The implementation establishes a usable local preparation workflow and reproducible research boundaries. Further claims about educational effectiveness or model quality require measured results from real reviewed data and student studies.
