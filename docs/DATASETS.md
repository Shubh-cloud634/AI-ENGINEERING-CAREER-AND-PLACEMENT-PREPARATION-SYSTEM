# Dataset registry and source review

Checked 27 October 2026. These are discovery candidates, not a downloaded/cleared training corpus. Review each exact revision, source-level rights and data quality before use. The application does not scrape a competitor or upload student data.

| Source | Purpose | Review status |
|---|---|---|
| https://huggingface.co/datasets/michaelozon/candidate-matching-synthetic | Resume/job matching experiments | Card checked: synthetic, MIT listed. Inspect actual split names and entity IDs; do not assume a `train` split. |
| https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu | Small educational pretraining subset | Card checked: ODC-BY listed. Underlying web-content rights/provenance need review. Sample conservatively. |
| https://huggingface.co/datasets/HuggingFaceFW/fineweb | General pretraining | Candidate from supplied reference; audit chosen revision before acquisition. |
| https://huggingface.co/datasets/cerebras/SlimPajama-627B | Alternative pretraining mixture | Candidate; audit component licenses and deduplication. |
| https://dumps.wikimedia.org/ | Structured encyclopedic text | Candidate; preserve applicable attribution/share-alike obligations. |
| https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k | General instruction following | Candidate; normalize messages, inspect rights and contamination. |
| https://huggingface.co/datasets/OpenAssistant/oasst1 | Human conversational instruction data | Candidate; inspect language, conversation trees and license. |
| https://huggingface.co/datasets/databricks/databricks-dolly-15k | Small instruction baseline | Candidate; review share-alike/attribution before combining. |
| https://huggingface.co/datasets/Anthropic/hh-rlhf | Preference-learning experiment | Candidate; not placement-specific. Preference optimization is not implemented. |
| https://huggingface.co/datasets/bigcode/the-stack-v2 | Code pretraining research | Candidate; access agreements and source-code licenses must be handled. Not bulk downloaded. |
| https://huggingface.co/datasets/keerthanshetty/resume-skill-extractor-dataset | JD skill extraction | Candidate; verify machine labels, source provenance and license. |
| https://huggingface.co/datasets/anuj6316/Interview_Questions | Interview question generation | Candidate; audit correctness, source rights and split contamination. |
| https://huggingface.co/datasets/google-research-datasets/mbpp | Held-out coding evaluation | Candidate; preserve benchmark splits and check terms. |

The unnamed ML/AI engineer dataset from the paste had no exact repository identifier; no identifier has been invented for it.

Starting domain mixture from the supplied plan: technical Q&A 25%, interview questions/follow-ups 20%, answer evaluations 20%, resume/job tasks 15%, quiz explanations 10%, behavioral/HR 10%. Treat this as a hypothesis and rebalance using held-out errors.

Local fixtures in `data/samples` are original synthetic text dedicated to pipeline testing under CC0-1.0. They are not a representative evaluation dataset. The preparation script's `reviewed` flag is a workflow gate, not an automated legal or content-quality certification.

Model baseline card checked: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct (Apache-2.0 listed). The existing Ollama llama3.1 model has its own terms; verify those before redistribution or hosting.


## Qwen update: 24 November 2026
See [QWEN_PLAN.md](QWEN_PLAN.md) for the rechecked shortlist, licenses, exact-revision acquisition commands and domain mixture. OpenCodeInstruct is the coding candidate; MBPP is evaluation-only. The earlier Interview_Questions URL returned 401 and is not approved for use.
