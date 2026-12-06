---
name: pptx-layout
description: >-
  HPDS Layout Intelligence (/pptx-layout). Assigns 28 layout archetypes across 6 functional categories
  while enforcing anti-repetition rules and Consistency Mode constraints.
---

# `/pptx-layout` — Layout Intelligence

- **Library:** `pptx-hpds/libraries/layouts/archetypes.yaml` (28 archetypes across Introduction, Technical Explanation, Data Visualization, Comparison, Process, Conclusion).
- **Module:** `pptx-hpds/modules/layout_intelligence.py`.
- **Anti-Monotony Rules:**
  - Never assign the same archetype to two consecutive content slides.
  - Limit 3-card grids to <= 25% of the deck; choose archetypes matching the slide's communication role.
