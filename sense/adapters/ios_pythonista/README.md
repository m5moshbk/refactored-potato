# M5mOsH SENSE — iOS / Pythonista Adapter

**Compatibility target:** Pythonista Python 3.10.x  
**Mode:** app-scoped, explicit UI callbacks only  
**Rights:** © M5mOsH All Rights Reserved

The shared Python 3.10-compatible adapter is located at `sense/adapters/python_app/sense_recorder.py`. Copy that single file into the Pythonista script folder or import it from a local project directory.

## Example

```python
from pathlib import Path
from sense_recorder import EventRecorder

export_file = Path.home() / "Documents" / "M5mOsH-SENSE" / "ios-events.json"
recorder = EventRecorder(
    platform="ios",
    source_app="M5mOsH-iOS-App",
    export_path=export_file,
)

def open_dashboard(sender):
    recorder.record_click("Open dashboard", surface="button")
    recorder.record_navigation("Dashboard")
    # Continue with the app's normal action here.
```

## Boundaries
- Records only events when your own app explicitly calls the recorder.
- Does not inspect taps in other iOS apps or read system-wide accessibility events.
- Does not start the microphone or record audio.
- Does not accept raw account IDs; use an approved encrypted connector for identifiers.
- Saves a local JSON event export in the app's Documents directory. Review and protect the file before transferring it.

For audio analysis, export or select a user-provided WAV file and use the SENSE local audio core on a supported Python runtime. No background recording is included.

© M5mOsH All Rights Reserved
