/**
 * 100% Free Cloud Trigger (Runs even when your Windows laptop is completely OFF/asleep)
 * Fires exact-window workflow_dispatch calls (no 5-hour GitHub cron lag!):
 *   - 09:45-09:59 AM IST (Mon-Fri) -> confirm_945_alert.yml
 *   - 17:00-17:14 PM IST (Mon-Fri) -> nifty_momentum_alert.yml
 *
 * One-time 60-second setup:
 *   1. Go to https://github.com/settings/personal-access-tokens/new
 *      - Repository access: "Only select repositories" -> jigarpatel031187/stock-screener
 *      - Repository permissions: Actions = "Read and write" (ONLY permission needed!)
 *      - Generate & copy the token.
 *   2. Go to https://script.google.com -> New project -> Paste this entire file.
 *   3. Project Settings (gear icon) -> Script Properties -> Add property:
 *        GH_TOKEN = <your_fine_grained_token>
 *   4. In the Editor, select "setupTriggersIST" from the dropdown -> click Run -> Authorize.
 *      (Optional test: run "runMorningConfirm945" or "runEveningResearch501" once to verify HTTP 204.)
 */

const REPO_OWNER = "jigarpatel031187";
const REPO_NAME = "stock-screener";
const GITHUB_BRANCH = "main";
const WORKFLOW_MORNING = "confirm_945_alert.yml";
const WORKFLOW_EVENING = "nifty_momentum_alert.yml";

function getToken_() {
  const token = PropertiesService.getScriptProperties().getProperty("GH_TOKEN");
  if (!token) throw new Error("Missing GH_TOKEN in Project Settings -> Script Properties.");
  return token.trim();
}

function getIstParts_() {
  const now = new Date();
  const dateStr = Utilities.formatDate(now, "Asia/Kolkata", "yyyy-MM-dd");
  const dow = Number(Utilities.formatDate(now, "Asia/Kolkata", "u")); // 1=Mon .. 7=Sun
  const hour = Number(Utilities.formatDate(now, "Asia/Kolkata", "H"));
  const minute = Number(Utilities.formatDate(now, "Asia/Kolkata", "m"));
  return { dateStr, dow, hour, minute, mins: hour * 60 + minute };
}

function fetchWithRetry_(url, options, maxRetries) {
  const retries = maxRetries || 3;
  let delayMs = 2000;
  for (let i = 0; i < retries; i++) {
    try {
      return UrlFetchApp.fetch(url, options);
    } catch (e) {
      const msg = String(e && e.message ? e.message : e);
      const transient = /Address unavailable|DNS|Timeout|timed out|Service invoked too many|Unexpected error/i.test(msg);
      if (transient && i < retries - 1) {
        Logger.log(`Retry ${i + 1}/${retries - 1} after "${msg}" (${delayMs / 1000}s)...`);
        Utilities.sleep(delayMs);
        delayMs *= 2;
        continue;
      }
      throw e;
    }
  }
}

function ghHeaders_(token) {
  return {
    "Authorization": "Bearer " + token,
    "Accept": "application/vnd.github+json",
    "User-Agent": "AntiGravity-Stock-Screener-AppsScript",
    "X-GitHub-Api-Version": "2022-11-28"
  };
}

function hasRecentActiveOrSuccessRun_(workflowFile, cutoffMs, token) {
  const url = `https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/actions/workflows/${workflowFile}/runs?per_page=5`;
  let resp;
  try {
    resp = fetchWithRetry_(url, {
      method: "get",
      headers: ghHeaders_(token),
      muteHttpExceptions: true
    }, 3);
  } catch (e) {
    Logger.log(`WARN: Could not check recent runs (${e.message}); proceeding to dispatch.`);
    return false;
  }
  const code = resp.getResponseCode();
  if (code === 401 || code === 403 || code === 404) {
    throw new Error(`Check runs failed for ${workflowFile}: HTTP ${code} ${resp.getContentText()}`);
  }
  if (code !== 200) {
    Logger.log(`WARN: Check runs returned HTTP ${code}; proceeding to dispatch.`);
    return false;
  }
  const data = JSON.parse(resp.getContentText() || "{}");
  const runs = data.workflow_runs || [];
  return runs.some(r => {
    const createdMs = Date.parse(r.created_at || "");
    if (!createdMs || createdMs < cutoffMs) return false;
    return r.status === "queued" || r.status === "in_progress" || r.conclusion === "success";
  });
}

function dispatchWorkflow_(workflowFile, cutoffHourIst, cutoffMinIst, propKey, dateStr) {
  const token = getToken_();
  const cutoffIso = `${dateStr}T${String(cutoffHourIst).padStart(2, "0")}:${String(cutoffMinIst).padStart(2, "0")}:00+05:30`;
  const cutoffMs = Date.parse(cutoffIso);

  if (hasRecentActiveOrSuccessRun_(workflowFile, cutoffMs, token)) {
    Logger.log(`${workflowFile} already queued/running/succeeded since ${cutoffIso}; skipping duplicate.`);
    PropertiesService.getScriptProperties().setProperty(propKey, dateStr);
    return;
  }

  const url = `https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/actions/workflows/${workflowFile}/dispatches`;
  const resp = fetchWithRetry_(url, {
    method: "post",
    contentType: "application/json",
    headers: ghHeaders_(token),
    payload: JSON.stringify({ ref: GITHUB_BRANCH }),
    muteHttpExceptions: true
  }, 3);
  const code = resp.getResponseCode();
  if (code !== 204) {
    throw new Error(`Dispatch failed for ${workflowFile}: HTTP ${code} ${resp.getContentText()}`);
  }
  PropertiesService.getScriptProperties().setProperty(propKey, dateStr);
  Logger.log(`${workflowFile} -> HTTP 204 Dispatched (${dateStr})`);
}

function tickEvery5MinIST() {
  const ist = getIstParts_();
  if (ist.dow >= 6) return; // Skip Saturday/Sunday

  const props = PropertiesService.getScriptProperties();

  // 09:45-09:59 AM IST window (retried every 5m until HTTP 204 succeeds)
  if (ist.mins >= 9 * 60 + 45 && ist.mins < 10 * 60) {
    if (props.getProperty("LAST_MORNING_DATE") !== ist.dateStr) {
      dispatchWorkflow_(WORKFLOW_MORNING, 9, 0, "LAST_MORNING_DATE", ist.dateStr);
    }
    return;
  }

  // 17:00-17:14 PM IST window (retried every 5m until HTTP 204 succeeds)
  if (ist.mins >= 17 * 60 && ist.mins < 17 * 60 + 15) {
    if (props.getProperty("LAST_EVENING_DATE") !== ist.dateStr) {
      dispatchWorkflow_(WORKFLOW_EVENING, 15, 30, "LAST_EVENING_DATE", ist.dateStr);
    }
  }
}

// Manual test helpers (selectable in Apps Script Editor dropdown)
function runMorningConfirm945() {
  const ist = getIstParts_();
  dispatchWorkflow_(WORKFLOW_MORNING, 9, 0, "LAST_MORNING_DATE", ist.dateStr);
}

function runEveningResearch501() {
  const ist = getIstParts_();
  dispatchWorkflow_(WORKFLOW_EVENING, 15, 30, "LAST_EVENING_DATE", ist.dateStr);
}

function setupTriggersIST() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));

  // Runs every 5 minutes in Google Cloud; only dispatches at 09:45-09:59 and 17:00-17:14 IST Mon-Fri
  ScriptApp.newTrigger("tickEvery5MinIST")
    .timeBased()
    .everyMinutes(5)
    .create();

  Logger.log("Installed 5-minute IST cloud watcher (fires 09:45 AM & 05:00 PM IST Mon-Fri).");
}
