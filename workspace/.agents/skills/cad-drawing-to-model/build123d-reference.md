# build123d Reference (verified working)

Working code patterns for building a member assembly, punching holes, exporting, and verifying. Tested with build123d 0.11.1.

> **Runnable tools (prefer these over copy-pasting the snippets below):**
> `tools/render_part.py` — `render_part(part, views=["top","front","side","iso"])`
> renders orthographic + iso edge-line projections to PNG in one call (the
> verified `project_views` below, packaged). `tools/render_dxf.py` — renders an
> existing DXF to PNG for reading. `tools/export_drawing.py` — turns a `Part` into
> a **dimensioned A4 technical drawing** (projected views + real dimension
> callouts + border + title block, DXF + white-bg PNG): the final sign-off stage.
> The inline snippets remain for reference and to show the exact calls.

## Member cross-sections (build along +Z by default)

**CRITICAL: center every sketch profile on the origin.** If you draw the profile
from `(0,0)` to `(width,flange)` (web spanning local X 0..80), then every
`Pos(x,y,z)` you use becomes OFFSET by half the section — rails drift off the
frame by up to 80mm, and the assembled bounding box blows past the envelope
(e.g. a 980×880 frame coming out 1250×1190). Subtract half-extents so the
centroid sits at the local origin, and place each member at its TRUE center.

```python
from build123d import *

# C-channel (槽钢) 8# 80x40x5: web 80 along X, legs 40 along +Y, opening +Y, CENTERED
def channel(L, width=80.0, flange=40.0, t=5.0):
    cx, cy = width / 2, flange / 2
    pts = [(0,0),(width,0),(width,flange),(width-t,flange),(width-t,t),
           (t,t),(t,flange),(0,flange)]
    pts = [(x-cx, y-cy) for (x, y) in pts]        # center so origin = section centroid
    with BuildPart() as p:
        with BuildSketch(Plane(origin=(0,0,-L/2))):      # center along length too
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        extrude(amount=L)
    return p.part

# Flat plate with holes (holes at face positions, diameter in mm)
def plate(w, h, t, holes=None):
    holes = holes or []
    with BuildPart() as p:
        with BuildSketch(Plane.XY):
            Rectangle(w, h)
            for (u, v, d) in holes:
                if d:
                    Pos(u, v) * Circle(d/2, mode=Mode.SUBTRACT)
        extrude(amount=t)
    return p.part
```

## Orientation (member built along +Z → target axis)

`Rot(0,90,0)` maps +Z→+X. `Rot(-90,0,0)` maps +Z→+Y. Verify each new rotation with a render.

```python
def beam_x(L, y, z):   return Pos(0, y, z) * Rot(0, 90, 0) * channel(L)   # +X, centered
def beam_y(L, x, z):   return Pos(x, 0, z) * Rot(-90, 0, 0) * channel(L)  # +Y, centered
def beam_z(L, x, y):   return Pos(x, y, 0) * channel(L)                   # vertical, centered
```

> **Rail placement trap.** Because `channel(L)` is now centered, `beam_x(L, y, z)`
> runs `x ∈ [-L/2, +L/2]`. Do NOT call it with an edge coordinate as the center
> (e.g. `beam_x(980, 490, z)` makes it span `0..980`). Pass the center (`0` for a
> full-width rail). If the bounding box is unexpectedly large, this is almost
> always the cause.

## Vertical plate strap (width × height(Z) × thickness)

```python
def strap(width, height, thick, x, y, z, along="x"):
    b = plate(width, height, thick)   # w->X, h->Y, thick->Z
    b = Rot(90, 0, 0) * b             # height->Z, thick-> -Y
    if along == "y":
        b = Rot(0, 0, 90) * b
    return Pos(x, y, z) * b
```

## Assemble + punch holes after fusing (robust)

```python
from build123d import Cylinder

def drill(body, pos, dia, depth, axis="z"):
    if axis == "z":
        cyl = pos * Cylinder(dia/2, depth)
    elif axis == "y":
        cyl = pos * Rot(90, 0, 0) * Cylinder(dia/2, depth)
    else:  # x
        cyl = pos * Rot(0, 90, 0) * Cylinder(dia/2, depth)
    return body - cyl

body = Part()
for part in members:
    body = body + part
body = drill(body, Pos(cx, cy, z), 7.0, 20.0, axis="z")
```

## Export STL + watertight check

```python
from build123d import export_stl
export_stl(body, "model.stl", tolerance=0.5)

# ---- HARD GATE: assert the model bbox equals the envelope BEFORE detailing ----
# If this fails, an axis/envelope or centering bug exists — fix it now, not after
# you've added a hundred members. Run this on the skeleton BEFORE layering detail.
def assert_envelope(part, L, W, H, tol=3.0):
    s = part.bounding_box().size
    ok = abs(s.X - L) <= tol and abs(s.Y - W) <= tol and abs(s.Z - H) <= tol
    print(f"bbox = ({s.X:.1f},{s.Y:.1f},{s.Z:.1f})  target ({L},{W},{H})  {'OK' if ok else 'MISMATCH'}")
    assert ok, f"envelope mismatch {s} vs {L,W,H}"
```

> **Envelopes get flipped.** The classic error is reading the wrong number as the
> height (`880 is the width, height is 500`). Before modeling, cross-check the
> same envelope number in TWO matching views, and get the L×W×H axis assignment
> CONFIRMED with the user in one line (`998×880×500, right?`) if there is any
> doubt. A wrong envelope invalidates the whole model — one rebuild of an entire
> tank did exactly this.

### Watertight STL check (0 open boundary edges)

```python
import struct
from collections import Counter
data = open("model.stl","rb").read()
n = struct.unpack("<I", data[80:84])[0]
edge = Counter(); off = 84
for _ in range(n):
    v = struct.unpack("<12f", data[off:off+48])
    p = [(round(v[3],4),round(v[4],4),round(v[5],4)),
         (round(v[6],4),round(v[7],4),round(v[8],4)),
         (round(v[9],4),round(v[10],4),round(v[11],4))]
    for i in range(3):
        edge[tuple(sorted([p[i],p[(i+1)%3]]))] += 1
    off += 50
print("boundary edges:", sum(1 for c in edge.values() if c == 1))
```

> **STL export is EXPENSIVE — use a DXF/drawing for verification instead.**
> `export_stl` + `import_stl` builds a coarse mesh; every later step that touches
> the mesh (bounding box, `project_to_viewport`) is slow — a 24k-triangle import
> timed out at 120s. For CHECKING geometry (views, envelope, holes, counts) you
> rarely need STL at all: reuse the in-memory `Part`'s `project_to_viewport`
> (`tools/render_part.py`) or export a DXF (`ExportDXF`/`TechnicalDrawing`) and
> render it to PNG. A drawing is cheap, keeps text/annotation, and sometimes is
> all the user wants. Reserve STL for the watertight check or as an explicit mesh
> deliverable — rebuild-in-memory is the default.

## Technical drawing (DXF) — multi-view verification

```python
from datetime import date
from build123d import (Part, ShapeList, Pos, scale, TechnicalDrawing,
                       PageSize, ExportDXF, Unit, LineType)
from build123d import Draft  # extension-line style (older versions: from build123d import Draft)

def project_to_2d(part, origin, up, page_origin, factor=1.0):
    scaled = part if factor == 1.0 else scale(part, factor)
    visible, hidden = scaled.project_to_viewport(origin, up, look_at=(0,0,0))
    return (ShapeList([Pos(*page_origin) * e for e in visible]),
            ShapeList([Pos(*page_origin) * e for e in hidden]))

def build_drawing(model, dxf_path, png_path, scale=0.28):
    box = model.bounding_box(); c = box.center()
    model = Pos(-c.X, -c.Y, -c.Z) * model
    L = box.size.length
    border = TechnicalDrawing(designed_by="who", design_date=date.today(),
                              page_size=PageSize.A2, title="part", sub_title="mm",
                              drawing_number="no", sheet_number=1, drawing_scale=1)
    page = border.bounding_box().size
    vis, hid = [], []
    for origin, up, po in [((L*2.2,-L*2.2,L*1.6),(0,0,1),(page.X*-0.20, page.Y*0.26)),   # iso
                           ((0,0,L*6),(0,1,0),(page.X*-0.20, page.Y*-0.10)),             # top
                           ((0,-L*6,0),(0,0,1),(page.X*0.06, page.Y*0.02)),               # front
                           ((L*6,0,0),(0,0,1),(page.X*0.30, page.Y*0.02))]:              # side
        v, h = project_to_2d(model, origin, up, po, scale)
        vis += v; hid += h
    ex = ExportDXF(unit=Unit.MM)
    ex.add_layer("Visible"); ex.add_layer("Hidden", line_type=LineType.ISO_DOT)
    ex.add_shape(vis, layer="Visible"); ex.add_shape(hid, layer="Hidden")
    ex.add_shape(border, layer="Visible")
    ex.write(dxf_path)
    render_dxf(dxf_path, png_path)
```

## Render the projected views headlessly (verified)

`build123d.project_to_viewport` does the projection; **matplotlib draws the 2D
edges as polylines on a white background.** This is a clean technical line render
with no dependencies on ezdxf. (MATLAB mesh/surface renders mislead — judge frames
from edge-line views.) For rendering an actual existing DXF to PNG, use the
`render_dxf` `ezdxf` function below instead — it reproduces the real drawing
including text. Do NOT attempt older `Frontend(RenderContext(...), config=...)`
call signatures directly; use the `RenderContext`/`MatplotlibBackend` form shown
in `render_dxf`.

> **Do NOT project an imported STL.** `project_to_viewport` on `import_stl(...)`
> of a 24k-triangle mesh timed out at 120s+; on the parametric `Part` built in
> memory it runs in seconds. Always build the part in memory and project that,
> or use the `render_part` tool.

```python
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import Pos

def project_views(model, views, out_prefix="proj"):
    box = model.bounding_box(); c = box.center()
    centered = Pos(-c.X, -c.Y, -c.Z) * model
    L = box.size.length
    # (name, (origin, up))  up=+Z for elevations, ±Y for plans
    views = views or [
        ("top",    ((0, 0, L*6), (0, 1, 0))),     # X-Y plan
        ("bottom", ((0, 0, -L*6), (0, -1, 0))),   # X-Y from below
        ("front",  ((0, -L*6, 0), (0, 0, 1))),    # X-Z elevation (look +Y)
        ("side",   ((L*6, 0, 0), (0, 0, 1))),     # Y-Z elevation (look -X)
    ]
    for name, (origin, up) in views:
        vis, hid = centered.project_to_viewport(origin, up, look_at=(0, 0, 0))
        fig, ax = plt.subplots(figsize=(13, 12))
        for edges, color, lw in ((hid, "0.62", 0.6), (vis, "k", 1.1)):
            for e in edges:
                pts = [e.position_at(i / 12.0) for i in range(13)]
                ax.plot([p.X for p in pts], [p.Y for p in pts], color=color, lw=lw)
        ax.set_aspect("equal"); ax.axis("off")
        fig.savefig(f"{out_prefix}_{name}.png", dpi=110, facecolor="white",
                    bbox_inches="tight")
        plt.close(fig)
```

Then compose the drawing-vs-model side-by-side with `PIL` (see
`verification-comparison.md` `pair()`): content-crop both, equal-height resize,
paste side by side on white.

## Render an existing DXF to PNG headlessly (verified — the main renderer)

When you already have a DXF (exported via `ExportDXF`, or the raw drawing file),
render it to a crisp PNG with `ezdxf`'s matplotlib backend. This is the single
most useful renderer — it reproduces the actual technical drawing (with visible
geometry) at high resolution for comparison. **Use `dpi=300`** so dimension text
and fine edges stay legible when cropping.

```python
import ezdxf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

def render_dxf(dxf_path, png_path, dpi=300):
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    fig = plt.figure(figsize=(28, 16), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])          # full-bleed, no margins
    ctx = RenderContext(doc)
    backend = MatplotlibBackend(ax)
    Frontend(ctx, backend).draw_layout(msp, finalize=True)
    fig.savefig(png_path, dpi=dpi, facecolor="white")
    plt.close(fig)

render_dxf("part.dxf", "src_full.png")        # then crop + compare with PIL
```

`render_dxf` above is the function the `build_drawing`/sign-off examples call —
now actually defined (earlier drafts referenced it without defining it).
`figsize` only sets aspect; resolution comes from `dpi`.

## Final sign-off drawing (dimensioned A4) — use the tool

> **Recommended: `tools/export_drawing.py`.** It does the whole sheet in one call —
> projects the two key views, lays them on an A4 landscape frame with border +
> zone grid + title block, and adds real dimension callouts (linear / diameter /
> radius) with `ezdxf`. Pass a `dims` dict describing each callout; run against a
> `Part` and it writes `<base>_dim.dxf` + `<base>_dim.png` (white background,
> black lines). This replaces the manual wiring below for most deliverables.

> **VISUAL SELF-CHECK — fix obvious problems before presenting.** The render is
> the proof, so read it as an IMAGE (the PNG), never judge from the DXF text. A
> technically-correct DXF can still look wrong on paper. There is no auto-layout:
> iterate — render, spot the worst offender, shift one `mpoint`/`base`/view-center
> in the `dims` dict, re-render.
> - **Nothing pokes outside the inner frame** (IX0..IX1, IY0..IY1). A leader,
>   dimension base, or callout text sitting in the margin is an overshoot — pull
>   the view center in, shrink `sc`, or shorten the offset.
> - **Views must not overlap.** Front (left) and plan (right), nor their dims, may
>   touch. If they do, widen the x-gap between centers or drop `sc`.
> - **Text alignment.** Title-block labels/values sit one per row, clearly inside
>   their cell, not straddling a divider or half off the block. Value column and
>   label column keep a fixed x so they line up. A title clipping a line → raise
>   its baseline.
> - **A diameter/radius leader crossing INTO a circle is intended** (it passes
>   through the center). Crossing a DIFFERENT view or another callout is a
>   misplace — move that `mpoint`.

For reference, the build123d-official route relies on `TechnicalDrawing`,
`ExtensionLine` and `ExportSVG`. It lays out a sheet border, view titles,
extension-line dimensions, and text — exported to SVG rather than DXF. Supply
your own `Part`.

```python
from datetime import date
from build123d import *
try:
    from ocp_vscode import show   # optional live viewer
    HAS_VIEWER = True
except ImportError:
    HAS_VIEWER = False
    def show(*a, **k): pass

def project_to_2d(part, viewport_origin, viewport_up, page_origin, scale_factor=1.0):
    scaled = part if scale_factor == 1.0 else scale(part, scale_factor)
    visible, hidden = scaled.project_to_viewport(viewport_origin, viewport_up, look_at=(0, 0, 0))
    visible = [Pos(*page_origin) * e for e in visible]
    hidden  = [Pos(*page_origin) * e for e in hidden]
    return ShapeList(visible), ShapeList(hidden)

part = YOUR_PART                                  # <- your Part here
border = TechnicalDrawing(designed_by="you", design_date=date.today(),
                          page_size=PageSize.A4, title="Part", sub_title="Units: mm",
                          drawing_number="1", sheet_number=1, drawing_scale=1)
page_size = border.bounding_box().size
drafting_options = Draft(font_size=3.5, decimal_precision=1, display_units=False)

vis, hid = [], []
# isometric, then top / front / side; spread them with page_origin
iv, ih = project_to_2d(part, (100, 100, 100), (0, 0, 1), page_size * 0.3, 0.75)
vis += iv; hid += ih
for origin, up, po in [((0, 0, 100), (0, 1, 0), (page_size.X*-0.3, page_size.Y*0.25)),   # top
                       ((0, -100, 0), (0, 0, 1), (page_size.X*-0.3, page_size.Y*-0.125)),# front
                       ((100, 0, 0), (0, 0, 1), (0, page_size.Y*0.15))]:                 # side
    v, _ = project_to_2d(part, origin, up, po)
    vis += v

# example dimensioning: an ExtensionLine off one edge, and a title Text
top_bbox = Curve(vis).bounding_box()
perimeter = Pos(*top_bbox.center()) * Rectangle(top_bbox.size.X, top_bbox.size.Y)
d1 = ExtensionLine(border=perimeter.edges().sort_by(Axis.X)[-1], offset=1*CM, draft=drafting_options)
l1 = Text("Plan View", 6); l1.position = vis.sort_by(Axis.Y)[-1].center() + (0, 5*MM)

exporter = ExportSVG(unit=Unit.MM)
exporter.add_layer("Visible")
exporter.add_layer("Hidden", line_type=LineType.ISO_DOT)
exporter.add_shape(vis, layer="Visible")
exporter.add_shape(hid, layer="Hidden")
exporter.add_shape(border, layer="Visible")
exporter.add_shape([d1, l1], layer="Visible")
exporter.write("part_drawing.svg")

show(border, vis, d1, l1)      # ocp_vscode live viewer (optional)
```

Use this (or the fuller official example with a dimension on each view) for the
**final present/sign-off**; use the raw `project_views` edge-lines during
iteration (faster, no border needed). Both rely on the same
`project_to_viewport`, so the geometry shown is identical — only the sheet
annotations differ.
