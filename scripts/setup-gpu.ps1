$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path '.gpuvenv/Scripts/python.exe')) {
    & ./.mlvenv/Scripts/python.exe -m venv .gpuvenv
    if ($LASTEXITCODE -ne 0) { throw 'Create the existing ML Python environment first.' }
}
& ./.mlvenv/Scripts/python.exe scripts/download_cuda_torch.py
if ($LASTEXITCODE -ne 0) { throw 'CUDA wheel verification failed.' }
& ./.gpuvenv/Scripts/python.exe -m pip install 'ml/wheels/torch-2.8.0+cu128-cp312-cp312-win_amd64.whl'
if ($LASTEXITCODE -ne 0) { throw 'CUDA Torch installation failed.' }
& ./.gpuvenv/Scripts/python.exe -m pip install -r ml/requirements-gpu.lock
if ($LASTEXITCODE -ne 0) { throw 'Training dependencies failed.' }
& ./.gpuvenv/Scripts/python.exe -c "import torch,bitsandbytes; print(torch.__version__); assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))"
if ($LASTEXITCODE -ne 0) { throw 'CUDA preflight failed.' }
