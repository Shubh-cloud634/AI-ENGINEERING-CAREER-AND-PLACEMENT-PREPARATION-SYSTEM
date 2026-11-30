$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$file=Join-Path $root '.dev-processes.json'
if (Test-Path $file) {
    $ids=Get-Content $file -Raw | ConvertFrom-Json
    foreach ($taskPid in @($ids.backend,$ids.frontend)) {
        $process=Get-CimInstance Win32_Process -Filter "ProcessId = $taskPid" -ErrorAction SilentlyContinue
        if ($process -and $process.CommandLine -like "*$root*") { Stop-Process -Id $taskPid -ErrorAction SilentlyContinue }
    }
    Remove-Item -LiteralPath $file
}
