#!/usr/bin/env python3
"""
CAD Drawing Inspection Tool for Propeller Automation
Reads a DXF file using ezdxf and produces a structured summary of:
- File header, version, units ($INSUNITS)
- Layer structure (name, color, linetype, lineweight, entity count)
- Entity breakdown (types, total count)
- Bounding extents in Model Space
- Block definitions and references
- Dimension styles
"""

import sys
import json
import argparse
from pathlib import Path
import ezdxf

def inspect_dxf(file_path: str) -> dict:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    doc = ezdxf.readfile(str(path))
    msp = doc.modelspace()

    # 1. Header info
    header = {
        "filename": path.name,
        "dxfversion": doc.dxfversion,
        "acad_release": doc.acad_release,
        "insunits": doc.header.get("$INSUNITS", 0),
        "insunits_desc": {
            0: "Unspecified",
            1: "Inches",
            4: "Millimeters",
            6: "Meters"
        }.get(doc.header.get("$INSUNITS", 0), "Custom"),
        "measurement": doc.header.get("$MEASUREMENT", 0)  # 0 = Imperial, 1 = Metric
    }

    # 2. Layers info
    layers = {}
    for layer in doc.layers:
        layers[layer.dxf.name] = {
            "color": layer.dxf.color,
            "linetype": layer.dxf.linetype,
            "lineweight": layer.dxf.lineweight,
            "is_locked": layer.is_locked(),
            "is_frozen": layer.is_frozen(),
            "entity_count": 0
        }

    # 3. Entity breakdown & count
    entity_counts = {}
    for e in msp:
        etype = e.dxftype()
        entity_counts[etype] = entity_counts.get(etype, 0) + 1
        lay = e.dxf.layer
        if lay in layers:
            layers[lay]["entity_count"] += 1
        else:
            layers[lay] = {"entity_count": 1, "unregistered": True}

    # 4. Extents
    try:
        from ezdxf import bbox
        box = bbox.extents(msp)
        extents = {
            "min": [round(box.extmin.x, 3), round(box.extmin.y, 3)],
            "max": [round(box.extmax.x, 3), round(box.extmax.y, 3)],
            "width": round(box.extmax.x - box.extmin.x, 3),
            "height": round(box.extmax.y - box.extmin.y, 3)
        }
    except Exception:
        extents = {"min": None, "max": None, "width": None, "height": None}

    # 5. Blocks
    blocks = [b.name for b in doc.blocks if not b.name.startswith("*")]

    # 6. Dimstyles
    dimstyles = [ds.dxf.name for ds in doc.dimstyles]

    return {
        "header": header,
        "extents": extents,
        "total_entities": sum(entity_counts.values()),
        "entity_counts": entity_counts,
        "layers": layers,
        "blocks": blocks,
        "dimstyles": dimstyles
    }

def main():
    parser = argparse.ArgumentParser(description="Inspect a CAD DXF drawing")
    parser.add_argument("--input", "-i", required=True, help="Path to .dxf drawing")
    parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    try:
        data = inspect_dxf(args.input)
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            h = data["header"]
            ext = data["extents"]
            print(f"=== CAD INSPECTION: {h['filename']} ===")
            print(f"Format: {h['dxfversion']} ({h['acad_release']}) | Units: {h['insunits_desc']} (Code {h['insunits']})")
            print(f"Extents: W={ext['width']} mm x H={ext['height']} mm from {ext['min']} to {ext['max']}")
            print(f"Total Entities: {data['total_entities']}")
            print("\nEntity Breakdown:")
            for k, v in sorted(data["entity_counts"].items()):
                print(f"  - {k}: {v}")
            print("\nLayers:")
            for k, v in sorted(data["layers"].items()):
                print(f"  - {k:15}: {v['entity_count']} entities, color={v.get('color')}, ltype={v.get('linetype')}, weight={v.get('lineweight')}")
            if data["blocks"]:
                print(f"\nBlocks: {', '.join(data['blocks'])}")
            if data["dimstyles"]:
                print(f"Dimstyles: {', '.join(data['dimstyles'])}")
    except Exception as e:
        print(f"Error inspecting drawing: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
