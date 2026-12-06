---
name: pptx-style
description: >-
  HPDS Style Intelligence & Visual Library selector (/pptx-style). Provides 23 styles across 5 families,
  15 WCAG-aware color palettes, 7 typography pairings, and 6 editable grouped vector decorative textures.
---

# `/pptx-style` — Style Intelligence & Visual Library

- **Catalogs:** `pptx-hpds/libraries/styles/style_catalog.yaml`, `palettes/palettes.yaml`, `typography/typography.yaml`, `textures/vector_textures.yaml`.
- **Module:** `pptx-hpds/modules/style_intelligence.py` & `visual_library.py`.
- **Rules:**
  - In `Suggest Mode`, always provide 3 genuinely distinct styles spanning different families, palettes, and textures.
  - All decorative textures must resolve to editable grouped vector shapes (`grouped_native_shapes`), never flat background raster images.
