#!/usr/bin/env python3
"""
OpenCASCADE B-Rep Hidden Line Removal (HLR) Projector for Propeller CAD Models
Extracts exact 2D orthographic curves from 3D STEP solid models.
Employs CadQuery / OpenCASCADE OCP HLRBRep_Algo with all 7 compound classifications:
- Visible Sharp Crease (VCompound)
- Visible Silhouette Outlines (OutLineVCompound - critical for cylindrical hubs and hydrofoils)
- Visible Tangent Transitions (Rg1LineVCompound - fillets)
- Visible Sewn Boundaries (RgNLineVCompound)
- Hidden Sharp Crease (HCompound)
- Hidden Silhouette Outlines (OutLineHCompound - internal bore)
- Hidden Tangent Transitions (Rg1LineHCompound)
"""

import sys
import math
import json
import argparse
from pathlib import Path

try:
    import cadquery as cq
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GeomAbs import GeomAbs_Line, GeomAbs_Circle
    from OCP.TopoDS import TopoDS
except ImportError as err:
    print(f"Error importing CadQuery / OpenCASCADE: {err}", file=sys.stderr)
    print("Ensure cadquery and cadquery-ocp are installed.", file=sys.stderr)

class PropellerHLRProjector:
    def __init__(self, step_path: str):
        self.step_path = Path(step_path)
        if not self.step_path.is_file():
            raise FileNotFoundError(f"STEP file not found: {step_path}")
        
        # Load solid
        wp = cq.importers.importStep(str(self.step_path))
        self.shape = wp.val().wrapped

    def project_views(self, discretization_segments: int = 48) -> dict:
        """
        Projects orthographic views:
        - front (transverse view): looking along +Z or -Y
        - side (axial view): looking from transverse X towards YZ plane
        - top (plan view)
        """
        view_axes = {
            # Front / Transverse View (Looking along shaft towards XY plane)
            "front": (gp_Dir(0, -1, 0), gp_Dir(1, 0, 0)),
            # Side / Axial Section View
            "side":  (gp_Dir(1, 0, 0), gp_Dir(0, 0, 1)),
            # Top / Plan View
            "top":   (gp_Dir(0, 0, 1), gp_Dir(1, 0, 0)),
        }

        origin = gp_Pnt(0, 0, 0)
        projections = {}

        for vname, (normal, xdir) in view_axes.items():
            hlr = HLRBRep_Algo()
            hlr.Add(self.shape)
            hlr.Projector(HLRAlgo_Projector(gp_Ax2(origin, normal, xdir)))
            hlr.Update()

            ts = HLRBRep_HLRToShape(hlr)
            edge_list = []

            # 1. Visible compounds
            for compound in (
                ts.VCompound(),
                ts.OutLineVCompound(),
                ts.Rg1LineVCompound(),
                ts.RgNLineVCompound(),
            ):
                self._extract_compound(compound, edge_list, hidden=False, segs=discretization_segments)

            # 2. Hidden compounds
            for compound in (
                ts.HCompound(),
                ts.OutLineHCompound(),
                ts.Rg1LineHCompound(),
            ):
                self._extract_compound(compound, edge_list, hidden=True, segs=discretization_segments)

            projections[vname] = edge_list

        return projections

    def _extract_compound(self, compound, out_list, hidden: bool, segs: int):
        if compound.IsNull():
            return

        exp = TopExp_Explorer(compound, TopAbs_EDGE)
        while exp.More():
            edge = TopoDS.Edge_s(exp.Current())
            adaptor = BRepAdaptor_Curve(edge)
            u1 = adaptor.FirstParameter()
            u2 = adaptor.LastParameter()
            ctype = adaptor.GetType()

            if ctype == GeomAbs_Line:
                p1 = adaptor.Value(u1)
                p2 = adaptor.Value(u2)
                dx = p2.X() - p1.X()
                dy = p2.Y() - p1.Y()
                if abs(dx) < 1e-6 and abs(dy) < 1e-6:
                    exp.Next()
                    continue
                out_list.append({
                    "type": "line",
                    "pts": [[round(p1.X(), 3), round(p1.Y(), 3)], [round(p2.X(), 3), round(p2.Y(), 3)]],
                    "hidden": hidden
                })

            elif ctype == GeomAbs_Circle:
                circ = adaptor.Circle()
                center = circ.Location()
                rad = circ.Radius()
                if rad < 1e-6:
                    exp.Next()
                    continue
                span = abs(u2 - u1)
                if abs(span - 2 * math.pi) < 1e-3:
                    out_list.append({
                        "type": "circle",
                        "center": [round(center.X(), 3), round(center.Y(), 3)],
                        "radius": round(rad, 3),
                        "hidden": hidden
                    })
                else:
                    self._discretize_curve(adaptor, u1, u2, out_list, hidden, segs)

            else:
                self._discretize_curve(adaptor, u1, u2, out_list, hidden, segs)

            exp.Next()

    def _discretize_curve(self, adaptor, u1, u2, out_list, hidden: bool, segments: int):
        pts = []
        for i in range(segments + 1):
            u = u1 + (u2 - u1) * i / segments
            p = adaptor.Value(u)
            pts.append([round(p.X(), 3), round(p.Y(), 3)])

        for i in range(len(pts) - 1):
            dx = abs(pts[i+1][0] - pts[i][0])
            dy = abs(pts[i+1][1] - pts[i][1])
            if dx < 1e-6 and dy < 1e-6:
                continue
            out_list.append({
                "type": "line",
                "pts": [pts[i], pts[i+1]],
                "hidden": hidden
            })

def main():
    parser = argparse.ArgumentParser(description="Generate 2D HLR projections from a 3D STEP file")
    parser.add_argument("--step", "-s", required=True, help="Input STEP file path")
    parser.add_argument("--output-json", "-o", required=True, help="Output JSON path for projected curves")
    args = parser.parse_args()

    try:
        projector = PropellerHLRProjector(args.step)
        projections = projector.project_views()
        Path(args.output_json).write_text(json.dumps(projections, indent=2), encoding="utf-8")
        print(f"Successfully projected views from {args.step} to {args.output_json}")
        for vname, edges in projections.items():
            vis = sum(1 for e in edges if not e.get("hidden"))
            hid = sum(1 for e in edges if e.get("hidden"))
            print(f"  - View '{vname}': {len(edges)} total edges ({vis} visible, {hid} hidden)")
    except Exception as e:
        print(f"Error during HLR projection: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
