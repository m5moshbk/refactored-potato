const STORAGE_KEY = "m5mosh_sense_events";
const MAX_EVENTS = 5000;
let storageWriteQueue = Promise.resolve();

chrome.tabs.onUpdated.addListener((tabId, changeInfo) => {
  if (changeInfo.status === "loading") {
    chrome.action.setBadgeText({ text: "", tabId }).catch(() => {});
    chrome.action.setTitle({ title: "M5mOsH SENSE — capture off", tabId }).catch(() => {});
  }
});

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (!message || typeof message.type !== "string") return false;

  if (message.type === "SENSE_CAPTURE_STATE") {
    if (!sender.tab?.id || !sender.url || typeof message.active !== "boolean") return false;
    const badge = message.active ? "ON" : "";
    Promise.all([
      chrome.action.setBadgeText({ text: badge, tabId: sender.tab.id }),
      chrome.action.setBadgeBackgroundColor({ color: message.active ? "#b45309" : "#334155", tabId: sender.tab.id }),
      chrome.action.setTitle({ title: message.active ? "M5mOsH SENSE — capture active in this tab" : "M5mOsH SENSE — capture off", tabId: sender.tab.id })
    ]).then(() => sendResponse({ ok: true })).catch(() => sendResponse({ ok: false }));
    return true;
  }

  if (message.type === "SENSE_CAPTURE_EVENT") {
    if (!sender.tab || !sender.url || !message.event) return false;
    let page;
    try { page = new URL(sender.url); } catch { return false; }
    const event = message.event;
    if (
      event.platform !== "web" ||
      event.source !== "browser_extension" ||
      event.source_app !== page.hostname ||
      event.consent_status !== "authorized" ||
      event.event_type !== "click" ||
      typeof event.event_id !== "string" ||
      typeof event.occurred_at !== "string"
    ) return false;

    storageWriteQueue = storageWriteQueue.then(async () => {
      const stored = await chrome.storage.local.get([STORAGE_KEY]);
      const events = Array.isArray(stored[STORAGE_KEY]) ? stored[STORAGE_KEY] : [];
      events.push(event);
      await chrome.storage.local.set({ [STORAGE_KEY]: events.slice(-MAX_EVENTS) });
    });
    storageWriteQueue.then(() => sendResponse({ ok: true })).catch(() => sendResponse({ ok: false }));
    return true;
  }

  if (message.type === "SENSE_EXPORT") {
    chrome.storage.local.get([STORAGE_KEY]).then((stored) => {
      sendResponse({ events: Array.isArray(stored[STORAGE_KEY]) ? stored[STORAGE_KEY] : [] });
    }).catch(() => sendResponse({ events: [] }));
    return true;
  }

  if (message.type === "SENSE_CLEAR") {
    chrome.storage.local.remove(STORAGE_KEY).then(() => sendResponse({ ok: true }))
      .catch(() => sendResponse({ ok: false }));
    return true;
  }

  return false;
});
