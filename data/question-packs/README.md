# Placement question packs

Created 24 November 2026. 17 categories, 800 questions each, 13,600 distinct normalized question texts. Both JSONL (complete structured records) and UTF-8 CSV (including options/rubrics) are included.

7,795 items have reference answers (mostly source-provided and unverified); 5,805 are question-only. 3,944 items are original programmatic scenario/number-sequence variants. These counts do not imply independent concepts or human-reviewed quality.

| Category | Questions | With reference answers | Original variants |
|---|---:|---:|---:|
| [mcq_ai_ml](mcq_ai_ml.csv) | 800 | 800 | 0 |
| [mcq_frontend](mcq_frontend.csv) | 800 | 800 | 0 |
| [mcq_devops](mcq_devops.csv) | 800 | 800 | 0 |
| [mcq_sap](mcq_sap.csv) | 800 | 800 | 0 |
| [coding](coding.csv) | 800 | 800 | 0 |
| [sql](sql.csv) | 800 | 800 | 0 |
| [aptitude](aptitude.csv) | 800 | 800 | 0 |
| [technical_cs](technical_cs.csv) | 800 | 0 | 0 |
| [behavioral](behavioral.csv) | 800 | 0 | 650 |
| [system_design](system_design.csv) | 800 | 0 | 657 |
| [verbal](verbal.csv) | 800 | 675 | 65 |
| [hr](hr.csv) | 800 | 0 | 800 |
| [project_discussion](project_discussion.csv) | 800 | 0 | 800 |
| [study_planning](study_planning.csv) | 800 | 0 | 800 |
| [logical_reasoning](logical_reasoning.csv) | 800 | 720 | 172 |
| [resume_jd](resume_jd.csv) | 800 | 0 | 0 |
| [communication_hinglish](communication_hinglish.csv) | 800 | 800 | 0 |

## How to use
Open CSV files for review, or read JSONL one physical newline at a time (some source text includes Unicode separators). Do not use str.splitlines() for arbitrary JSONL text.

All rows are reviewed:false. These are question-bank candidates, not a ready-to-train SFT corpus. Original open-ended prompts provide review rubrics, not fabricated ideal answers. Source answers still need factual review; code needs sandboxed execution; MCQs need semantic review of answer and distractors. Structural validation cannot prove correctness.

Scenario variants share topic, context and constraint templates. Keep group_id families in the same split. Exact question-text deduplication passed globally; near duplicates and semantic overlap have not been exhaustively eliminated. Use a separate untouched evaluation set. MBPP and ML Systems Interview Bench are excluded from these practice packs.

HR is general preparation, behavioral uses STAR-style prompts, project discussion addresses implementation decisions. Resume/JD questions use synthetic resumes; these are not supervised resume/JD matching pairs. Communication/Hinglish examples are general language practice, not all interview-specific. Technical CS questions include several subjects rather than 800 per CS subtopic. The four MCQ tracks are AI/ML, frontend (React), DevOps and SAP.

## Sources and attribution
Source repository, revision and declared license are attached to each JSONL record. Original programmatic scenarios are CC0-1.0. Source cards/license files are copied into sources/; source licensing is not a guarantee that all upstream content rights or labels are correct.

Placement MCQs: Rudra Kumar Gupta, original https://www.kaggle.com/datasets/rudrakumargupta/prepmaster-placement-and-interview-quiz-questions ; MIT mirror https://huggingface.co/datasets/haoxianc/rudrakumargupta_prepmaster-placement-and-interview-quiz-questions .

Other sources: https://huggingface.co/datasets/sahil2801/CodeAlpaca-20k (CC-BY-4.0 card); https://huggingface.co/datasets/b-mc2/sql-create-context (CC-BY-4.0 card, derived from WikiSQL/Spider); https://huggingface.co/datasets/openai/gsm8k (MIT); https://huggingface.co/datasets/adithegod/asked_before_cs_interview_questions (CC-BY-4.0); https://huggingface.co/datasets/michaelozon/candidate-matching-synthetic (MIT); https://huggingface.co/datasets/DSMJ910/hinglish-instruct-10k (Apache-2.0 card, synthetic, credits Muskan Jaiswal).

## Rebuild and verify
From the project root:
```powershell
./.venv/Scripts/python.exe -m ml.common.build_question_packs
./.venv/Scripts/python.exe -m ml.common.verify_question_packs
```

Download additional source rows using ml.common.download_catalog in the separate ML environment. Raw catalog and source snapshot details are in docs/dataset-catalog-snapshots.json. The raw catalog contains material not selected into these packs (including HR operations/legal content); do not blindly mix all raw rows into training.

## Answer position audit (25 November 2026)

MCQ options are deterministically shuffled to balance correct answer letters within each category. The four 800-MCQ packs have 200 answers per letter. JSON rows retain source_answer_letter and option_mapping_new_to_source for reversibility; raw source files are unchanged. Mapping integrity is verified by verify_question_packs.py. This corrects position bias only; all rows remain reviewed:false. See answer-position-audit.json.
