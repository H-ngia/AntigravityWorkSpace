---
name: claude-image-generation
description: >-
  Multimodal image generation and storytelling suite featuring three distinct generation engines
  and an end-to-end AI Storybook pipeline:
  (1) Level 1 (prompt-to-design): Zero-cost, code-based design engine using Pillow, NumPy, and 22 bundled fonts for crisp typographic posters, quote cards, wallpapers, geometric/Bauhaus art, and social covers without AI artifacts.
  (2) Level 2 (3d-image-renderer): Real Three.js 3D scene builder rendered headlessly for 3D product shots and studio scenes.
  (3) Level 3 (cf-image): Cloudflare Workers AI Flux-1-schnell diffusion model for photographic, artistic, and freeform looks.
  (4) AI Storybook Pipeline (storybook-pipeline): Complete 5-step pipeline (scene-splitter, story-illustrator, story-narrator, story-html-publisher, storybook-pipeline) turning plain stories into self-contained narrated HTML books.
---

# Claude × Image Generation Suite

Connects AI agents to high-quality image generation and automated storytelling across 3 engine tiers and an end-to-end Storybook publisher.

## Three Generation Engines (Levels 1–3)

| Level | Skill Name / Folder | Engine | Cost / API | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **Level 1** | `prompt-to-design` / `level-1-image-generator` | **Code-based Design Engine** (Pillow + NumPy + 22 bundled fonts) | ❌ Free / Local (0 API keys) | Posters, quote cards, typographic covers, wallpapers, Bauhaus/Swiss geometric art, synthwave, soft product abstractions. Crisp text, no AI hallucinations. |
| **Level 2** | `3d-image-renderer` / `level-2-image-generator` | **Headless Three.js 3D Engine** (Node.js + Three.js) | ❌ Free / Local | 3D product shots, studio-lit objects, dark studio, Apple light, nature, underwater scenes. |
| **Level 3** | `cf-image` / `level-3-image-generator` | **Hosted Diffusion Model** (Cloudflare Workers AI `flux-1-schnell`) | ✅ Free Cloudflare API | Photorealistic scenes, freeform artistic illustrations, complex subjects, quick thumbnails. |

## AI Storybook Pipeline

Orchestrates 4 modular skills into a single self-contained interactive `.html` reader:
1. `scene-splitter`: Splits text into ~8–12 structured scenes with text caps.
2. `story-illustrator`: Generates scene illustrations maintaining character/location consistency via Fal API (`fal_image.py`).
3. `story-narrator`: Produces expressive speech audio per scene via ElevenLabs TTS (`text_to_speech`).
4. `story-html-publisher`: Embeds scenes, base64 images, and audio into an offline, swipeable `.html` storybook.
5. `storybook-pipeline`: The master runner that coordinates all 4 stages end-to-end.

## Quick Start & Usage

### 1. Level 1 (Code-based Graphic Design)
```python
# Uses Python Pillow + NumPy + Bundled TTF fonts
from lib.render import Design, Palette
from lib.fonts import get_font

# See reference implementations in level-1-image-generator/reference/
```

### 2. Level 3 (Cloudflare Flux Diffusion)
Set credentials in `.env` (copy from `.env.example`):
```bash
CF_ACCOUNT_ID="your-cloudflare-account-id"
CF_API_TOKEN="your-cloudflare-api-token"
```
Run generation:
```bash
python generate.py "a minimalist coffee shop logo" -o logo.jpg
```

### 3. Storybook Pipeline
```bash
# Place your story markdown in stories/{slug}.md
# Trigger storybook-pipeline to build stories/{slug}.html
```
