# Placement pilot validation - 25 November 2026

Status: **trained locally, rejected for live promotion**. The app continues using its existing Ollama Qwen2.5 1.5B baseline. This baseline is also fallible; the evaluation is not an endorsement of its answer quality.

## Data and review

The review bank has 17 categories with 800 questions each (13,600 total). It is not a certified training set. A sampled CodeAlpaca triangle solution is underspecified/incorrect; a React effect answer needs the Strict Mode/remount caveat. MCQ source answer-position bias was severe. Derived options now have balanced, reproducibly shuffled positions and reversible source mappings. Four full MCQ packs have A/B/C/D counts of 200 each. All bulk records remain unreviewed.

A separate original pilot has 102 individually authored and assistant-editorially-reviewed Q/A examples: 68 training, 17 validation, 17 test, covering all 17 categories. This is not independent human annotation. IDs/groups and exact prompts are separate across splits; lexical overlap checks cannot prove semantic independence. Simple arithmetic, SQL and Python targets have executable checks. No private student records or reserved public benchmarks were used.

## Training evidence

Exact base revision: 989aa7980e4cf806f80c7fef2b1adb7bc71aa306. RTX 3050 Laptop, 4 GB VRAM; isolated .gpuvenv. NF4 frozen base, rank-4 lm_head-only LoRA, 613,888 trainable parameters, batch 1, accumulation 16, context 256, learning rate 0.0001, two epochs. Peak allocation 1991.928 MiB; reserved 2058 MiB. Validation loss changed from 4.202124 to 4.198859. Oversized examples now fail explicitly rather than silently losing answer tokens.

Saved adapter: ml/outputs/placement-pilot-v1. Reproducible evidence: validation/placement-pilot-training.json and validation/placement-pilot-evaluation.json. Local model paths are used; the metrics CLI revision field says main, but the downloaded checkpoint identity is recorded in ml/models/qwen-1.5b/source.json.

## Paired held-out results

| Measure | Frozen base | Candidate |
|---|---:|---:|
| Held-out token-weighted loss | 3.632853 | 3.629028 |
| Narrow keyword diagnostics | 10/17 | 10/17 |
| Generation token-limit hits | 0 | 0 |

Relative loss improvement is 0.1053%, below the predeclared 2% requirement. Diagnostic pass fraction is 58.8%, below 90%. These are small-sample engineering checks, not accuracy estimates. Same deterministic generation and 128-token limit were used for both candidates. The training test set was not used to select epochs.

## Qualitative inspection

Inspection of the 17 candidate outputs rejects promotion independently of numeric gates. The behavioral response encourages presenting hypothetical events as real achievements. SQL correctly names COUNT(*) but falsely says all-NULL rows are ignored. Resume matching assumes Docker evidence that the question never supplies. Project discussion claims one correct answer establishes universal correctness. AI/ML recommends training on test answers. SAP guidance blurs tutorial exposure and production experience. Hinglish is answered in English. Hash-collision reasoning adds false suggestions about input similarity. Verbal correction changes the plural subject. Several remaining answers are plausible but incomplete.

The keyword diagnostic has false positives: behavioral, SQL and resume answers match words while giving incorrect advice. Its original results are preserved for audit; 10/17 must never be presented as measured accuracy. Future evaluation needs independently reviewed semantic rubrics and a new untouched test set. Do not optimize against these now-inspected 17 questions.

## Application checks and limits

Session expiry now returns the UI to sign-in with a message; a delayed 401 from an older session cannot clear a newly established session, and wrong login credentials do not trigger an unrelated expiry event. Frontend tests: 12 passed; TypeScript/Vite build passed. Backend/data tests: 13 passed. Frozen-head regression tests: 2 passed. Additional training-data guard regressions: 2 passed. API health and frontend HTTP reachability passed. These automated checks do not constitute new physical camera/microphone or exhaustive end-user acceptance testing.

Next substantive work is independent content review, broader group-separated labelled examples and a representative semantic evaluation. Full 13,600-row tuning is deliberately not run with unverified reference answers. Head-only scope remains as requested; changing adaptation scope requires an explicit new decision. No adapter merge, GGUF export or live promotion occurred.
