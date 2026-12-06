#!/usr/bin/env python3
"""Export a build123d Part as a DIMENSIONED A4 technical drawing (DXF + PNG).

This is the final present/sign-off stage. It projects the part into the two key
views (front elevation + top plan), lays them onto an A4 landscape frame with a
border + zone grid + title block, adds real dimension callouts (linear /
diameter / radius) from the part's dimensions, and renders a white-background
PNG.

It exists because the build123d-built-in `TechnicalDrawing` needs manual
dimension wiring and is awkward; this does the whole sheet in one call and
captures the ezdxf gotchas encountered in practice (see "GOTCHAS").

Usage:
    from export_drawing import export_drawing
    export_drawing(part, dims=my_dims, drawing_no="X.X", title="Part",
                   qty=4, material="45", unit="mm")

`dims` describes what to annotate on each view. Coordinates are in the CENTERED
part frame (x,y in the projected plane, mm). Offsets and the view scale SC are
applied internally, so specify geometry positions in real mm and callouts will
follow. See EXAMPLE at the bottom.

GOTCHAS (verified, ezdxf 1.x / build123d 0.11.1):
  - `msp.add_*_dim(...)` returns a DimStyleOverride wrapper, NOT the entity.
    So pass `text=` and `dxfattribs={"layer": ...}` as arguments; you cannot
    set `.dxf.text` / `.dxf.layer` afterwards.
  - Diameter/radius dims take `center=` + `mpoint=` (a point on the circle,
    roughly toward where the leader should sit). Radius dims need `radius=None`.
  - `doc.dimstyles` has "Standard" by default (NOT "EZDXF").
  - White background + black lines requires ENUM values from
    ezdxf.addons.drawing.config: `BackgroundPolicy.WHITE` and
    `ColorPolicy.BLACK`. Passing the strings "white"/"black" is silently
    IGNORED (the render stays dark).
  - Flange thickness is a VERTICAL dimension: use angle=90 with the base set
    beside the flange (not angle=0 across the view — that leaves the text
    floating above the part).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import *
from build123d import ExportDXF, Unit

# ---- A4 landscape geometry (mm) ----
PW, PH = 297.0, 210.0
ML, MR, MT, MB = 25.0, 8.0, 8.0, 8.0
IX0, IY0 = ML, MB
IX1, IY1 = PW - MR, PH - MT


def _place(edges, cx, cy, sc):
    return [Pos(cx, cy, 0) * scale(e, sc) for e in edges]


def export_drawing(part, dims=None, drawing_no="", title="", qty=1,
                   material="", unit="mm", sc=0.85, out_base="part_drawing",
                   dpi=180, title_rows=None):
    """Write a dimensioned A4 sheet for `part`.

    dims: dict with optional keys "front" and "plan", each a list of calloff
      tuples resolved by tags:
        ("lin",  p1, p2, base, angle, text)
        ("dia",  center, mpoint, text)
        ("rad",  center, mpoint, text)
      Coordinates are in the centered part plane (mm), auto-scaled by `sc`.
    title_rows: list of (label, value) pairs for the title block, bottom-up.
    """
    dims = dims or {"front": [], "plan": []}
    title_rows = title_rows or [("数量", str(qty)), ("材料", material), ("单位", unit)]

    # center the part
    box = part.bounding_box(); c = box.center()
    model = Pos(-c.X, -c.Y, -c.Z) * part

    # project the two views
    fv, fh = model.project_to_viewport((0, -900, 0), (0, 0, 1), look_at=(0, 0, 0))
    tv, th = model.project_to_viewport((0, 0, 900), (0, 1, 0), look_at=(0, 0, 0))

    # place inside the inner frame (front left, plan upper-right)
    FX_C, FY_C = IX0 + 75, IY0 + 135
    TX_C, TY_C = IX0 + 190, IY0 + 150
    fv = _place(fv, FX_C, FY_C, sc); fh = _place(fh, FX_C, FY_C, sc)
    tv = _place(tv, TX_C, TY_C, sc); th = _place(th, TX_C, TY_C, sc)

    geo = out_base + "_geo.dxf"
    ex = ExportDXF(unit=Unit.MM)
    ex.add_layer("Visible"); ex.add_layer("Hidden")
    ex.add_shape(fv, layer="Visible"); ex.add_shape(fh, layer="Hidden")
    ex.add_shape(tv, layer="Visible"); ex.add_shape(th, layer="Hidden")
    ex.write(geo)

    import ezdxf
    doc = ezdxf.readfile(geo)
    msp = doc.modelspace()
    doc.units = ezdxf.units.MM
    doc.layers.add("FRAME", dxfattribs={"color": 0})
    doc.layers.add("DIM", dxfattribs={"color": 0})
    for la in doc.layers:
        try: la.color = 0
        except Exception: pass

    def lin(p1, p2, base, angle, text):
        msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=text,
            dimstyle="Standard", override={"dimtxt": 6, "dimasz": 3, "dimgap": 1},
            dxfattribs={"layer": "DIM"}).render()

    def dia(center, mpoint, text):
        msp.add_diameter_dim(center=center, mpoint=mpoint, text=text,
            dimstyle="Standard", override={"dimtxt": 6, "dimasz": 3, "dimgap": 1},
            dxfattribs={"layer": "DIM"}).render()

    def rad(center, mpoint, text):
        msp.add_radius_dim(center=center, mpoint=mpoint, radius=None, text=text,
            dimstyle="Standard", override={"dimtxt": 6, "dimasz": 3, "dimgap": 1},
            dxfattribs={"layer": "DIM"}).render()

    def txt(s, x, y, h=5, rot=0):
        msp.add_text(s, dxfattribs={"layer": "DIM", "height": h}).set_placement((x, y))

    def ln(x1, y1, x2, y2):
        msp.add_line((x1, y1), (x2, y2), dxfattribs={"layer": "FRAME"})

    def rect(x1, y1, x2, y2):
        ln(x1, y1, x2, y1); ln(x1, y2, x2, y2); ln(x1, y1, x1, y2); ln(x2, y1, x2, y2)

    # dims on each view (coordinates are real mm; scale by sc about the view center)
    for view, (vcx, vcy) in (("front", (FX_C, FY_C)), ("plan", (TX_C, TY_C))):
        for spec in dims.get(view, []):
            kind = spec[0]
            if kind == "lin":
                _, p1, p2, base, angle, text = spec
                lin((vcx + p1[0]*sc, vcy + p1[1]*sc), (vcx + p2[0]*sc, vcy + p2[1]*sc),
                    (vcx + base[0]*sc, vcy + base[1]*sc), angle, text)
            elif kind == "dia":
                _, cc, mp, text = spec
                dia((vcx + cc[0]*sc, vcy + cc[1]*sc), (vcx + mp[0]*sc, vcy + mp[1]*sc), text)
            elif kind == "rad":
                _, cc, mp, text = spec
                rad((vcx + cc[0]*sc, vcy + cc[1]*sc), (vcx + mp[0]*sc, vcy + mp[1]*sc), text)

    # ---- A4 frame + zone grid ----
    rect(0, 0, PW, PH); rect(IX0, IY0, IX1, IY1)
    NCOL, NROW = 8, 6
    CW = (IX1 - IX0) / NCOL; RH = (PH - MT - MB) / NROW
    for i in range(1, NCOL):
        x = IX0 + CW * i
        ln(x, PH - MT, x, PH); ln(x, 0, x, MB)
    for j in range(1, NROW):
        y = MB + RH * j
        ln(0, y, IX0, y); ln(IX1, y, PW, y)

    # ---- title block (bottom-right), n rows ----
    n = len(title_rows)
    TBH = 14 * n + 4
    TBX0, TBY0 = IX1 - 140, IY0
    TBX1, TBY1 = IX1, IY0 + TBH
    rect(TBX0, TBY0, TBX1, TBY1)
    for i in range(1, n):
        yy = IY0 + 14 * i
        ln(TBX0, yy, TBX1, yy)
    LX = TBX0 + 70
    ln(LX, TBY0, LX, TBY1)
    val_x, lab_x = LX + 5, TBX0 + 4
    for i, (label, value) in enumerate(reversed(title_rows)):
        base_y = TBY0 + 14 * i + 4
        txt(value, val_x, base_y, 5)
        txt(label, lab_x, base_y, 5)
    # drawing no / title in the two top rows
    if drawing_no:
        txt(drawing_no, val_x, TBY0 + 14 * n + 4 - 14 + 14, 5)
    if title:
        txt(title, val_x, TBY0 + 14 * n + 4 - 14 + 4, 5)

    doc.saveas(out_base + "_dim.dxf")
    os.remove(geo)
    print("DXF:", out_base + "_dim.dxf")

    # ---- render white bg / black lines ----
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    doc2 = ezdxf.readfile(out_base + "_dim.dxf")
    fig = plt.figure(figsize=(14, 10), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE,
                        color_policy=ColorPolicy.BLACK)
    Frontend(RenderContext(doc2), MatplotlibBackend(ax), config=cfg).draw_layout(
        doc2.modelspace(), finalize=True)
    fig.savefig(out_base + "_dim.png", dpi=dpi, facecolor="white"); plt.close(fig)
    print("PNG:", out_base + "_dim.png")


EXAMPLE = """\
    # generic flange part: front elevation (X-Z) + top plan (X-Y)
    # Front view coords (centered): half-height 55, half-width 37, flange t 12, boss 45
    export_drawing(
        part,
        dims={
            "front": [
                ("lin", (0,-55), (0,55), (62,0), 90, "110"),
                ("lin", (-37,-55), (37,-55), (0,-80), 0, "74"),
                ("lin", (-37,-55), (-37,-43), (-57,-49), 90, "12"),
                ("lin", (-37,43), (-37,55), (-57,49), 90, "12"),
                ("lin", (-22.5,-43), (22.5,-43), (0,-55), 0, "45"),
            ],
            "plan": [
                ("lin", (0,37), (0,-37), (52,0), 90, "74"),
                ("lin", (-37,-37), (37,-37), (0,-55), 0, "74"),
                ("rad", (-33,33), (-52,52), "R4"),
                ("dia", (0,0), (-52,-16), "Ø45"),
                ("dia", (0,0), (52,-13), "Ø22"),
            ],
        },
        drawing_no="1.0", title="Part", qty=1, material="S275",
        unit="mm",
    )
"""

if __name__ == "__main__":
    print(__doc__)
