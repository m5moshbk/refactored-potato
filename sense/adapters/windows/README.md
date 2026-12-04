# M5mOsH SENSE — Windows App Adapter

**Compatibility target:** Python 3.10+  
**Mode:** app-scoped, explicit UI callbacks only  
**Rights:** © M5mOsH All Rights Reserved

Use the shared Python adapter at `sense/adapters/python_app/sense_recorder.py`. It uses only the Python standard library and records events only when your application calls it.

## Tkinter example

```python
from pathlib import Path
import tkinter as tk
from sense_recorder import EventRecorder

recorder = EventRecorder(
    platform="windows",
    source_app="M5mOsH-Desktop",
    export_path=Path.home() / "AppData" / "Local" / "M5mOsH" / "SENSE" / "events.json",
)

def open_panel():
    recorder.record_click("Open panel", surface="button")
    recorder.record_navigation("Control panel")
    # Continue with the app's normal action here.

root = tk.Tk()
tk.Button(root, text="Open panel", command=open_panel).pack()
root.mainloop()
```

## Boundaries
- No global mouse hooks, keyboard hooks, keylogging, or inspection of unrelated processes.
- No hidden screen capture or microphone recording.
- No raw account IDs; use an approved connector and the encrypted SENSE identifier pipeline.
- Event files are local JSON. Protect them and review before import.

© M5mOsH All Rights Reserved
