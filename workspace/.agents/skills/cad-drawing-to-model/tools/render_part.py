#!/usr/bin/env python3
"""Render a build123d Part to orthographic + iso view PNGs (edge-line projection).

Use for VERIFICATION: after assembling the model, generate the same views the
drawing shows, compare side-by-side against the original (see
verification-comparison.md). Edge-line projection is the correct matplotlib use
— a shaded mesh hides topology and misleads.

Build the part IN MEMORY and pass it in; do NOT import an exported STL here.
(project_to_viewport is slow on an imported mesh — 24k triangles timed out at
120s; on the parametric Part it is fast.) This is the recurring gotcha.

Usage:
    from your_model import part
    from render_part import render_part
    render_part(part, views=["top","front","side","iso"], out="proj")
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import Pos

UP_ELEV = (0, 0, 1)
UP_PLAN = (0, 1, 0)

DEFAULT_VIEWS = [
    ("top",    lambda L: ((0, 0, L * 6), UP_PLAN)),   # X-Y plan, look -Z
    ("front",  lambda L: ((0, -L * 6, 0), UP_ELEV)),  # X-Z elevation, look +Y
    ("side",   lambda L: ((L * 6, 0, 0), UP_ELEV)),   # Y-Z elevation, look -X
    ("iso",    lambda L: ((L * 1.6, L * 1.6, L * 1.2), UP_ELEV)),
]


def render_part(part, views=None, out="proj", dpi=140):
    box = part.bounding_box()
    c = box.center()
    centered = Pos(-c.X, -c.Y, -c.Z) * part
    L = box.size.length
    views = views or DEFAULT_VIEWS
    for name, getter in views:
        origin, up = getter(L)
        vis, hid = centered.project_to_viewport(origin, up, look_at=(0, 0, 0))
        fig, ax = plt.subplots(figsize=(7, 7))
        for edges, color, lw in ((hid, "0.6", 0.6), (vis, "k", 1.2)):
            for e in edges:
                pts = [e.position_at(i / 16.0) for i in range(17)]
                ax.plot([p.X for p in pts], [p.Y for p in pts],
                        color=color, lw=lw)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.savefig(f"{out}_{name}.png", dpi=dpi, facecolor="white",
                    bbox_inches="tight")
        plt.close(fig)
        print(f"wrote {out}_{name}.png")


if __name__ == "__main__":
    import sys
    print("import a part and call render_part(part, views=[...])")
