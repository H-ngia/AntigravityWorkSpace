#!/usr/bin/env python3
"""
Propeller Technical Drawing Builder
Assembles 2D projections, drawing profile settings, tables, title block,
and annotations into a production-grade DXF drawing via ezdxf.
"""

import sys
import json
import argparse
from pathlib import Path
import ezdxf
from ezdxf import units

class PropellerDrawingBuilder:
    def __init__(self, profile_data: dict):
        self.profile = profile_data
        self.doc = ezdxf.new("R2010", setup=True)
        self.doc.header["$INSUNITS"] = self.profile.get("insunits_code", units.MM)
        self.doc.header["$MEASUREMENT"] = 1  # Metric
        self.msp = self.doc.modelspace()
        self._setup_layers()
        self._setup_dimstyles()

    def _setup_layers(self):
        for lay in self.profile.get("layers", []):
            name = lay["name"]
            if name in self.doc.layers:
                continue
            color = lay.get("color", 7)
            ltype = lay.get("linetype", "CONTINUOUS")
            weight = lay.get("lineweight", 25)
            self.doc.layers.add(name, color=color, linetype=ltype, lineweight=weight)

    def _setup_dimstyles(self):
        ds_cfg = self.profile.get("dimension_style", {})
        ds_name = ds_cfg.get("name", "PROPCON_METRIC")
        if ds_name not in self.doc.dimstyles:
            ds = self.doc.dimstyles.new(ds_name)
            ds.dxf.dimtxt = ds_cfg.get("text_height", 2.5)
            ds.dxf.dimasz = ds_cfg.get("arrow_size", 2.5)
            ds.dxf.dimexe = ds_cfg.get("extension_line_extension", 1.25)
            ds.dxf.dimexo = ds_cfg.get("extension_line_offset", 0.625)
            ds.dxf.dimclrd = 3
            ds.dxf.dimclre = 3
            ds.dxf.dimclrt = 7

    def draw_sheet_border(self):
        sheet = self.profile.get("sheet", {})
        W = sheet.get("width_mm", 594.0)
        H = sheet.get("height_mm", 420.0)
        m = sheet.get("margins", {"left_mm": 20.0, "top_mm": 10.0, "right_mm": 10.0, "bottom_mm": 10.0})

        # Outer sheet edge (thin)
        self.msp.add_lwpolyline(
            [(0, 0), (W, 0), (W, H), (0, H), (0, 0)],
            dxfattribs={"layer": "ANNOTATIONS"}
        )

        # Inner drawing frame (thick border)
        x0 = m["left_mm"]
        y0 = m["bottom_mm"]
        x1 = W - m["right_mm"]
        y1 = H - m["top_mm"]

        self.msp.add_lwpolyline(
            [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)],
            dxfattribs={"layer": "TITLEBLOCK"}
        )
        self.inner_frame = (x0, y0, x1, y1)

    def draw_title_block(self, drawing_info: dict = None):
        x0, y0, x1, y1 = self.inner_frame
        tb_cfg = self.profile.get("title_block", {})
        tb_w = tb_cfg.get("width_mm", 180.0)
        tb_h = tb_cfg.get("height_mm", 45.0)

        bx0 = x1 - tb_w
        by0 = y0
        bx1 = x1
        by1 = y0 + tb_h

        # Outer box
        self.msp.add_lwpolyline(
            [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1), (bx0, by0)],
            dxfattribs={"layer": "TITLEBLOCK"}
        )

        # Internal grid lines
        self.msp.add_line((bx0, by0 + 15), (bx1, by0 + 15), dxfattribs={"layer": "TITLEBLOCK"})
        self.msp.add_line((bx0, by0 + 30), (bx1, by0 + 30), dxfattribs={"layer": "TITLEBLOCK"})
        self.msp.add_line((bx0 + 110, by0), (bx0 + 110, by1), dxfattribs={"layer": "TITLEBLOCK"})

        info = drawing_info or {}
        p_name = info.get("ship_name", "TÀU VẬN TẢI THỦY NỘI ĐỊA")
        d_name = info.get("drawing_name", "CHÂN VỊT (PROPELLER)")
        scale = info.get("scale", "1:2.5")
        mass = info.get("mass", "204 kg")

        self.msp.add_text(f"CÔNG TRÌNH: {p_name}", dxfattribs={"layer": "ANNOTATIONS", "height": 3.0}).set_placement((bx0 + 5, by1 - 8))
        self.msp.add_text(f"BẢN VẼ: {d_name}", dxfattribs={"layer": "ANNOTATIONS", "height": 4.0}).set_placement((bx0 + 5, by1 - 22))
        self.msp.add_text(f"TỈ LỆ: {scale}   TRỌNG LƯỢNG: {mass}", dxfattribs={"layer": "ANNOTATIONS", "height": 2.5}).set_placement((bx0 + 5, by0 + 5))
        self.msp.add_text("PROPCON CAD AUTOMATION", dxfattribs={"layer": "ANNOTATIONS", "height": 3.0}).set_placement((bx0 + 115, by0 + 5))

    def draw_principal_parameters_table(self, params: dict = None):
        x0, y0, x1, y1 = self.inner_frame
        tx = x1 - 180.0
        ty = y1 - 20.0
        row_h = 6.0
        col_w = 90.0

        default_params = [
            ("Chiều dài thiết kế Ltk", "44.0 m"),
            ("Chiều rộng thiết kế Bk", "10.0 m"),
            ("Chiều chìm thiết kế d", "3.0 m"),
            ("Kiểu máy chính", "YANMAR-LX"),
            ("Công suất máy Ne", "730 CV"),
            ("Vận tốc tàu v", "14.5 km/h"),
            ("Đường kính chân vịt D", "1.35 m"),
            ("Tỷ số bước H/D", "0.55"),
            ("Bước hình học H", "0.7425 m"),
            ("Số cánh Z", "4"),
            ("Tỷ số mặt đĩa theta", "0.45"),
            ("Vòng quay máy nm", "2200 vg/ph"),
            ("Vòng quay chân vịt ncv", "616.2 vg/ph"),
            ("Tỷ số truyền i", "3.57"),
            ("Khối lượng chân vịt", "204 kg")
        ]

        p_list = params.get("items", default_params) if params else default_params

        # Table title
        self.msp.add_text("THÔNG SỐ CHỦ YẾU", dxfattribs={"layer": "ANNOTATIONS", "height": 3.2}).set_placement((tx + 40, ty + 4))

        curr_y = ty
        for label, val in p_list:
            self.msp.add_lwpolyline([(tx, curr_y), (tx + 180, curr_y), (tx + 180, curr_y - row_h), (tx, curr_y - row_h), (tx, curr_y)], dxfattribs={"layer": "ANNOTATIONS"})
            self.msp.add_line((tx + 120, curr_y), (tx + 120, curr_y - row_h), dxfattribs={"layer": "ANNOTATIONS"})
            self.msp.add_text(label, dxfattribs={"layer": "ANNOTATIONS", "height": 2.2}).set_placement((tx + 2, curr_y - 4.5))
            self.msp.add_text(str(val), dxfattribs={"layer": "ANNOTATIONS", "height": 2.2}).set_placement((tx + 124, curr_y - 4.5))
            curr_y -= row_h

    def draw_casting_pitch_triangle(self, Rm_mm: float = 735.0, pitch_mm: float = 742.5, scale: float = 0.04):
        """
        Draws Tam Giac Duc (Casting Pitch Triangle)
        Scale 1:25 -> factor 0.04
        """
        x0, y0, x1, y1 = self.inner_frame
        cx = x1 - 180.0
        cy = y0 + 60.0

        import math
        theta_rad = math.radians(60.0)  # typical 60 deg sector
        L_base = (2.0 * math.pi * Rm_mm * (60.0 / 360.0)) * scale
        H_rise = (pitch_mm * (60.0 / 360.0)) * scale

        self.msp.add_text(f"TAM GIÁC ĐÚC (TL 1/25)", dxfattribs={"layer": "ANNOTATIONS", "height": 2.8}).set_placement((cx, cy + H_rise + 8))
        self.msp.add_text(f"Xây dựng tại Rm = {Rm_mm:.0f} mm", dxfattribs={"layer": "ANNOTATIONS", "height": 2.0}).set_placement((cx, cy + H_rise + 3))

        # Triangle: base (cx, cy) to (cx + L_base, cy), rise to (cx + L_base, cy + H_rise)
        self.msp.add_lwpolyline(
            [(cx, cy), (cx + L_base, cy), (cx + L_base, cy + H_rise), (cx, cy)],
            dxfattribs={"layer": "VISIBLE"}
        )

    def draw_projections(self, projections: dict, offset_x: float = 120.0, offset_y: float = 220.0, scale_factor: float = 0.4):
        """
        Draws HLR projected curves onto modelspace with proper scale and offset.
        Scale 1:2.5 -> scale_factor = 0.4
        """
        # 1. Front view
        front_edges = projections.get("front", [])
        for edge in front_edges:
            etype = edge.get("type")
            hidden = edge.get("hidden", False)
            lay = "HIDDEN" if hidden else "VISIBLE"
            if etype == "line":
                p1, p2 = edge["pts"]
                sp = (offset_x + p1[0] * scale_factor, offset_y + p1[1] * scale_factor)
                ep = (offset_x + p2[0] * scale_factor, offset_y + p2[1] * scale_factor)
                self.msp.add_line(sp, ep, dxfattribs={"layer": lay})
            elif etype == "circle":
                c = edge["center"]
                r = edge["radius"] * scale_factor
                cp = (offset_x + c[0] * scale_factor, offset_y + c[1] * scale_factor)
                self.msp.add_circle(cp, r, dxfattribs={"layer": lay})

        # Add center crosshairs on front view
        self.msp.add_line((offset_x - 120, offset_y), (offset_x + 120, offset_y), dxfattribs={"layer": "CENTER"})
        self.msp.add_line((offset_x, offset_y - 120), (offset_x, offset_y + 120), dxfattribs={"layer": "CENTER"})

    def save(self, output_path: str):
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        self.doc.saveas(str(p))
        print(f"Successfully saved propeller drawing DXF: {p}")

def main():
    parser = argparse.ArgumentParser(description="Build propeller 2D engineering drawing DXF")
    parser.add_argument("--profile", "-p", required=True, help="Profile JSON path")
    parser.add_argument("--projections", "-j", help="Projected curves JSON path")
    parser.add_argument("--output", "-o", required=True, help="Output DXF path")
    args = parser.parse_args()

    prof_data = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    builder = PropellerDrawingBuilder(prof_data)
    builder.draw_sheet_border()
    builder.draw_title_block()
    builder.draw_principal_parameters_table()
    builder.draw_casting_pitch_triangle()

    if args.projections and Path(args.projections).is_file():
        proj_data = json.loads(Path(args.projections).read_text(encoding="utf-8"))
        builder.draw_projections(proj_data)

    builder.save(args.output)

if __name__ == "__main__":
    main()
