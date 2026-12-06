# Reading an Engineering Drawing (from image or DXF)

How to reliably extract dimensions, part inventory, and layout from a multi-view
CAD drawing. These are the steps most likely to be rushed — and where misreads live.

> **Always read it as an image, not by parsing the DXF/DWG.** Render the source
> to a PNG first (convert the DWG to DXF, or render the DXF into an image) and
> read the numbers off the picture. Programmatic entity parsing is a trap: Chinese
> label mojibake (`Ø`/`µ`/`槽钢`), dimension-text association, hidden/solid
> resolution, block expansion, units. If you have a DXF/DWG at all, use it only to
> GET A CLEAR IMAGE to read — not to extract data.
>
> **Tools:** `tools/render_dxf.py input.dxf out.png` renders any DXF to a crisp
> PNG for reading (ezdxf matplotlib backend; a DWG-MCP-style render is unreliable for
> text). `tools/dump_dims.py input.dxf` is the **checksum complement** — after you
> read values off the picture, cross-check them against its table of every
> dimension's measured value + callout text.

## 1. Establish view mapping

Before extracting any number, decide what each view shows. Common Chinese labels:
- `正视图` / `主视图` — front elevation
- `侧视图(长边)` / `(短边)` — side view on the long / short edge
- `顶视图` / `俯视图` — top view (looking down)
- `底视图` — bottom view (looking up)
- `剖面` / `剖视图` / section marker `A-A`, `B` — a cross-section
- `局部放大` / detail circle at e.g. `1:2`, `1:1` — a zoomed detail/profile

**Local detail circles and profile drawings are NOT parts to place.** A channel
cross-section drawn beside the view (e.g. `442` with an 80×40×5 C-profile) is a
**legend** showing what the 槽钢 section looks like, not a 442-long member.

**If you cannot be 100% certain what a view shows, ASK the user.** State the
specific ambiguity (e.g. "is this the front elevation or the side view on the
long edge?") and let them confirm before reading any number off that view.
Guessing a view mapping wrong silently corrupts every dimension extracted from it.

## 2. Read the overall envelope

Take the L×W×H from the outermost dimension of the matching views. Cross-check:
a value appearing in two views (e.g. cover `930×850×t18` matching the side-view
widths `930/850`) confirms which dimension is which axis.

> **The number you take as the "height" can be a width.** The most expensive
> mistake in this whole workflow is assigning the wrong number to Z. A big tank
> drawing `880 is the width, the height is 500`. Guard against it every time:
> 1. For EACH envelope number, find it in **two** independent views and confirm
>    it is the SAME axis in both (the length appears in front+top, the width in
>    side+top, the height in front+side).
> 2. If a number appears only once and you are unsure which axis, **ASK about
>    that one number** ("is 880 the width or the height?") before building.
> 3. After building the skeleton, assert the model bounding box equals the
>    envelope (`assert_envelope`, see build123d-reference.md) BEFORE adding
>    detail — a wrong axis shows up immediately as a flipped bbox, and you fix
>    a skeleton, not a finished model.

## 3. Decode the parts callouts (BOM)

Each leader points to a member. Decode the annotation language:

| Text | Meaning |
|---|---|
| `钢板 930×850×t18` | steel plate 930×850, thickness 18 |
| `槽钢 8#(80×40×5)` | C-channel #8, section 80×40, thickness 5 |
| `长442` | length 442 (may be a legend) |
| `各2只` / `各2` | 2 of EACH (e.g. 2 left + 2 right = 4) |
| `2只` / `4只` / `6只` | quantity |
| `(115)` | reference dimension in parentheses — secondary, not primary |
| `上/下` | top and bottom pieces |
| `通3层` | through 3 stacked layers |
| `4-M8`, `3-M8`, `2-Ø5.5` | holes/threads: count + size |

## 4. Read dimensions reliably from an image

- **Crop with generous margins.** A tight crop loses which feature a dimension
  belongs to. Include the neighboring geometry and the leader line.
- **Rotate vertical/diagonal text before reading.** `PIL`:
  `img.crop(...).rotate(-90, expand=True)`. Dimension text is often drawn rotated.
- **Read digit-by-digit and cross-check.** Real misreads: `667` read as `867`,
  `400` read as `490`, `889`/`890` confusion. A wrong single digit skews the part.
- **Use the parts list as a checksum.** If a number looks off, re-read rather than plow on.
  Then run `tools/dump_dims.py` to confirm `measured` matches what you read — it
  catches a mis-read digit (`667` vs `867`, `400` vs `490`) before you model.
- **Always be picky about the CROPPED image.** Before reading anything off a crop,
  ask: is a feature cut off at the edge? Is a dimension text truncated mid-number?
  Is the leader/arrowhead clipped so it no longer clearly points at one feature?
  A crop that loses part of the geometry or a digit can silently change the answer.
  Re-crop wider, or crop the same region from the full-resolution source, before
  trusting what you read. If the crop looks incomplete, treat it as incomplete —
  never read a truncated/edge-clipped image as if it were whole.

## 5. Extract layout (positions / counts / orientation)

- **Grid/repeat dims** (`200±0.1` ×3) give spacing between repeated members.
- **Vertical layer matters.** Identify each beam's height. Support beams typically
  sit **just below the top cover surface** (they hold it up), not spread mid-frame.
- Assign orientation: along X / along Y / vertical (Z). Count members per direction.
- When a member's position or count is ambiguous, **ask the user** with a specific
  question — don't infer and build.

## Read it twice principle

After reading, re-scan the whole drawing once for omissions before modeling.
Missing a single beam (e.g. a central beam) is the classic defect.
