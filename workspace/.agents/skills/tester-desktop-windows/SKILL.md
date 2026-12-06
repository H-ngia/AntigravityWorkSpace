---
name: tester-desktop-windows
description: "Execute Windows desktop UI, installation, compatibility, and GUI workflow tests using Windows UIA / FlaUI / Desktop Agent."
---

# tester-desktop-windows

- **name:** `tester-desktop-windows`
- **description:** Execute Windows desktop UI, installation, compatibility, and GUI workflow tests using Windows UIA / FlaUI / Desktop Agent.
- **purpose:** Automate and verify Windows desktop software.
- **activation_conditions:** When target is a Windows GUI application (Notepad, Explorer, CAD GUI).
- **prerequisites:** Interactive Windows desktop session and desktop-agent/UIA adapter.
- **inputs:** app_command, gui_steps.
- **workflow:** 1. Observe screen/window tree. 2. Execute UIA/input steps. 3. Verify via screenshot diff and unexpected dialog check.
- **tools:** adapters/desktop_windows_uia.py
- **outputs:** desktop_execution_log.json, screenshots/
- **validation_rules:** Do not bypass UAC; enforce L4 confirmation for destructive actions.
- **failure_handling:** Mark BLOCKED if OS session denies GDI/UIA access (e.g. locked screen).
- **limitations:** Requires unlocked interactive Windows desktop.
- **related_skills:** tester-core-orchestrator, tester-eng-cad

## Example Usage
- **Input:** `Run tester-desktop-windows on target project PROPCON-2.5`
- **Output:** Verified artifact `desktop_execution_log.json` linked to an Execution ID and Evidence ID.
