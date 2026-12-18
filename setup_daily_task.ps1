# Registers BOTH daily Mon-Fri triggers in Windows Task Scheduler:
#   1) 9:45 AM IST: Trade Confirmation & Money Rotation Check (confirm_945)
#   2) 5:01 PM IST: Full Research, Trade Ledger & EOD Trade Plan (eod_5pm)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RunnerScript = Join-Path $ScriptDir "run_daily_trigger.ps1"

# Ensure Windows allows Wake Timers on BOTH AC and Battery (fixes missed 5 PM wakeups when unplugged)
try {
    & powercfg /SETACVALUEINDEX SCHEME_CURRENT SUB_SLEEP RTCWAKE 1 | Out-Null
    & powercfg /SETDCVALUEINDEX SCHEME_CURRENT SUB_SLEEP RTCWAKE 1 | Out-Null
    & powercfg /S SCHEME_CURRENT | Out-Null
} catch {}

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -WakeToRun `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 12) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

# Task 1: 5:01 PM IST EOD Research (with 5:20 PM safety retry trigger)
$Task5pm = "AntiGravity_Stock_Screener_Daily_5PM"
$Action5pm = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-WindowStyle Hidden -ExecutionPolicy Bypass -File `"$RunnerScript`" -Mode eod_5pm" `
    -WorkingDirectory $ScriptDir
$Trigger5pm = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At 5:01PM
$Trigger520pm = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At 5:20PM
Register-ScheduledTask `
    -TaskName $Task5pm `
    -Action $Action5pm `
    -Trigger @($Trigger5pm, $Trigger520pm) `
    -Settings $Settings `
    -Description "Triggers 5:00 PM EOD Research Screener & Trade Plan silently Mon-Fri (>= 15:45 IST or < 08:45 IST catch-up)" `
    -Force | Out-Null

# Task 2: 9:45 AM IST Trade Confirmation & Money Rotation Check
$Task945 = "AntiGravity_Trade_Confirm_945AM"
$Action945 = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-WindowStyle Hidden -ExecutionPolicy Bypass -File `"$RunnerScript`" -Mode confirm_945" `
    -WorkingDirectory $ScriptDir
$Trigger945 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At 9:45AM
Register-ScheduledTask `
    -TaskName $Task945 `
    -Action $Action945 `
    -Trigger $Trigger945 `
    -Settings $Settings `
    -Description "Triggers 9:45 AM Trade Confirmation & Money Rotation Shift check silently Mon-Fri (09:35-15:15 IST guard)" `
    -Force | Out-Null

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "✅ Both Daily Windows Tasks Configured (with wake-net & retry)!" -ForegroundColor Green
Write-Host "1) $Task945 : Mon - Fri @ 9:45 AM IST (Confirm + Rotation)"
Write-Host "2) $Task5pm : Mon - Fri @ 5:01 PM IST (EOD Research)"
Write-Host "Log file : $ScriptDir\logs\daily_trigger.log"
Write-Host "=================================================================" -ForegroundColor Cyan
