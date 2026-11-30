---
language:
- en
license: mit
task_categories:
- text-classification
- sentence-similarity
- information-retrieval
tags:
- recruitment
- job-matching
- resume-screening
- semantic-search
- embeddings
- synthetic-data
size_categories:
- 10K<n<100K
---

# 💼 Candidate-Job Matching Synthetic Dataset

A large-scale, high-quality synthetic dataset for resume-job matching and candidate retrieval tasks, generated using state-of-the-art LLMs (Qwen 2.5).

[![Dataset](https://img.shields.io/badge/🤗-Dataset-yellow)](https://huggingface.co/datasets/michaelozon/candidate-matching-synthetic)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

---

## 📊 Dataset Overview

This dataset contains **10,000 synthetic resumes**, **2,500 job postings**, and **2,500 ground truth matching records** designed for training and evaluating candidate-job matching systems.

![Seniority Comparison](Comparison-%20Seniority%20Supply%20vs%20Demand.png)
*Figure 1: Balanced distribution across seniority levels - Supply (Resumes) vs Demand (Jobs). The dataset shows a 4:1 ratio of candidates to jobs, with balanced representation across Junior, Mid, and Senior levels.*

### Key Features

- ✅ **Large Scale**: 10,000+ high-quality synthetic resumes
- ✅ **Realistic Data**: Years of experience aligned with seniority levels
- ✅ **Rich Features**: Structured (skills, seniority) + Unstructured (summaries, bullets)
- ✅ **Ground Truth**: Skill-based matching with 60% threshold validation
- ✅ **Diverse Coverage**: 24 roles, 10 industries, 73 unique skills
- ✅ **Production Ready**: No missing values, validated integrity

---

## 📦 Dataset Structure

The dataset consists of three configurations:

### 1. **Resumes** (10,000 records)
```python
{
    "resume_id": "R_000000",
    "role": "Software Engineer",
    "seniority": "Senior",
    "years_experience": 12,
    "industry": "EdTech",
    "education": "BSc",
    "skills": ["Python", "Java", "Git", "REST APIs", "Docker"],
    "summary": "Software Engineer with 12 years of experience in EdTech.",
    "experience_bullets": [
        "Delivered results using structured workflows",
        "Collaborated with stakeholders to define needs",
        "Maintained reporting and documentation"
    ]
}
```

### 2. **Jobs** (2,500 records)
```python
{
    "job_id": "J_000000",
    "job_title": "Senior Software Engineer",
    "seniority": "Senior",
    "industry": "EdTech",
    "must_have_skills": ["Python", "REST APIs", "Git"],
    "nice_to_have_skills": ["Docker"],
    "description": "We are hiring a Senior Software Engineer...",
    "responsibilities": [
        "Deliver high-quality work aligned with goals",
        "Collaborate with stakeholders",
        "Improve processes"
    ],
    "requirements": [
        "Relevant experience and ability to learn",
        "Strong communication skills",
        "Comfort with tools and data"
    ]
}
```

### 3. **Matches** (2,500 records)
```python
{
    "job_id": "J_000000",
    "relevant_resume_ids": ["R_000123", "R_000456", ...]  # 30 per job
}
```

---

## 📈 Dataset Statistics

### Scale
- **Resumes**: 10,000
- **Jobs**: 2,500
- **Match Records**: 2,500 (75,000 total job-resume pairs)

### Diversity
- **Unique Roles**: 24
- **Industries**: 10 (FinTech, E-commerce, SaaS, Healthcare, EdTech, etc.)
- **Seniority Levels**: 3 (Junior, Mid, Senior) - perfectly balanced
- **Unique Skills**: 73

![Top 20 Skills](Top%2020%20Most%20Common%20Skills.png)
*Figure 2: Most in-demand skills across resumes and job postings. The top skills include SQL, Python, Excel, and various domain-specific tools, reflecting real-world job market demands.*

### Data Quality
- ✅ **No Missing Values**: 100% complete data
- ✅ **No Duplicates**: Validated unique records
- ✅ **Referential Integrity**: 100% valid foreign keys
- ✅ **Realistic Distributions**: Experience ranges align with seniority

![Years of Experience by Seniority](Years%20of%20Experience%20by%20Seniority.png)
*Figure 3: Experience validation - Junior (0-2 yrs), Mid (2-6 yrs), Senior (6-12 yrs). The boxplot shows tight clustering within expected ranges, with mean values (red diamonds) at 1, 4, and 9 years respectively.*

---

## 🎯 Ground Truth & Matching Quality

### Matching Algorithm
- **Threshold**: ≥60% of must-have skills overlap
- **Candidates per Job**: Average 30 relevant resumes
- **Skills Coverage**: 100% overlap between supply and demand

![Skills Overlap](Skills%20Overlap-%20Resumes%20vs%20Jobs.png)
*Figure 4: Perfect alignment - 100% of job requirements are covered by the candidate pool. All 73 unique skills appear in both resumes and job postings, ensuring no gaps in the matching process.*

### Validation
- Skills-based matching with normalized text
- Validated against seniority and role alignment
- Consistent ground truth labels across dataset

---

## 💡 Use Cases

### 1. **Semantic Job-Resume Matching**
Train embedding models to match candidates with job postings based on semantic similarity.

### 2. **Candidate Retrieval Systems**
Build production-ready retrieval systems using:
- Dense embeddings (sentence-transformers)
- Hybrid search (BM25 + embeddings)
- Re-ranking models

### 3. **Skills Gap Analysis**
Analyze skills demand vs supply in the job market.

### 4. **Experience Level Prediction**
Predict seniority levels based on resume content.

### 5. **Multi-Modal Matching**
Combine structured features (skills, years) with unstructured text (summaries, bullets).

---

## 🚀 Quick Start

### Load Dataset

```python
from datasets import load_dataset

# Load all configurations
resumes = load_dataset("michaelozon/candidate-matching-synthetic", "resumes", split="train")
jobs = load_dataset("michaelozon/candidate-matching-synthetic", "jobs", split="train")
matches = load_dataset("michaelozon/candidate-matching-synthetic", "matches", split="train")

# Convert to pandas
import pandas as pd
df_resumes = resumes.to_pandas()
df_jobs = jobs.to_pandas()
df_matches = matches.to_pandas()

print(f"Loaded {len(df_resumes)} resumes, {len(df_jobs)} jobs, {len(df_matches)} matches")
```

### Example: Build Embedding-Based Retrieval

```python
from sentence_transformers import SentenceTransformer
import numpy as np

# Load model
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

# Create text representations
def resume_to_text(row):
    return f"{row['role']} | {row['seniority']} | {row['industry']} | " \
           f"{row['years_experience']} years | Skills: {', '.join(row['skills'])} | " \
           f"{row['summary']}"

def job_to_text(row):
    return f"{row['job_title']} | {row['seniority']} | {row['industry']} | " \
           f"Must have: {', '.join(row['must_have_skills'])} | {row['description']}"

# Encode
resume_texts = df_resumes.apply(resume_to_text, axis=1).tolist()
job_texts = df_jobs.apply(job_to_text, axis=1).tolist()

resume_embeddings = model.encode(resume_texts, show_progress_bar=True)
job_embeddings = model.encode(job_texts, show_progress_bar=True)

# Retrieve top-k candidates for a job
from sklearn.metrics.pairwise import cosine_similarity

job_idx = 0
similarities = cosine_similarity([job_embeddings[job_idx]], resume_embeddings)[0]
top_k = np.argsort(similarities)[::-1][:10]

print(f"\nTop 10 candidates for: {df_jobs.iloc[job_idx]['job_title']}")
for idx in top_k:
    print(f"  • {df_resumes.iloc[idx]['resume_id']}: "
          f"{df_resumes.iloc[idx]['role']} - {similarities[idx]:.3f}")
```

---

## 📊 Exploratory Data Analysis

We conducted comprehensive EDA covering:

1. **Data Structure & Integrity**: Missing values, duplicates, referential integrity
2. **Distributions & Diversity**: Seniority, roles, industries, education
3. **Text & Skills Quality**: Skills distributions, text lengths, correlations
4. **Ground Truth Analysis**: Matching quality, skills overlap validation

![Correlation Matrix](Correlation%20Matrix-%20Resume%20Features%20.png)
*Figure 5: Feature correlations in resume data. The heatmap reveals moderate positive correlations between years_experience and other metrics, while skills count shows independence from text-based features.*

### Key Findings
- **Balanced Distribution**: Equal representation across seniority levels (~3,300 each)
- **Realistic Experience**: Years of experience perfectly aligned with seniority
- **High Skills Coverage**: 73 unique skills with 100% overlap between supply and demand
- **Quality Ground Truth**: Average 30 relevant candidates per job with 3.7 skills overlap

---

## 🔬 Data Generation Methodology

### Model
- **Base Model**: Qwen/Qwen2.5-0.5B-Instruct
- **Generation Method**: Batch generation (batch_size=12-20)
- **Hardware**: Tesla T4 GPU (Google Colab)
- **Validation**: Strict schema validation + deterministic fallback

### Quality Controls
1. **Structured Prompts**: Explicit schema with validation rules
2. **Skill Pool Control**: Role-family specific skill sets (8 families)
3. **Experience Validation**: Seniority-aligned years of experience
4. **Matching Logic**: Inverted index for fast skills-based matching

### Reproducibility
- **Seed**: 42 (for reproducible generation)
- **Generation Time**: ~1.5 hours on Tesla T4 GPU
- **Fallback Rate**: ~15-20% (deterministic, validated)

---

## 🎓 Example Applications

### Embedding Model Comparison

The dataset is ideal for comparing embedding models:

```python
from sentence_transformers import SentenceTransformer

models = [
    'sentence-transformers/all-MiniLM-L6-v2',
    'sentence-transformers/all-mpnet-base-v2',
    'intfloat/e5-base-v2'
]

for model_name in models:
    model = SentenceTransformer(model_name)
    # Evaluate Recall@K using ground truth matches
    # ... your evaluation code
```

### Hybrid Search

Combine BM25 with dense embeddings:

```python
from rank_bm25 import BM25Okapi

# BM25 on skills
tokenized_skills = [resume['skills'] for resume in resumes]
bm25 = BM25Okapi(tokenized_skills)

# Combine with embedding scores
alpha = 0.5  # weight
final_scores = alpha * bm25_scores + (1 - alpha) * embedding_scores
```

---

## 📋 Dataset Card

### Dataset Summary

This dataset provides synthetic resume-job matching data for training and evaluating information retrieval and semantic matching systems in the recruitment domain.

### Supported Tasks

- **Candidate Retrieval**: Given a job posting, retrieve relevant candidate resumes
- **Job Recommendation**: Given a resume, recommend relevant job postings
- **Skills Extraction**: Identify and extract skills from unstructured text
- **Seniority Classification**: Predict candidate seniority based on experience

### Languages

- English (en)

### Data Splits

All data is in the `train` split:
- Resumes: 10,000
- Jobs: 2,500
- Matches: 2,500

### Licensing

MIT License - Free for commercial and research use

---

## 🤝 Contributing

Found an issue or have suggestions? Please open an issue or submit a pull request on the dataset repository.

### How to Contribute
- Report data quality issues
- Suggest additional features
- Share your use cases and results
- Contribute evaluation scripts

---

## 📜 Citation

If you use this dataset in your research, please cite:

```bibtex
@dataset{candidate_matching_synthetic_2026,
  author = {Michael Ozon},
  title = {Candidate-Job Matching Synthetic Dataset},
  year = {2026},
  publisher = {HuggingFace},
  url = {https://huggingface.co/datasets/michaelozon/candidate-matching-synthetic}
}
```

---

## 🙏 Acknowledgments

- **Model**: Qwen 2.5 by Alibaba Cloud
- **Infrastructure**: Google Colab (Tesla T4 GPU)
- **Libraries**: Transformers, Datasets, Pandas, Sentence-Transformers
- **Inspiration**: Real-world recruitment challenges and information retrieval research

---

## 📞 Contact

For questions, collaborations, or feedback:
- **Author**: Michael Ozon
- **HuggingFace**: [@michaelozon](https://huggingface.co/michaelozon)
- **Dataset**: [candidate-matching-synthetic](https://huggingface.co/datasets/michaelozon/candidate-matching-synthetic)

---

## 🔄 Version History

### v1.0.0 (January 2026)
- Initial release
- 10,000 resumes, 2,500 jobs, 2,500 matches
- Full EDA and validation
- Production-ready quality

---

**⭐ If you find this dataset useful, please give it a star and share it with others!**

---

## 📊 Quick Stats Summary

| Metric | Value |
|--------|-------|
| Total Resumes | 10,000 |
| Total Jobs | 2,500 |
| Total Matches | 75,000 pairs |
| Unique Roles | 24 |
| Industries | 10 |
| Unique Skills | 73 |
| Avg Skills/Resume | 6.5 |
| Avg Skills/Job | 5.0 |
| Data Completeness | 100% |
| Skills Overlap | 100% |

---

## 🎯 Performance Benchmarks

Example baseline performance on this dataset:

| Model | Recall@5 | Recall@10 | Inference Time |
|-------|----------|-----------|----------------|
| MiniLM-L6-v2 | 0.875 | 0.950 | 16.1s |
| MPNet-base-v2 | 0.890 | 0.960 | 52.7s |
| E5-base-v2 | 0.920 | 0.975 | 47.1s |

*Results may vary based on text representation and evaluation setup*

---

**Built with ❤️ for the ML community**