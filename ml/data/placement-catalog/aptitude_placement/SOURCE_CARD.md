---
license: apache-2.0
task_categories:
- text-generation
- question-answering
language:
- en
tags:
- aptitude
- placements
- math
- reasoning
- evaluation
size_categories:
- n<1K
---

# Aptitude QA Dataset

This dataset contains foundational quantitative and logical reasoning questions used for fine-tuning compact language models on structured mathematical problem-solving tasks. It uses a structured chat format designed for training placement-focused conversational agents.

## Dataset Structure

The data points are organized into standard conversational messages, establishing a robust training structure for Hugging Face `SFTTrainer` pipelines.

### JSON Layout Preview
```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are an expert aptitude trainer specializing in campus placement preparation. Solve the question with a clear, step-by-step explanation and provide the final answer."
    },
    {
      "role": "user",
      "content": "Topic: General Aptitude\nQuestion: [Core Problem Text]"
    },
    {
      "role": "assistant",
      "content": "[Step-by-Step Resolution Steps]\n\nFinal Answer: [Validated Solution Output]"
    }
  ]
}
```

## Intended Use

* **Model Fine-Tuning**: Optimized for training `SmolLM2`, `Llama-3`, or `Qwen2.5` architectures.
* **Instruction Tuning**: Teaches models to provide clear explanations instead of simple, unhelpful answers.

## How to Load This Dataset

```python
from datasets import load_dataset

dataset = load_dataset("Prathamesh25/aptitude-qa-dataset")
print(dataset["train"])
```
