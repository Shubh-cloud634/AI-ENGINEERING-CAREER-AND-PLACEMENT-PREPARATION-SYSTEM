# Runnable coding practice catalogue

322 questions in 11 topics: 32 original algorithm families with 10 parameter variants each, plus two foundational exercises. Variants are labelled in the app and exported JSON; they are not separate algorithm inventions.

Generated from backend/app/coding_bank.py and the two original entries in backend/app/modules/coding.py. Reproduce the public export with `.venv/Scripts/python.exe scripts/export-coding-bank.py`. Hidden cases/reference functions remain server-side and are not included in questions.json or API problem payloads. The manifest contains the SHA256, counts and review scope.

Each question specifies its Python solve signature, example, input constraints and suggested time limit. Reference functions generate 2,389 test cases, with selected independent edge regressions. No independent expert review or all-question real-container execution is claimed. These are practice exercises, not automatically approved fine-tuning data. This original catalogue is separate from data/question-packs, whose source answers remain unverified.
