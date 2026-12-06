---
name: tester-web-e2e
description: "Execute Web UI, E2E, visual, cross-browser, accessibility, and regression tests via Playwright adapter."
---

# tester-web-e2e

- **name:** `tester-web-e2e`
- **description:** Execute Web UI, E2E, visual, cross-browser, accessibility, and regression tests via Playwright adapter.
- **purpose:** Automate and verify web applications.
- **activation_conditions:** When target is a website, SaaS, or local web UI.
- **prerequisites:** Playwright package/browser or target URL.
- **inputs:** target_url, test_scenarios.
- **workflow:** 1. Check Playwright availability. 2. Run headless/headed E2E checks. 3. Capture screenshots and console/network logs.
- **tools:** adapters/browser_playwright.py
- **outputs:** web_execution_log.json, screenshots/
- **validation_rules:** Use API setup + UI assertions where possible; record real DOM/screenshot evidence.
- **failure_handling:** Mark BLOCKED if Playwright browsers are not installed.
- **limitations:** Cannot bypass CAPTCHAs or anti-bot walls.
- **related_skills:** tester-core-orchestrator, tester-report-bug-analysis

## Example Usage
- **Input:** `Run tester-web-e2e on target project PROPCON-2.5`
- **Output:** Verified artifact `web_execution_log.json` linked to an Execution ID and Evidence ID.
