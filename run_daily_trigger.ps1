# Daily trigger runner for AntiGravity Stock Screener
# Executed silently by Windows Task Scheduler every trading day at 5:01 PM IST

$WorkingDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $WorkingDir "logs"
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}
$LogFile = Join-Path $LogDir "daily_trigger.log"
$Timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")

Add-Content -Path $LogFile -Value "[$Timestamp] Triggering AntiGravity Stock Screener GitHub Action..."

$GhPath = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $GhPath) {
    $GhPath = "C:\Program Files\GitHub CLI\gh.exe"
}

# Pre-check: skip duplicate dispatch if today's evening run already ran (or yesterday's catch-up already covered overnight)
$dispatched = $false
for ($attempt = 1; $attempt -le 3; $attempt++) {
    try {
        $recentRaw = (& $GhPath run list --workflow nifty_momentum_alert.yml -R jigarpatel031187/stock-screener --limit 3 --json createdAt,event,status,conclusion 2>&1) | Out-String
        if ($LASTEXITCODE -eq 0 -and $recentRaw.Trim().StartsWith("[")) {
            $runs = $recentRaw | ConvertFrom-Json
            $nowLocal = Get-Date
            if ($nowLocal.Hour -ge 15) {
                $cutoffUtc = [DateTime]::Today.AddHours(15).AddMinutes(30).ToUniversalTime()
            } else {
                $cutoffUtc = $nowLocal.ToUniversalTime().AddHours(-10)
            }
            $alreadyRan = $runs | Where-Object {
                ([DateTime]::Parse($_.createdAt).ToUniversalTime() -ge $cutoffUtc) -and ($_.conclusion -ne "failure")
            } | Select-Object -First 1
            if ($alreadyRan) {
                $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
                Add-Content -Path $LogFile -Value "[$ts] SKIPPED: Prior workflow run already active/succeeded for this session ($($alreadyRan.event) at $($alreadyRan.createdAt))."
                exit 0
            }
        }

        $output = (& $GhPath workflow run nifty_momentum_alert.yml -R jigarpatel031187/stock-screener 2>&1) | Out-String
        $code = $LASTEXITCODE
        $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        if ($code -eq 0) {
            Add-Content -Path $LogFile -Value "[$ts] SUCCESS (attempt $attempt): Dispatch sent to GitHub Actions! ($($output.Trim()))"
            $dispatched = $true
            break
        }
        Add-Content -Path $LogFile -Value "[$ts] WARN (attempt $attempt exit=$code): $($output.Trim())"
    } catch {
        $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        Add-Content -Path $LogFile -Value "[$ts] ERROR (attempt $attempt): Failed to trigger workflow: $_"
    }
    if ($attempt -lt 3) {
        Start-Sleep -Seconds 10
    }
}
if (-not $dispatched) {
    $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    Add-Content -Path $LogFile -Value "[$ts] FAILED after 3 attempts; relying on GitHub backup cron or webhook."
    exit 1
}
