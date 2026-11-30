param([switch]$SkipInstall)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $root
$processFile=Join-Path $root '.dev-processes.json'
if (Test-Path $processFile) {
    $existing=Get-Content $processFile -Raw | ConvertFrom-Json
    $owned=@()
    foreach ($taskPid in @($existing.backend,$existing.frontend)) {
        $process=Get-CimInstance Win32_Process -Filter "ProcessId = $taskPid" -ErrorAction SilentlyContinue
        if ($process -and $process.CommandLine -like "*$root*") { $owned += $process }
    }
    if ($owned.Count -eq 2) { Write-Output 'Already running: http://127.0.0.1:5173'; return }
    if ($owned.Count -gt 0) { throw 'A project service is still running. Run scripts/stop.ps1 before restarting.' }
}
if (-not $SkipInstall) {
    if (-not (Test-Path .venv/Scripts/python.exe)) { py -3.14 -m venv .venv }
    & ./.venv/Scripts/python.exe -m pip install -r backend/requirements.lock
    if ($LASTEXITCODE -ne 0) { throw 'Backend dependency installation failed.' }
    & npm.cmd --prefix frontend ci
    if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed.' }
}
$python=Join-Path $root '.venv/Scripts/python.exe'
$node=(Get-Command node.exe).Source
$api=Start-Process -FilePath $python -ArgumentList '-m','uvicorn','app.main:app','--app-dir',"`"$root/backend`"",'--host','127.0.0.1','--port','8000' -WorkingDirectory $root -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root 'backend/server.log') -RedirectStandardError (Join-Path $root 'backend/server-error.log')
$web=Start-Process -FilePath $node -ArgumentList "`"$root/frontend/node_modules/vite/bin/vite.js`"",'--host','127.0.0.1','--port','5173','--strictPort' -WorkingDirectory (Join-Path $root 'frontend') -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root 'frontend/server.log') -RedirectStandardError (Join-Path $root 'frontend/server-error.log')
@{backend=$api.Id;frontend=$web.Id} | ConvertTo-Json | Set-Content (Join-Path $root '.dev-processes.json')
Write-Output 'Frontend: http://127.0.0.1:5173'
Write-Output 'API docs: http://127.0.0.1:8000/docs'
Write-Output 'Use scripts/stop.ps1 to stop these processes.'
