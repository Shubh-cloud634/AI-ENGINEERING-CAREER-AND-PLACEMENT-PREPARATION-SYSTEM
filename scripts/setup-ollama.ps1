param([string]$Model='qwen2.5:1.5b',[switch]$Pull)
$ErrorActionPreference='Stop'
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) { throw 'Install Ollama for Windows from https://ollama.com/download/windows, then rerun this script.' }
try { $models=Invoke-RestMethod http://127.0.0.1:11434/api/tags -TimeoutSec 5 }
catch { throw 'Ollama is installed but is not responding. Start the Ollama app or run ollama serve.' }
if ($Model -notin $models.models.name) {
    if ($Pull) { & ollama pull $Model; if ($LASTEXITCODE -ne 0) { throw 'Model download failed.' } }
    else { throw "Model missing. Run scripts/setup-ollama.ps1 -Model $Model -Pull to download it." }
}
Write-Output "Ollama is ready with $Model. Set OLLAMA_MODEL=$Model in backend/.env if using a different model."
