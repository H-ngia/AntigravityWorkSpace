---
name: pptx-align
description: >-
  Mandatory 6-Phase Design Alignment workflow (Phases A-F) for HPDS presentations: Content Analysis,
  Style Agreement (Auto or 3-option Suggest), Consistency Mode Agreement (Strict/Adaptive/Creative/Custom),
  Slide Design Proposal, Content Flow Agreement, and Final Design Approval before PPTX build.
---

# `/pptx-align` — Mandatory Design Alignment Gate

Never skip this workflow, even when the user selects Auto Mode.

1. **Phase A — Content Analysis:** Summarize objective, audience, slide budget, and narrative arc via `pptx-hpds/modules/design_analyzer.py`.
2. **Phase B — Style Agreement:** Present either `auto_select()` rationale or `suggest_three()` (3 genuinely distinct families, palettes, typography, and textures) via `ask_question`.
3. **Phase C — Consistency Agreement (⛔ MANDATORY):** Explicitly ask the user to choose `Strict`, `Adaptive`, `Creative`, or `Custom`. Never auto-select without asking.
4. **Phase D — Representative Slide Designs:** Present cover, content, technical/data, divider, and closing slide plans.
5. **Phase E — Content Flow Agreement:** Confirm slide-by-slide titles, messages, visuals, and archetypes.
6. **Phase F — Final Design Approval:** Lock `hpds_spec.yaml` and `design_spec.md` only after explicit user confirmation.
