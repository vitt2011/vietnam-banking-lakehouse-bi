param(
    [switch]$Install,
    [switch]$Status,
    [switch]$Uninstall,
    [switch]$NoPause
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$ProjectDir = (Resolve-Path "$ScriptDir\..").Path
$RunnerPy = Join-Path $ScriptDir "run_scheduled_job.py"
$StateFile = Join-Path $ProjectDir "runtime\state\sync_state.json"

$PythonwCandidates = @(
    "$ProjectDir\.venv\Scripts\pythonw.exe",
    "$ProjectDir\..\Stock_Analysis\.venv\Scripts\pythonw.exe"
)
$PythonwExe = $PythonwCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not ($Install -or $Status -or $Uninstall)) {
    $Install = $true
}

$TaskDefs = @(
    @{
        Name   = "VNBankingBI_NewsHourly"
        Mode   = "news"
        Desc   = "Dong bo tin tuc RSS + Hub dinh ky moi 2 gio (06:00-23:59 hang ngay, silent pythonw)"
        Type   = "HourlyNews"
        Time   = "06:00"
    },
    @{
        Name   = "VNBankingBI_MarketMidday"
        Mode   = "midday"
        Desc   = "Cap nhat gia co phieu ngan hang tam tinh phien sang (12:00 T2-T6, silent pythonw)"
        Type   = "Weekly"
        Time   = "12:00"
    },
    @{
        Name   = "VNBankingBI_MarketEOD"
        Mode   = "eod"
        Desc   = "Chot phien chinh thuc ATC + News + Rebuild Snapshot (15:45 T2-T6, silent pythonw)"
        Type   = "Weekly"
        Time   = "15:45"
    },
    @{
        Name   = "VNBankingBI_NightCatchup"
        Mode   = "catchup"
        Desc   = "Kiem tra & chay bu neu bo lo phien sang/chieu (23:00 hang ngay, silent pythonw)"
        Type   = "Daily"
        Time   = "23:00"
    }
)

if ($Uninstall -or $Install) {
    foreach ($legacy in @("StockAnalysis_DailyUpdate")) {
        if (Get-ScheduledTask -TaskName $legacy -ErrorAction SilentlyContinue) {
            Unregister-ScheduledTask -TaskName $legacy -Confirm:$false -ErrorAction SilentlyContinue
        }
    }
}

if ($Uninstall) {
    foreach ($t in $TaskDefs) {
        if (Get-ScheduledTask -TaskName $t.Name -ErrorAction SilentlyContinue) {
            Unregister-ScheduledTask -TaskName $t.Name -Confirm:$false
            Write-Host "[Removed] $($t.Name)" -ForegroundColor Yellow
        }
    }
    if (-not $NoPause) { Read-Host "Nhan Enter de thoat..." }
    exit 0
}

if ($Install) {
    if (-not $PythonwExe) {
        throw "Khong tim thay pythonw.exe trong du an."
    }

    Write-Host "===============================================================================" -ForegroundColor Cyan
    Write-Host "  CAI DAT 4 TAC VU CHAY NGAM IM LANG 100% (PYTHONW.EXE - NO CONSOLE FLASH)" -ForegroundColor Cyan
    Write-Host "===============================================================================" -ForegroundColor Cyan
    Write-Host "Executor: $PythonwExe" -ForegroundColor Gray

    $Settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -ExecutionTimeLimit (New-TimeSpan -Hours 1) `
        -MultipleInstances IgnoreNew
    $Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive

    foreach ($t in $TaskDefs) {
        $ArgStr = "`"$RunnerPy`" --mode $($t.Mode)"
        $Action = New-ScheduledTaskAction -Execute $PythonwExe -Argument $ArgStr -WorkingDirectory $ProjectDir

        if ($t.Type -eq "HourlyNews") {
            $Trigger = New-ScheduledTaskTrigger -Once -At $t.Time `
                -RepetitionInterval (New-TimeSpan -Hours 2) `
                -RepetitionDuration (New-TimeSpan -Hours 18)
            $DailyRepeat = New-ScheduledTaskTrigger -Daily -At $t.Time
            $DailyRepeat.Repetition = $Trigger.Repetition
            $Trigger = $DailyRepeat
        } elseif ($t.Type -eq "Weekly") {
            $Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At $t.Time
        } else {
            $Trigger = New-ScheduledTaskTrigger -Daily -At $t.Time
        }

        Register-ScheduledTask -TaskName $t.Name -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Description $t.Desc -Force | Out-Null
        Write-Host "[OK] $($t.Name) -> $($t.Desc)" -ForegroundColor Green
    }
}

if ($Status -or $Install) {
    Write-Host "`n--- TRANG THAI TASK SCHEDULER ---" -ForegroundColor Cyan
    $Rows = foreach ($t in $TaskDefs) {
        $Task = Get-ScheduledTask -TaskName $t.Name -ErrorAction SilentlyContinue
        if ($Task) {
            $Info = Get-ScheduledTaskInfo -TaskName $t.Name -ErrorAction SilentlyContinue
            [PSCustomObject]@{
                TaskName       = $t.Name
                State          = $Task.State
                Execute        = ($Task.Actions | Select-Object -First 1).Execute
                NextRunTime    = $Info.NextRunTime
                LastRunTime    = $Info.LastRunTime
                LastTaskResult = $Info.LastTaskResult
            }
        } else {
            [PSCustomObject]@{
                TaskName       = $t.Name
                State          = "NOT_REGISTERED"
                Execute        = $null
                NextRunTime    = $null
                LastRunTime    = $null
                LastTaskResult = $null
            }
        }
    }
    $Rows | Format-Table -AutoSize

    if (Test-Path $StateFile) {
        Write-Host "--- SYNC STATE ($StateFile) ---" -ForegroundColor Cyan
        Get-Content $StateFile -Raw
    }
}

if (-not $NoPause) {
    Read-Host "Nhan Enter de thoat..."
}
