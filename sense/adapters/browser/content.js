(() => {
  if (window.__m5moshSenseClickCaptureInstalled) return;
  window.__m5moshSenseClickCaptureInstalled = true;
  let active = false;

  function makeId() {
    if (crypto.randomUUID) return crypto.randomUUID();
    const bytes = new Uint8Array(16);
    crypto.getRandomValues(bytes);
    return Array.from(bytes, (value) => value.toString(16).padStart(2, "0")).join("");
  }

  function setActive(value) {
    active = value;
    chrome.runtime.sendMessage({ type: "SENSE_CAPTURE_STATE", active }).catch(() => {});
  }

  function safeLabel(element) {
    const raw = element.getAttribute("aria-label") ||
      element.getAttribute("title") ||
      element.innerText ||
      "";
    return raw.replace(/\s+/g, " ").trim()
      .replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, "[redacted]")
      .replace(/\+?\d[\d\s().-]{7,}\d/g, "[redacted]")
      .slice(0, 120);
  }

  function onClick(event) {
    if (!active || !event.isTrusted || !(event.target instanceof Element)) return;
    if (event.target.closest("input, textarea, select, [contenteditable='true']")) return;
    const element = event.target.closest("a, button, [role='button'], input[type='button'], input[type='submit']");
    if (!element || element.matches("input")) return;

    const host = location.hostname;
    const label = safeLabel(element);
    const record = {
      event_id: makeId(),
      event_type: "click",
      occurred_at: new Date().toISOString(),
      platform: "web",
      source: "browser_extension",
      source_app: host,
      consent_status: "authorized",
      target_label: label || element.tagName.toLowerCase(),
      metadata: {
        surface: element.tagName.toLowerCase(),
        action_label: label || "unlabeled-control",
        url_host: host
      }
    };
    chrome.runtime.sendMessage({ type: "SENSE_CAPTURE_EVENT", event: record });
  }

  document.addEventListener("click", onClick, true);
  window.addEventListener("pagehide", () => setActive(false), { once: true });
  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message?.type === "SENSE_START") {
      setActive(true);
      sendResponse({ active });
    } else if (message?.type === "SENSE_STOP") {
      setActive(false);
      sendResponse({ active });
    } else if (message?.type === "SENSE_STATE") {
      sendResponse({ active });
    }
    return true;
  });
})();
