# Laptop GPU validation — 25 November 2026

## Observed outcome

Qwen2.5-1.5B-Instruct training with a frozen NF4 base and rank-4 output-head LoRA successfully ran on this NVIDIA RTX 3050 Laptop GPU (4 GB VRAM). This is demonstrated local feasibility for the tested settings, not an inference from model size. The full placement dataset has not been fine-tuned.

| Check | Observed result | Evidence |
|---|---|---|
| Official Torch wheel integrity | SHA256 matched 0ad925202387f4e7314302a1b4f8860fa824357f9b1466d7992bf276370ebcff | scripts/download_cuda_torch.py; local wheel |
| Environment | Torch 2.8.0+cu128; CUDA GPU detected; pip check passed | ml/requirements-gpu.lock |
| Frozen-weight regression and adapter roundtrip | 2 tests passed in .gpuvenv | ml/tests/test_head_only.py; ml/tests/test_head_lora.py |
| Real-model smoke | 2 train / 2 validation examples; finite loss; saved adapter | validation/qwen-laptop-smoke.json |
| Stability training | 33 train / 2 validation examples; one epoch, accumulation 16, context cap 256 | validation/qwen-laptop-stability.json |
| Stability peak memory | allocated 1991.928 MiB, reserved 2056 MiB | stability metrics |
| Exact-length stress/reload | 256 input tokens, 128 supervised positions; adapter reloaded; optimizer update passed | gpu-stress-result.json |
| Stress peak memory | allocated 2006.788 MiB, reserved 2056 MiB | gpu-stress-result.json |
| Trainable scope | Only lm_head LoRA A/B, 613,888 parameters | metrics trainable_names |

Stability validation loss changed from 3.747220 to 3.740443 on only two synthetic examples. This is not meaningful evidence of placement coaching quality. The exact-length stress uses repeated synthetic text, and its modified weights are not saved. The test confirmed no gradients on frozen parameters and sampled embedding rows unchanged; the tiny regression separately compares every frozen parameter bit-for-bit.

PEFT emits a tied-embedding warning because the output adapter deliberately does not update input embeddings. Save/reload is tested; merging into the shared base embedding and GGUF export are not validated. Do not suppress the warning and assume export is correct. The reported total_parameters in quantized runs counts packed tensor elements and must not be interpreted as the original model's logical parameter count.

PyTorch allocated/reserved figures exclude driver/display memory and unrelated programs. The run does not prove arbitrary batch sizes, longer sequences or concurrent Ollama workloads fit. The laptop launcher retains context 128 conservatively. No private student records were used, no paid/cloud training was started, and the live Ollama baseline was not replaced.

## Reproduce

```powershell
./scripts/setup-gpu.ps1
./scripts/train-laptop.ps1 -Smoke
./.gpuvenv/Scripts/python.exe -m pytest ml/tests/test_head_only.py ml/tests/test_head_lora.py -q
./.gpuvenv/Scripts/python.exe -m ml.track_b.train --mode head-lora --device cuda --qlora --rank 4 --model ml/models/qwen-1.5b --data ml/data/placement --out ml/outputs/qwen-laptop-stability --batch 1 --context 256 --accumulation 16 --epochs 1 --lr 0.0001
./.gpuvenv/Scripts/python.exe scripts/validate_gpu_adapter.py
```

Model snapshot revision: 989aa7980e4cf806f80c7fef2b1adb7bc71aa306. Adapter files and metrics are in ml/outputs/qwen-laptop-smoke and ml/outputs/qwen-laptop-stability. Actual domain training requires reviewed response targets and meaningful grouped evaluation before any model promotion.
