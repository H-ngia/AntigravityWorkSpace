# Comparing the Rendered View to the Original Drawing

Proving the model matches the drawing **view by view**. Do not stop at an
isometric — compare the actual orthographic views the drawing provides, one at a
time, and let each mismatch drive a single fix.

## 1. Reproduce the drawing's views, not arbitrary angles

Decide which faces the drawing shows (from the view mapping), then generate the
SAME views from the model with `project_to_viewport`. Keep:

- **up = +Z** for elevations (front/side); **up = +Y** for top/bottom plans.
- **horizontal axis = the long dimension** for front, the depth for side.
- view direction opposite the face normal (front = look along -Y, side = look
  along +X or -X, top = look along -Z, bottom = look along +Z).

Render each model view to its own PNG (see `build123d-reference.md`
`render_dxf`/direct projections), plus one isometric for overall shape.

## 2. Build side-by-side comparison images

> **Watch for OVERLAPPING views.** In many drawings multiple views are packed
> into one sheet and their geometry/edges overlap (a section drawn over a plan,
> dimension lines crossing views, or a member shared between adjacent views).
> When cropping or comparing, the overlap can make you read a feature from the
> WRONG view or mis-attribute a measurement — the classic wrong-judgment source.
> Before concluding a mismatch, confirm which view each line/feature actually
> belongs to. Crop with margins and look at the whole view, not the overlap zone.

```python
from PIL import Image
def pair(draw_png, model_png, out_png, target_h=900):
    a = Image.open(draw_png).convert("RGB")
    b = Image.open(model_png).convert("RGB")
    # crop to content (drop white borders) so both scales are comparable
    a = a.crop(a.getbbox()); b = b.crop(b.getbbox())
    a = a.resize((int(a.width * target_h / a.height), target_h))
    b = b.resize((int(b.width * target_h / b.height), target_h))
    canvas = Image.new("RGB", (a.width + b.width + 20, target_h), "white")
    canvas.paste(a, (0, 0)); canvas.paste(b, (a.width + 20, 0))
    canvas.save(out_png)
```

Content-crop both (`getbbox`) first so the member spans line up; equal-height
resize puts them at the same scale for eyeballing.

## 3. Systematic checklist

| Item | Drawing value | Model value | Match? |
|---|---|---|---|
| Overall envelope L×W×H | | | |
| Member type per BOM (cross-section) | | | |
| **Count** of each member | | | |
| **Orientation** (X / Y / Z) | | | |
| **Vertical layer** (support beams under top surface) | | | |
| Hole/slot pattern & count (Ø, M, slot) | | | |
| Feet / base / envelope protrusion | | | |
| Top cover position & size | | | |

Fill the model column by measuring the rendered view, not from memory.

## 4. Optional: precise overlay

If a view is grid-aligned, scale the model view to the drawing's mm-per-pixel
and alpha-blend them to spot misalignment:

```python
def overlay(draw_png, model_png, out_png, alpha=0.5):
    a = Image.open(draw_png).convert("RGBA")
    b = Image.open(model_png).convert("RGBA")
    b = b.resize(a.size)                 # same scale
    Image.blend(a, b, alpha).convert("RGB").save(out_png)
```

Measure member spacing in the rendered view (mm-per-px × px) and check it equals
the labeled grid (e.g. `200±0.1`, `400±0.1`).

## 5. What a mismatch means — and the single fix

| Symptom in comparison | Likely cause | Fix |
|---|---|---|
| A member exists in drawing, not model (or vice-versa) | Wrong BOM count | Re-count that member; add/remove |
| Member runs the wrong way | Wrong view axis | Re-orient (X/Y/Z); check which view shows it |
| Beam at wrong height | Support beams are under the top surface | Move beam to correct layer |
| Model sticks out past envelope | Un-centered member (e.g. stiffener offset) | Re-center the member |
| Holes don't line up | Wrong grid/pitch | Re-read `200±0.1`, `400±0.1`, hole `Ø`/`M` count |
| Whole view too big/small | Envelope misread | Re-read the outer dims |

**One mismatch → one change → re-render that view → re-compare.** Iterate per
view rather than rebuilding everything.

## 6. Sanity guards

- Watertight STL check (0 open boundary edges) — catches broken booleans.
- No view should show members protruding outside the envelope.
- Every BOM member type should be visible in at least one view.
