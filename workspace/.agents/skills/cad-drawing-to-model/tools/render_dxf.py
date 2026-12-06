#!/usr/bin/env python3
"""Render any DWG/DXF to a crisp PNG for VISUAL READING (not parsing).

The #1 step in this skill: render the drawing to an image and read numbers off
the picture. ezdxf's matplotlib backend reproduces the real drawing including
dimension text and the title block.

Usage:
    python render_dxf.py input.dxf output.png [dpi]

Notes:
  - dpi=300 keeps dimension text & fine edges legible when cropping.
  - Only works on DXF. For a real DWG, first convert (e.g. `dwg2dxf`); some
    DWG-to-image renders (e.g. a DWG-MCP-style tool) are UNRELIABLE for text —
    they can produce blank/garbled output. ezdxf on the DXF is the trustworthy
    path.
"""
import sys
import ezdxf
import matplotlib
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
    print(f"rendered {png_path} @ {dpi}dpi")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    render_dxf(sys.argv[1], sys.argv[2], dpi)
