# Expanded dataset catalog: 24 November 2026

Completed raw-source downloads: 59,046 rows across 14 source/config entries. These include train candidates, question-only sets and evaluation-only data; they are not all approved training examples. Existing earlier 100-row samples are not added to this count.

The final review pack contains 17 categories x 800 = 13,600 questions. See ../data/question-packs/README.md for counts, reference-answer coverage, sources and limitations. JSONL and CSV are included.

OpenCodeInstruct and OASST expanded downloads were cancelled after repeated remote timeouts. Their earlier 100-row samples remain available. CodeAlpaca provides the coding pack instead. MUGILAN33 HR source was excluded because its license is missing and its JSON file is approximately 1.2 GB. Original HR and behavioral questions fill the coverage gap. No restricted RecruitView material was downloaded.

Question counts are not a quality metric. Original templates create scenario variants, not independent competencies. Source answers have not all been checked; no model was trained in this step. ARC carries share-alike terms and remains separate in the raw catalog. The HR-ops raw source includes unrelated legal/tool-calling rows that require task filtering. MBPP and ML systems benchmarks remain evaluation-only.

Verification: 17 categories, 800 rows each, global normalized exact question duplicates 0; SHA256 and MCQ answer structure verified; generated arithmetic sequence answers recomputed. Near-duplicate analysis and human rubric review remain necessary before SFT.
