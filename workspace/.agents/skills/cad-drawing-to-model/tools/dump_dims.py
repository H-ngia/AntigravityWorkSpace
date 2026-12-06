#!/usr/bin/env python3
"""Dump all DIMENSION entities from a DXF as a cross-check table.

Purpose: VERIFY numbers you read off the rendered image. The skill is strict
that you must READ the drawing visually, not parse it. This tool is the
complement — after you read values off the picture, run this to confirm you
didn't mis-read (e.g. `667` vs `867`, `400` vs `490`). It lists layer,
dimension kind, the dimension text, and ezdxf's measured value, plus overlay
and thread/radius callout text (2-R2, 4-M6, 4-Ø7).

Usage:
    python dump_dims.py input.dxf

dimtype bit flags (raw int): the low nibble selects the type (0=linear,
1=linear/aligned, 2=angular, 3=diameter, 4=radius, 5=ordinate, 6=arc-length).
`text` is the human callout (e.g. '4-M6', '2-R2', '4-Ø7' as '4-%%C7').
"""
import sys
import ezdxf

# dimtype is a bitfield; the LOW nibble selects the type:
# 0b0000=rotated-line, 0b0001=aligned, 0b0010=angular,
# 0b0011=diameter, 0b0100=radius, 0b0101=ordinate, 0b0110=arc-length.
KIND = {0x0: "linear", 0x1: "linear", 0x2: "angular", 0x3: "diameter",
        0x4: "radius", 0x5: "ordinate", 0x6: "arc"}


def dump(dxf_path):
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    rows = []
    for e in msp:
        if e.dxftype() != "DIMENSION":
            continue
        base = e.dxf.dimtype & 0x0F
        kind = KIND.get(base, f"type{base}")
        try:
            m = e.get_measurement()
        except Exception:
            m = float("nan")
        rows.append((e.dxf.layer, kind, e.dxf.text, m))
    # stable ordering: by measured value for easy scanning
    rows.sort(key=lambda r: (r[0], r[3]))
    print(f"{'layer':<10}{'kind':<10}{'text':<14}{'measured':>9}")
    print("-" * 45)
    for layer, kind, text, m in rows:
        print(f"{layer:<10}{kind:<10}{text!r:<14}{m:>9.3f}")
    print(f"\n{len(rows)} dimensions")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    dump(sys.argv[1])
