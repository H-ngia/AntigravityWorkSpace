#!/usr/bin/env python3
"""
CAD Drawing Quality Gate & Validation Tool
Audits a DXF drawing file against CAD standards and drawing profile rules.
Outputs a structured validation report (PASS / PASS_WITH_WARNINGS / FAIL).
"""

import sys
import json
import argparse
from pathlib import Path
import ezdxf
from ezdxf import bbox

def validate_dxf(file_path: str, profile_path: str = None) -> dict:
    path = Path(file_path)
    if not path.is_file():
        return {
            "status": "FAIL",
            "errors": [f"Drawing file not found: {file_path}"],
            "warnings": [],
            "metrics": {}
        }

    errors = []
    warnings = []
    metrics = {}

    # Level 1: Syntactic check
    try:
        doc = ezdxf.readfile(str(path))
        msp = doc.modelspace()
    except Exception as e:
        return {
            "status": "FAIL",
            "errors": [f"Level 1 Syntactic Failure: Cannot parse DXF file: {e}"],
            "warnings": [],
            "metrics": {}
        }

    # Level 2: Geometry Health
    degenerate_lines = 0
    nan_coords = 0
    total_entities = 0

    for e in msp:
        total_entities += 1
        dxftype = e.dxftype()
        if dxftype == "LINE":
            start = e.dxf.start
            end = e.dxf.end
            dx = end.x - start.x
            dy = end.y - start.y
            dz = end.z - start.z
            length_sq = dx*dx + dy*dy + dz*dz
            if length_sq < 1e-8:
                degenerate_lines += 1

    if degenerate_lines > 0:
        warnings.append(f"Level 2: Found {degenerate_lines} degenerate zero-length LINE entities")

    # Level 3: CAD Standard & Layers
    entities_on_zero = len(list(msp.query('*[layer=="0"]')))
    if entities_on_zero > 0:
        errors.append(f"Level 3: Found {entities_on_zero} entities left on default Layer '0' (Violates CAD standards)")

    entities_on_defpoints = len(list(msp.query('*[layer=="Defpoints"]')))
    if entities_on_defpoints > 0:
        warnings.append(f"Level 3: Found {entities_on_defpoints} entities on non-printing layer 'Defpoints'")

    # Level 4: Layout & Bounding Box
    try:
        box = bbox.extents(msp)
        metrics["extents"] = {
            "min": [round(box.extmin.x, 2), round(box.extmin.y, 2)],
            "max": [round(box.extmax.x, 2), round(box.extmax.y, 2)],
            "width": round(box.extmax.x - box.extmin.x, 2),
            "height": round(box.extmax.y - box.extmin.y, 2)
        }
    except Exception as e:
        warnings.append(f"Level 4: Could not compute bounding extents: {e}")

    # Check against profile if provided
    profile_data = None
    if profile_path and Path(profile_path).is_file():
        try:
            profile_data = json.loads(Path(profile_path).read_text(encoding="utf-8"))
            metrics["profile_used"] = profile_data.get("profile_name", "CUSTOM")

            # Check sheet bounds
            sheet = profile_data.get("sheet", {})
            sw = sheet.get("width_mm")
            sh = sheet.get("height_mm")
            if sw and sh and "extents" in metrics:
                ext = metrics["extents"]
                if ext["width"] > sw * 1.05 or ext["height"] > sh * 1.05:
                    warnings.append(f"Level 4: Drawing geometry ({ext['width']}x{ext['height']} mm) exceeds sheet size ({sw}x{sh} mm)")

            # Check required layers
            req_layers = [lay["name"] for lay in profile_data.get("layers", []) if not lay.get("reserved")]
            doc_layer_names = set(lay.dxf.name for lay in doc.layers)
            for rl in req_layers:
                if rl not in doc_layer_names:
                    warnings.append(f"Level 3: Recommended layer '{rl}' missing from drawing layer table")
        except Exception as e:
            warnings.append(f"Profile check error: {e}")

    metrics["total_entities"] = total_entities
    metrics["degenerate_lines"] = degenerate_lines
    metrics["layer_zero_entities"] = entities_on_zero

    status = "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS")

    return {
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics
    }

def main():
    parser = argparse.ArgumentParser(description="Audit and validate a CAD DXF drawing")
    parser.add_argument("--input", "-i", required=True, help="Path to .dxf drawing")
    parser.add_argument("--profile", "-p", help="Path to drawing profile JSON")
    parser.add_argument("--report", "-r", help="Path to write JSON validation report")
    args = parser.parse_args()

    res = validate_dxf(args.input, args.profile)

    if args.report:
        Path(args.report).write_text(json.dumps(res, indent=2), encoding="utf-8")

    print(f"=== CAD VALIDATION RESULT: {res['status']} ===")
    if res["errors"]:
        print("\nERRORS:")
        for err in res["errors"]:
            print(f"  [X] {err}")
    if res["warnings"]:
        print("\nWARNINGS:")
        for w in res["warnings"]:
            print(f"  [!] {w}")
    if not res["errors"] and not res["warnings"]:
        print("  All quality gates passed successfully.")

    sys.exit(1 if res["status"] == "FAIL" else 0)

if __name__ == "__main__":
    main()
