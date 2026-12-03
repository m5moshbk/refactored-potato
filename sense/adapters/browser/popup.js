const statusNode = document.getElementById("status");
const countNode = document.getElementById("count");
const STORAGE_KEY = "m5mosh_sense_events";

function status(message) { statusNode.textContent = message; }

async function currentTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id || !/^https?:\/\//i.test(tab.url || "")) {
    throw new Error("افتح صفحة ويب عادية أولاً؛ صفحات المتصفح الداخلية غير مدعومة.");
  }
  return tab;
}

async function refreshCount() {
  const data = await chrome.storage.local.get([STORAGE_KEY]);
  const events = Array.isArray(data[STORAGE_KEY]) ? data[STORAGE_KEY] : [];
  countNode.textContent = String(events.length);
}

document.getElementById("start").addEventListener("click", async () => {
  try {
    const tab = await currentTab();
    await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ["content.js"] });
    const result = await chrome.tabs.sendMessage(tab.id, { type: "SENSE_START" });
    status(result?.active ? "التسجيل نشط لهذا التبويب." : "تعذر بدء التسجيل.");
  } catch (error) { status(error.message || "تعذر بدء التسجيل."); }
});

document.getElementById("stop").addEventListener("click", async () => {
  try {
    const tab = await currentTab();
    const result = await chrome.tabs.sendMessage(tab.id, { type: "SENSE_STOP" });
    status(result?.active === false ? "تم إيقاف التسجيل." : "حالة التسجيل غير مؤكدة.");
  } catch (error) { status(error.message || "تعذر إيقاف التسجيل."); }
});

document.getElementById("export").addEventListener("click", async () => {
  try {
    const result = await chrome.runtime.sendMessage({ type: "SENSE_EXPORT" });
    const payload = {
      schema_version: 1,
      exported_at: new Date().toISOString(),
      source: "M5mOsH SENSE Browser Adapter",
      events: result?.events || []
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    await chrome.downloads.download({
      url,
      filename: "M5mOsH-SENSE/events.json",
      saveAs: true
    });
    status("تم تجهيز التصدير المحلي.");
  } catch (error) { status(error.message || "فشل التصدير."); }
});

document.getElementById("clear").addEventListener("click", async () => {
  if (!confirm("سيتم مسح سجل الأحداث المحلي نهائياً. هل تتابع؟")) return;
  await chrome.runtime.sendMessage({ type: "SENSE_CLEAR" });
  await refreshCount();
  status("تم مسح السجل المحلي.");
});

refreshCount().catch(() => status("تعذر قراءة السجل المحلي."));
