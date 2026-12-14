# Scheduled trigger runner for AntiGravity Stock Screener
# Supports two distinct daily jobs with strict IST time-window protection:
#   1) confirm_945 (9:45 AM IST): Trade Confirmation + Money Rotation Shift check
#   2) eod_5pm     (5:01 PM IST): Full 5:00 PM EOD Research, Trade Ledger & Plan
param(
    [ValidateSet("eod_5pm", "confirm_945")]
    [string]$Mode = "eod_5pm"
)

$WorkingDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $WorkingDir "logs"
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}
$LogFile = Join-Path $LogDir "daily_trigger.log"
function Test-AllowedRunWindow {
    param([string]$RunMode, [DateTime]$DtLocal)
    if ($DtLocal.DayOfWeek -in @([DayOfWeek]::Saturday, [DayOfWeek]::Sunday)) {
        return "Weekend ($($DtLocal.DayOfWeek)) catch-up ignored."
    }
    $mins = ($DtLocal.Hour * 60) + $DtLocal.Minute
    if ($RunMode -eq "eod_5pm") {
        if ($mins -lt (15 * 60 + 45)) {
            return "Current time $($DtLocal.ToString('HH:mm')) is before 15:45 post-close EOD research window."
        }
    } elseif ($mins -lt (9 * 60 + 35) -or $mins -gt (15 * 60 + 15)) {
        return "Current time $($DtLocal.ToString('HH:mm')) is outside 09:35-15:15 market confirmation window."
    }
    return $null
}

$Timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
$nowLocal = Get-Date
$preSkip = Test-AllowedRunWindow -RunMode $Mode -DtLocal $nowLocal
if ($preSkip) {
    Add-Content -Path $LogFile -Value "[$Timestamp] SKIPPED [$Mode]: $preSkip"
    exit 0
}

# Wait up to 45s after wake-from-sleep for Wi-Fi / DNS to reach api.github.com before invoking gh
$netReady = $false
for ($w = 1; $w -le 15; $w++) {
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $ar = $tcp.BeginConnect("api.github.com", 443, $null, $null)
        if ($ar.AsyncWaitHandle.WaitOne(2000, $false) -and $tcp.Connected) {
            $tcp.Close()
            $netReady = $true
            break
        }
        $tcp.Close()
    } catch {}
    Start-Sleep -Seconds 3
}
$Timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
if (-not $netReady) {
    Add-Content -Path $LogFile -Value "[$Timestamp] ERROR [$Mode]: Network/DNS unavailable after wake (45s timeout)."
    exit 1
}

# Re-check clock after Wi-Fi wakes (in case RTC lagged before NTP sync) and set cutoffUtc using fresh today
$nowSynced = Get-Date
$postSkip = Test-AllowedRunWindow -RunMode $Mode -DtLocal $nowSynced
if ($postSkip) {
    Add-Content -Path $LogFile -Value "[$($nowSynced.ToString('yyyy-MM-dd HH:mm:ss'))] SKIPPED [$Mode] (post-wake sync): $postSkip"
    exit 0
}
if ($Mode -eq "eod_5pm") {
    $WorkflowFile = "nifty_momentum_alert.yml"
    $cutoffUtc = [DateTime]::Today.AddHours(15).AddMinutes(30).ToUniversalTime()
} else {
    $WorkflowFile = "confirm_945_alert.yml"
    $cutoffUtc = [DateTime]::Today.AddHours(9).AddMinutes(0).ToUniversalTime()
}

Add-Content -Path $LogFile -Value "[$Timestamp] Triggering [$Mode] -> $WorkflowFile..."

$GhPath = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $GhPath) {
    $GhPath = "C:\Program Files\GitHub CLI\gh.exe"
}

$dispatched = $false
for ($attempt = 1; $attempt -le 3; $attempt++) {
    try {
        $recentRaw = (& $GhPath run list --workflow $WorkflowFile -R jigarpatel031187/stock-screener --limit 3 --json createdAt,event,status,conclusion 2>&1) | Out-String
        if ($LASTEXITCODE -eq 0 -and $recentRaw.Trim().StartsWith("[")) {
            $runs = $recentRaw | ConvertFrom-Json
            $alreadyRan = $runs | Where-Object {
                ([DateTime]::Parse($_.createdAt).ToUniversalTime() -ge $cutoffUtc) -and (
                    $_.status -in @("queued", "in_progress") -or $_.conclusion -eq "success"
                )
            } | Select-Object -First 1
            if ($alreadyRan) {
                $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
                Add-Content -Path $LogFile -Value "[$ts] SKIPPED [$Mode]: Prior workflow run already active/succeeded ($($alreadyRan.event) at $($alreadyRan.createdAt))."
                exit 0
            }
        }

        $output = (& $GhPath workflow run $WorkflowFile -R jigarpatel031187/stock-screener 2>&1) | Out-String
        $code = $LASTEXITCODE
        $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        if ($code -eq 0) {
            Add-Content -Path $LogFile -Value "[$ts] SUCCESS [$Mode] (attempt $attempt): Dispatch sent! ($($output.Trim()))"
            $dispatched = $true
            break
        }
        Add-Content -Path $LogFile -Value "[$ts] WARN [$Mode] (attempt $attempt exit=$code): $($output.Trim())"
    } catch {
        $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        Add-Content -Path $LogFile -Value "[$ts] ERROR [$Mode] (attempt $attempt): Failed to trigger workflow: $_"
    }
    if ($attempt -lt 3) {
        Start-Sleep -Seconds 10
    }
}
if (-not $dispatched) {
    $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    Add-Content -Path $LogFile -Value "[$ts] ERROR [$Mode]: Exhausted 3 dispatch attempts."
    exit 1
}
