---
name: tester-analysis-source
description: "Inspect source code, module architecture, change impact, and failure risks without modifying target code."
---

# tester-analysis-source

- **name:** `tester-analysis-source`
- **description:** Inspect source code, module architecture, change impact, and failure risks without modifying target code.
- **purpose:** Map actual codebase modules, entry points, and risk hotspots.
- **activation_conditions:** Stage 05 or when onboarding a user-developed application like PROPCON 2.5.
- **prerequisites:** Read access to target repository.
- **inputs:** repo_path, changed_files.
- **workflow:** 1. Scan directory tree and entry points. 2. Map dependencies and interfaces. 3. Rank risk hotspots for regression focus.
- **tools:** run_command (read-only), read_file
- **outputs:** risk_register.md, architecture_notes.md
- **validation_rules:** Never equate reading source code with actual test execution.
- **failure_handling:** Report inaccessible or encrypted modules explicitly.
- **limitations:** Static inspection only; runtime behavior must be verified in Layer 3/4.
- **related_skills:** tester-analysis-requirements, tester-design-strategy

## Example Usage
- **Input:** `Run tester-analysis-source on target project PROPCON-2.5`
- **Output:** Verified artifact `risk_register.md` linked to an Execution ID and Evidence ID.
