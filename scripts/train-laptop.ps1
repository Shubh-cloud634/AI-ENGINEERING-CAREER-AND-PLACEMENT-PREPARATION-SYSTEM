param([string]$Data='ml/data/qwen-placement',[string]$Model='ml/models/qwen-1.5b',[switch]$Smoke)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$python=Join-Path (Get-Location) '.gpuvenv/Scripts/python.exe'
if (-not (Test-Path $python)) { throw 'Run scripts/setup-gpu.ps1 first.' }
& $python -c "import torch; assert torch.cuda.is_available(), 'CUDA-enabled Torch is required'; print(torch.cuda.get_device_name(0))"
if ($LASTEXITCODE -ne 0) { throw 'GPU preflight failed.' }
$argsForTraining=@('-m','ml.track_b.train','--mode','head-lora','--device','cuda','--qlora','--rank','4','--model',$Model,'--data',$Data,'--out','ml/outputs/qwen-laptop','--batch','1','--context','128','--accumulation','16','--epochs','1','--lr','0.0001')
if ($Smoke) {
    $argsForTraining=@('-m','ml.track_b.train','--mode','head-lora','--device','cuda','--qlora','--rank','4','--model',$Model,'--data','ml/data/placement','--out','ml/outputs/qwen-laptop-smoke','--batch','1','--context','128','--accumulation','2','--epochs','1','--lr','0.0001','--max-train-examples','2','--max-valid-examples','2')
}
& $python @argsForTraining
if ($LASTEXITCODE -ne 0) { throw 'Training failed. Inspect the error; no model is promoted to the app automatically.' }
