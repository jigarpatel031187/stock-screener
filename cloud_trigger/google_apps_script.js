/**
 * 100% Free Cloud Trigger (Runs even when your Windows laptop is completely OFF)
 * Setup (takes 60 seconds once at https://script.google.com):
 *   1. Create a Fine-Grained or Classic GitHub Token with ONLY Actions write / repo scope.
 *   2. At script.google.com -> New Project -> Paste this code -> Project Settings ->
 *      Script Properties -> Add property: GH_TOKEN = <your_github_token>.
 *   3. Run setupTriggersIST() once and authorize.
 */

const REPO_DISPATCH_URL = "https://api.github.com/repos/jigarpatel031187/stock-screener/dispatches";

function dispatchWorkflow(eventType) {
  const token = PropertiesService.getScriptProperties().getProperty("GH_TOKEN");
  if (!token) throw new Error("Missing GH_TOKEN in Script Properties.");

  const todayIst = Utilities.formatDate(new Date(), "Asia/Kolkata", "u"); // 1=Mon .. 7=Sun
  if (todayIst === "6" || todayIst === "7") return; // Skip Saturday/Sunday

  const resp = UrlFetchApp.fetch(REPO_DISPATCH_URL, {
    method: "post",
    contentType: "application/json",
    headers: {
      "Authorization": "Bearer " + token,
      "Accept": "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28"
    },
    payload: JSON.stringify({ event_type: eventType }),
    muteHttpExceptions: true
  });
  Logger.log(eventType + " -> HTTP " + resp.getResponseCode() + " " + resp.getContentText());
}

function runMorningConfirm945() {
  dispatchWorkflow("morning-confirm");
}

function runEveningResearch501() {
  dispatchWorkflow("daily-alert");
}

function setupTriggersIST() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));

  // 9:45 AM IST daily (inside script, weekends skipped cleanly)
  ScriptApp.newTrigger("runMorningConfirm945")
    .timeBased()
    .everyDays(1)
    .atHour(9)
    .nearMinute(45)
    .inTimezone("Asia/Kolkata")
    .create();

  // 5:01 PM IST daily
  ScriptApp.newTrigger("runEveningResearch501")
    .timeBased()
    .everyDays(1)
    .atHour(17)
    .nearMinute(1)
    .inTimezone("Asia/Kolkata")
    .create();

  Logger.log("Installed 9:45 AM IST and 5:01 PM IST cloud triggers.");
}
