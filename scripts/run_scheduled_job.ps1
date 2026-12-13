param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("news", "midday", "eod", "catchup", "news-backfill")]
    [string]$Mode
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$ProjectDir = (Resolve-Path "$ScriptDir\..").Path

$VenvCandidates = @(
    "$ProjectDir\.venv\Scripts\python.exe",
    "$ProjectDir\..\Stock_Analysis\.venv\Scripts\python.exe"
)
$PythonExe = $VenvCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $PythonExe) {
    throw "Khong tim thay Python virtualenv trong du an."
}

$LogDir = Join-Path $ProjectDir "runtime\logs\scheduler"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$TodayTag = Get-Date -Format "yyyyMMdd"
$LogFile = Join-Path $LogDir ("{0}_{1}.log" -f $Mode, $TodayTag)

$env:PYTHONPATH = "$ProjectDir\src;$ProjectDir;$ProjectDir\apps"
$env:PYTHONIOENCODING = "utf-8"

Set-Location $ProjectDir
$StartTs = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Add-Content -Path $LogFile -Value "[$StartTs] === START mode=$Mode ==="

# Python logs INFO messages to stderr; keep Continue so PowerShell does not abort on native stderr
$PrevEap = $ErrorActionPreference
$ErrorActionPreference = "Continue"
try {
    & $PythonExe "$ProjectDir\scripts\03_run_pipeline.py" --mode $Mode 2>&1 | Tee-Object -FilePath $LogFile -Append
    $ExitCode = $LASTEXITCODE
} finally {
    $ErrorActionPreference = $PrevEap
}

$EndTs = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Add-Content -Path $LogFile -Value "[$EndTs] === END mode=$Mode exit=$ExitCode ==="
exit $ExitCode
