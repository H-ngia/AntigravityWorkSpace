---
name: tester-mobile-app
description: "Plan and execute Android/iOS mobile UI, compatibility, and regression tests via Appium / WebdriverIO MCP adapter."
---

# tester-mobile-app

- **name:** `tester-mobile-app`
- **description:** Plan and execute Android/iOS mobile UI, compatibility, and regression tests via Appium / WebdriverIO MCP adapter.
- **purpose:** Provide mobile testing capability through standardized Appium/MCP adapters.
- **activation_conditions:** When target is an Android APK or iOS IPA/Simulator.
- **prerequisites:** Appium server, Android SDK/ADB or Xcode simulator.
- **inputs:** app_package, device_caps, scenarios.
- **workflow:** 1. Verify Appium & ADB availability. 2. Connect session. 3. Run UI flows and collect device logs.
- **tools:** adapters/mobile_appium.py
- **outputs:** mobile_execution_log.json
- **validation_rules:** Check device availability before execution.
- **failure_handling:** Report BLOCKED clearly if Appium/emulator is absent.
- **limitations:** Requires local Appium server and emulator/device.
- **related_skills:** tester-web-e2e, tester-core-orchestrator

## Example Usage
- **Input:** `Run tester-mobile-app on target project PROPCON-2.5`
- **Output:** Verified artifact `mobile_execution_log.json` linked to an Execution ID and Evidence ID.
