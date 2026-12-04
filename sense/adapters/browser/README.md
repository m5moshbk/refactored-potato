# SENSE Browser Adapter — 0.1.0

## Scope
A Manifest V3 extension for Chromium browsers. Capture is **off by default** and starts only after the user presses the start button for the active tab. Permission is granted through `activeTab`; the extension does not request broad host permissions. The extension badge displays **ON** while capture is active for the tab.

## Captured fields
- Click event UUID and timestamp.
- Active tab hostname only (no URL path, query, or fragment).
- Clicked control type and a bounded, partially redacted visible label.
- Explicit source and consent metadata.

## Excluded
- Passwords, text inputs, textareas, select values, and editable content.
- Page body dumps, cookies, network requests, browsing history, and hidden DOM data.
- Raw account IDs and external identifiers. Those require an approved connector and the SENSE encrypted-ID pipeline.
- Background or cross-tab capture; no event is collected unless capture is manually started for that tab.

## Local installation
1. Open the browser's extensions page.
2. Enable Developer Mode.
3. Choose **Load unpacked** and select this directory.
4. Open a normal web page, open the SENSE extension, and press **بدء التسجيل لهذا التبويب**.
5. Confirm the extension badge displays **ON**. Press stop when finished; the badge clears.
6. Export JSON for local review.

The extension stores its bounded event queue in browser-local extension storage. It does not send events to a server. **Browser extension storage is not field-encrypted by SENSE**; avoid sensitive pages, review the exported JSON before import, and protect exported files. Labels may still contain personal text despite email/phone redaction.

Exported events can be imported with the SENSE CLI:
```bash
sense import-events path/to/events.json --db ./sense-events.sqlite3
```

## Limits
- Browser pages and applications may not expose account IDs through supported interfaces. This adapter currently records clicked control labels and hostnames, not account IDs.
- The adapter records only visible, user-clicked controls; it cannot monitor iOS or Windows applications.
- This adapter has not been packaged or store-reviewed. Use unpacked developer mode until extension tests and security review are complete.

© M5mOsH All Rights Reserved
