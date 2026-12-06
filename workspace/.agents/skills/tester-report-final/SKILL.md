---
name: tester-report-final
description: "Run regression suites, perform quality audits, assess release readiness, and compile the Final QA Report with full traceability."
---

# tester-report-final

- **name:** `tester-report-final`
- **description:** Run regression suites, perform quality audits, assess release readiness, and compile the Final QA Report with full traceability.
- **purpose:** Deliver evidence-backed final QA verdict.
- **activation_conditions:** Stage 12-14 at the end of a testing cycle.
- **prerequisites:** All executed test records and traceability matrix.
- **inputs:** traceability_matrix.json, bug_reports.md.
- **workflow:** 1. Aggregate PASS/FAIL/BLOCKED/NOT TESTED/INCONCLUSIVE counts. 2. Summarize risks and open defects. 3. Render final report.
- **tools:** templates/final_qa_report.md, templates/regression_report.md
- **outputs:** final_qa_report.md, regression_report.md
- **validation_rules:** Report exact counts and real evidence IDs only; state unexecuted scopes transparently.
- **failure_handling:** Block release readiness if critical defects remain open.
- **limitations:** Markdown primary output (extensible to DOCX/PDF via PROPCON formatter).
- **related_skills:** tester-core-orchestrator, tester-report-bug-analysis

## Example Usage
- **Input:** `Run tester-report-final on target project PROPCON-2.5`
- **Output:** Verified artifact `final_qa_report.md` linked to an Execution ID and Evidence ID.
