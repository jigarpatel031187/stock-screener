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

$dispatched = $false
for ($attempt = 1; $attempt -le 3; $attempt++) {
    try {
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
