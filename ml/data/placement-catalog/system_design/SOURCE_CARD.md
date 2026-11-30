---
license: mit
dataset_info:
  features:
  - name: instruction
    dtype: string
  - name: context
    dtype: string
  - name: question
    dtype: string
  - name: completion
    dtype: string
  - name: id
    dtype: int64
  - name: source_file
    dtype: string
  splits:
  - name: train
    num_bytes: 934490
    num_examples: 60
  download_size: 182419
  dataset_size: 934490
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train-*
---
