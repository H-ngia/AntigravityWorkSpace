"""PPT Master Adapter: bridges HPDS Design Specifications to PPT Master & Native Editable PPTX."""
import json
import math
import os
import shutil
import subprocess
import yaml
from typing import Dict, Any, List, Optional, Tuple
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.chart import XL_CHART_TYPE
from pptx.chart.data import CategoryChartData

PPT_MASTER_DIR = r"C:\Users\PC\.gemini\config\skills\ppt-master"


def _hex_to_rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _norm_hex(hex_str: str) -> str:
    h = str(hex_str).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return f"#{h.upper()}"


def _xml_escape(text: Any) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _json_for_svg_metadata(payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _nice_axis_bounds(max_val: float, ticks: int = 5) -> Tuple[int, int]:
    if max_val <= 0:
        return 10, 2
    raw_step = max_val / max(1, ticks - 1)
    mag = 10 ** int(math.floor(math.log10(raw_step))) if raw_step > 0 else 1
    for m in (1, 2, 5, 10):
        step = max(1, int(math.ceil((raw_step / mag) if mag >= 1 else raw_step)))
        if mag >= 1 and m * mag >= raw_step:
            step = int(m * mag)
            break
    else:
        step = max(1, int(math.ceil(raw_step)))
    y_max = int(math.ceil(max_val / step) * step)
    if y_max <= max_val:
        y_max += step
    return y_max, step


class PPTMasterAdapter:
    """Translates approved HPDS Design Specifications into PPT Master workspace artifacts & native PPTX."""

    def export_ppt_master_design_spec(self, spec: Dict[str, Any], project_dir: str) -> Dict[str, str]:
        os.makedirs(project_dir, exist_ok=True)
        visual = spec["visual_bundle"]
        palette = visual["palette"]
        typo = visual["typography"]
        style = visual["style"]
        align = spec["alignment"]

        spec_yaml_path = os.path.join(project_dir, "hpds_spec.yaml")
        with open(spec_yaml_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(spec, f, allow_unicode=True, sort_keys=False)

        design_md = f"""# Design Specification & Content Outline

- **primary_language**: {spec.get('language', 'vi')}
- **audience**: {spec['analysis']['audience']}
- **communication_intent**: {spec['analysis']['communication_objective']}
- **style_id**: {style['id']} ({style['name']})
- **consistency_mode**: {align['consistency_mode']}
- **canvas**: 16:9 (13.333 in x 7.5 in, 1280x720 px)
- **color_palette**: primary={palette['primary']}, secondary={palette['secondary']}, accent={palette['accent']}, background={palette['background']}
- **typography**: heading={typo['heading_font']}, body={typo['body_font']}, mono={typo['mono_font']}
- **native_editability**: STRICT_NATIVE_EDITABLE_ONLY (No flattened full-slide rasterization)

## IX. Content Outline

### Part 1: Presentation Flow
"""
        for i, s in enumerate(spec.get("slides", []), start=1):
            t_str = s.get("title", "Untitled")
            m_str = s.get("main_message", t_str)
            o_str = s.get("objective", m_str) or m_str
            native_keys: List[str] = []
            if s.get("chart"):
                native_keys.append(f"slide-{i:02d}-chart=yes")
            if s.get("table"):
                native_keys.append(f"slide-{i:02d}-table=yes")
            native_line = f"- **Native-ready**: {', '.join(native_keys)}\n" if native_keys else ""
            design_md += (
                f"\n#### Slide {i:02d} - {t_str}\n\n"
                f"- **Audience move**: Align audience on {t_str}\n"
                f"- **Relationships**: none\n"
                f"{native_line}"
                f"- **Title**: {t_str}\n"
                f"- **Core message**: {m_str}\n"
                f"- **Content**: {o_str}\n"
            )

        md_path = os.path.join(project_dir, "design_spec.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(design_md)

        lock_md = f"""<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## communication
- primary_language: vi-VN
- audience: {spec['analysis']['audience']}
- objective: {spec['analysis']['communication_objective']}
- core_message: {spec['analysis']['topic']}

## mode
- mode: briefing

## visual_style
- visual_style: custom

## colors
- primary: {palette['primary']}
- secondary: {palette['secondary']}
- accent: {palette['accent']}
- background: {palette['background']}
- surface: {palette['surface']}
- text_primary: {palette['text_primary']}
- secondary_text: {palette['text_muted']}
- divider: {palette['grid_line']}

## typography
- font_family: {typo['body_font']}
- title_family: {typo['heading_font']}
- body_family: {typo['body_font']}
- title: {typo['sizes_pt']['h1']}
- subtitle: {typo['sizes_pt']['h2']}
- body: {typo['sizes_pt']['body']}
- caption: {typo['sizes_pt']['footnote']}

## icons
- library: Lucide
- stroke_width: 2

## page_rhythm
- rhythm: adaptive

## pptx_structure
- mode: flat

## forbidden
- Never flatten slides into single raster images
"""
        lock_path = os.path.join(project_dir, "spec_lock.md")
        with open(lock_path, "w", encoding="utf-8") as f:
            f.write(lock_md)

        return {"hpds_spec": spec_yaml_path, "design_spec": md_path, "spec_lock": lock_path}

    def _render_svg_native_chart_group(
        self,
        obj_key: str,
        chart_spec: Dict[str, Any],
        bounds: Tuple[int, int, int, int],
        palette: Dict[str, Any],
        typo: Dict[str, Any],
        font_size: int,
    ) -> str:
        """Emit SVG-first chart marker group + JSON payload + synchronized fallback SVG geometry."""
        x, y, w, h = bounds
        categories = [str(c) for c in chart_spec.get("categories", [])]
        series_dict = chart_spec.get("series", {})
        series_list = [{"name": str(k), "values": [float(v) for v in vals]} for k, vals in series_dict.items()]

        palette_pool = [
            _norm_hex(palette["primary"]),
            _norm_hex(palette["accent"]),
            _norm_hex(palette["secondary"]),
        ]
        colors = [palette_pool[i % len(palette_pool)] for i in range(max(1, len(series_list)))]

        text_color = _norm_hex(palette["text_primary"])
        axis_color = _norm_hex(palette["text_muted"])
        grid_color = _norm_hex(palette["grid_line"])
        surface_fill = _norm_hex(palette["surface"])
        font_family = typo["body_font"]

        all_vals = [v for s in series_list for v in s["values"]]
        y_max, y_step = _nice_axis_bounds(max(all_vals) if all_vals else 10.0)

        px = x + 64
        py = y + 56
        pw = max(120, w - 88)
        ph = max(120, h - 108)

        payload = {
            "name": obj_key,
            "type": "column",
            "grouping": "clustered",
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "plot_area": {"x": px, "y": py, "width": pw, "height": ph},
            "categories": categories,
            "series": series_list,
            "show_legend": True,
            "legend_position": "top",
            "axes": {
                "category": {
                    "kind": "text",
                    "position": "bottom",
                    "visible": True,
                    "label_position": "next_to",
                    "major_gridlines": False,
                    "tick_marks": "none",
                },
                "value": {
                    "kind": "value",
                    "position": "left",
                    "visible": True,
                    "label_position": "next_to",
                    "minimum": 0,
                    "maximum": y_max,
                    "major_unit": y_step,
                    "major_gridlines": True,
                    "tick_marks": "none",
                    "cross_between": "between",
                },
            },
            "style": {
                "colors": colors,
                "font_family": font_family,
                "axis_font_size": font_size,
                "legend_font_size": font_size,
                "text_color": text_color,
                "axis_color": axis_color,
                "grid_color": grid_color,
                "chart_area_fill": surface_fill,
                "plot_area_fill": "none",
            },
        }
        meta_json = _json_for_svg_metadata(payload)

        svg_parts = [
            f'  <g id="{obj_key}" data-pptx-replace-with="chart" data-pptx-bounds="{x} {y} {w} {h}">',
            f'    <metadata type="application/json">{meta_json}</metadata>',
            f'    <g id="{obj_key}-chartArea">',
            f'      <!-- chart-plot-area: object={obj_key} | {px},{py},{px + pw},{py + ph} -->',
            f'      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{surface_fill}"/>',
        ]

        # Legend at top inside panel
        lx = px
        ly = y + 20
        for si, s in enumerate(series_list):
            sc = colors[si]
            svg_parts.append(f'      <rect x="{lx}" y="{ly}" width="14" height="14" fill="{sc}"/>')
            svg_parts.append(
                f'      <text x="{lx + 20}" y="{ly + 12}" font-size="{font_size}" fill="{text_color}">{_xml_escape(s["name"])}</text>'
            )
            lx += max(120, len(s["name"]) * 9 + 44)

        # Horizontal gridlines + Y-axis labels
        tick_val = 0
        grid_idx = 0
        while tick_val <= y_max:
            frac = tick_val / y_max if y_max else 0.0
            gy = round(py + ph - frac * ph, 2)
            svg_parts.append(
                f'      <line id="{obj_key}-grid-{grid_idx}" x1="{px}" y1="{gy}" x2="{px + pw}" y2="{gy}" stroke="{grid_color}" stroke-width="1"/>'
            )
            svg_parts.append(
                f'      <text x="{px - 8}" y="{round(gy + font_size * 0.35, 2)}" font-size="{font_size}" text-anchor="end" fill="{text_color}">{tick_val}</text>'
            )
            tick_val += y_step
            grid_idx += 1

        # Axes lines
        svg_parts.append(
            f'      <line id="{obj_key}-axis-y" x1="{px}" y1="{py}" x2="{px}" y2="{py + ph}" stroke="{axis_color}" stroke-width="1.5"/>'
        )
        svg_parts.append(
            f'      <line id="{obj_key}-axis-x" x1="{px}" y1="{py + ph}" x2="{px + pw}" y2="{py + ph}" stroke="{axis_color}" stroke-width="1.5"/>'
        )

        # Clustered column bars & X-axis labels
        n_cats = max(1, len(categories))
        n_ser = max(1, len(series_list))
        slot_w = pw / n_cats
        group_w = slot_w * 0.62
        bar_w = max(8.0, (group_w - max(0, n_ser - 1) * 4.0) / n_ser)

        for ci, cat in enumerate(categories):
            slot_x0 = px + ci * slot_w
            bars_start_x = slot_x0 + (slot_w - (n_ser * bar_w + max(0, n_ser - 1) * 4.0)) / 2.0
            for si, s in enumerate(series_list):
                val = s["values"][ci] if ci < len(s["values"]) else 0.0
                bh = max(1.0, (val / y_max) * ph) if y_max else 1.0
                bx = round(bars_start_x + si * (bar_w + 4.0), 2)
                by = round(py + ph - bh, 2)
                svg_parts.append(
                    f'      <rect x="{bx}" y="{by}" width="{round(bar_w, 2)}" height="{round(bh, 2)}" fill="{colors[si]}"/>'
                )
            cx = round(slot_x0 + slot_w / 2.0, 2)
            svg_parts.append(
                f'      <text x="{cx}" y="{py + ph + 24}" font-size="{font_size}" text-anchor="middle" fill="{text_color}">{_xml_escape(cat)}</text>'
            )

        svg_parts.extend(["    </g>", "  </g>"])
        return "\n".join(svg_parts)

    def _render_svg_native_table_group(
        self,
        obj_key: str,
        table_spec: Dict[str, Any],
        bounds: Tuple[int, int, int, int],
        palette: Dict[str, Any],
        typo: Dict[str, Any],
        font_size: int,
    ) -> str:
        """Emit SVG-first semantic-table.v2 marker group + JSON payload + synchronized fallback table."""
        x, y, w, h = bounds
        raw_rows = table_spec.get("rows", [])
        if not raw_rows:
            return ""
        headers = [str(c) for c in raw_rows[0]]
        body = [[str(c) for c in r] for r in raw_rows[1:]]
        n_cols = max(1, len(headers))
        n_rows = max(1, len(raw_rows))

        header_fill = _norm_hex(palette["primary"])
        header_text = "#FFFFFF"
        body_fill = _norm_hex(palette["surface"])
        body_text = _norm_hex(palette["text_primary"])
        border_color = _norm_hex(palette["grid_line"])
        font_family = typo["body_font"]

        payload = {
            "schema": "ppt-master.semantic-table.v2",
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "name": obj_key,
            "header_rows": 1,
            "strict_grid": True,
            "columns": [{"text": h_txt, "align": "ctr", "bold": True} for h_txt in headers],
            "rows": [[{"text": c_txt, "align": "l"} for c_txt in r] for r in body],
            "column_widths": [1.0] * n_cols,
            "row_heights": [1.0] * n_rows,
            "style": {
                "font_family": font_family,
                "font_size": font_size,
                "header_fill": header_fill,
                "header_text": header_text,
                "body_fill": body_fill,
                "body_text": body_text,
                "band_row": False,
                "valign": "middle",
                "border_color": border_color,
                "border_width": 1,
            },
        }
        meta_json = _json_for_svg_metadata(payload)

        col_w = w / n_cols
        row_h = h / n_rows
        svg_parts = [
            f'  <g id="{obj_key}" data-pptx-replace-with="table" data-pptx-bounds="{x} {y} {w} {h}">',
            f'    <metadata type="application/json">{meta_json}</metadata>',
            f'    <rect x="{x}" y="{y}" width="{w}" height="{round(row_h, 2)}" fill="{header_fill}" stroke="{border_color}" stroke-width="1"/>',
        ]

        # Header vertical separators + text
        for ci, h_txt in enumerate(headers):
            cx0 = x + ci * col_w
            if ci > 0:
                svg_parts.append(
                    f'    <line x1="{round(cx0, 2)}" y1="{y}" x2="{round(cx0, 2)}" y2="{round(y + row_h, 2)}" stroke="{border_color}" stroke-width="1"/>'
                )
            tx = round(cx0 + col_w / 2.0, 2)
            ty = round(y + row_h / 2.0 + font_size * 0.35, 2)
            svg_parts.append(
                f'    <text x="{tx}" y="{ty}" font-size="{font_size}" font-weight="bold" text-anchor="middle" fill="{header_text}">{_xml_escape(h_txt)}</text>'
            )

        # Body cells
        for ri, row_vals in enumerate(body, start=1):
            ry = round(y + ri * row_h, 2)
            for ci, c_txt in enumerate(row_vals):
                cx0 = round(x + ci * col_w, 2)
                svg_parts.append(
                    f'    <rect x="{cx0}" y="{ry}" width="{round(col_w, 2)}" height="{round(row_h, 2)}" fill="{body_fill}" stroke="{border_color}" stroke-width="1"/>'
                )
                tx = round(cx0 + 10, 2)
                ty = round(ry + row_h / 2.0 + font_size * 0.35, 2)
                svg_parts.append(
                    f'    <text x="{tx}" y="{ty}" font-size="{font_size}" text-anchor="start" fill="{body_text}">{_xml_escape(c_txt)}</text>'
                )

        svg_parts.append("  </g>")
        return "\n".join(svg_parts)

    def generate_semantic_svgs(self, spec: Dict[str, Any], project_dir: str) -> List[str]:
        """Generate PPT Master compatible semantic SVGs with SVG-first native chart/table payloads."""
        svg_dir = os.path.join(project_dir, "svg_output")
        os.makedirs(svg_dir, exist_ok=True)
        visual = spec["visual_bundle"]
        p = visual["palette"]
        typo = visual["typography"]
        created: List[str] = []

        h1_sz = int(typo["sizes_pt"]["h1"])
        h2_sz = int(typo["sizes_pt"]["h2"])
        body_sz = int(typo["sizes_pt"]["body"])
        caption_sz = int(typo["sizes_pt"]["footnote"])

        for idx, slide in enumerate(spec.get("slides", []), start=1):
            title = _xml_escape(slide.get("title", f"Slide {idx}"))
            msg = _xml_escape(slide.get("main_message", ""))
            arch = _xml_escape(slide.get("archetype", "editorial_intro"))
            chart_spec = slide.get("chart")
            table_spec = slide.get("table")
            bullets = slide.get("bullets", [])
            equation = slide.get("equation")
            diagram_nodes = slide.get("diagram_nodes")
            image_path = slide.get("image_path")

            content_blocks: List[str] = []
            if chart_spec or table_spec:
                if chart_spec and table_spec:
                    content_blocks.append(
                        self._render_svg_native_chart_group(
                            f"slide-{idx:02d}-chart", chart_spec, (56, 178, 636, 456), p, typo, body_sz
                        )
                    )
                    content_blocks.append(
                        self._render_svg_native_table_group(
                            f"slide-{idx:02d}-table", table_spec, (716, 178, 508, 300), p, typo, body_sz
                        )
                    )
                elif chart_spec:
                    content_blocks.append(
                        self._render_svg_native_chart_group(
                            f"slide-{idx:02d}-chart", chart_spec, (56, 178, 1168, 456), p, typo, body_sz
                        )
                    )
                elif table_spec:
                    content_blocks.append(
                        self._render_svg_native_table_group(
                            f"slide-{idx:02d}-table", table_spec, (56, 178, 1168, 360), p, typo, body_sz
                        )
                    )
            else:
                card_lines = [
                    '  <g id="main_content_group" data-pptx-bounds="44 176 1192 472">',
                    f'    <rect x="44" y="176" width="1192" height="472" rx="8" fill="{p["surface"]}" stroke="{p["grid_line"]}" stroke-width="1.5"/>',
                ]
                cur_y = 224
                if equation:
                    card_lines.append(
                        f'    <rect x="72" y="{cur_y - 26}" width="1136" height="58" rx="6" fill="{p["background"]}" stroke="{p["accent"]}" stroke-width="1.5"/>'
                    )
                    card_lines.append(
                        f'    <text x="92" y="{cur_y + 10}" font-size="{h2_sz}" font-weight="bold" fill="{p["primary"]}">{_xml_escape(equation)}</text>'
                    )
                    cur_y += 78
                if diagram_nodes:
                    n = max(1, len(diagram_nodes))
                    nw = min(200, int((1120 - (n - 1) * 28) / n))
                    for ni, nlabel in enumerate(diagram_nodes):
                        nx = 72 + ni * (nw + 28)
                        nfill = p["primary"] if ni == 0 else p["background"]
                        tfill = "#FFFFFF" if ni == 0 else p["text_primary"]
                        card_lines.append(
                            f'    <rect x="{nx}" y="{cur_y}" width="{nw}" height="64" rx="6" fill="{nfill}" stroke="{p["accent"]}" stroke-width="1.5"/>'
                        )
                        card_lines.append(
                            f'    <text x="{nx + nw // 2}" y="{cur_y + 38}" font-size="{body_sz}" font-weight="bold" text-anchor="middle" fill="{tfill}">{_xml_escape(nlabel)}</text>'
                        )
                    cur_y += 104
                for b_txt in bullets:
                    card_lines.append(
                        f'    <text x="72" y="{cur_y}" font-size="{body_sz}" fill="{p["text_primary"]}">• {_xml_escape(b_txt)}</text>'
                    )
                    cur_y += 38
                if image_path and os.path.exists(image_path):
                    images_dir = os.path.join(project_dir, "images")
                    os.makedirs(images_dir, exist_ok=True)
                    img_name = f"slide_{idx:02d}_{os.path.basename(image_path)}"
                    dst_img = os.path.join(images_dir, img_name)
                    if os.path.abspath(image_path) != os.path.abspath(dst_img):
                        shutil.copy2(image_path, dst_img)
                    if bullets or equation or diagram_nodes:
                        ix, iy, iw, ih = 656, 200, 548, 320
                    else:
                        ix, iy, iw, ih = 310, 200, 660, 380
                    card_lines.append(
                        f'    <image id="slide-{idx:02d}-image" href="../images/{_xml_escape(img_name)}" x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid meet"/>'
                    )
                card_lines.append("  </g>")
                content_blocks.append("\n".join(card_lines))

            blocks_joined = "\n".join(content_blocks)
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" lang="vi-VN" font-family="{typo['body_font']}" viewBox="0 0 1280 720" width="1280" height="720" data-pptx-page-role="content">
  <rect id="bg_canvas" x="0" y="0" width="1280" height="720" fill="{p['background']}" data-pptx-role="background"/>
  <g id="decoration_frame" data-pptx-role="decoration" data-pptx-bounds="44 38 1192 74">
    <rect x="44" y="38" width="12" height="58" fill="{p['accent']}"/>
    <line x1="44" y1="112" x2="1236" y2="112" stroke="{p['grid_line']}" stroke-width="2"/>
  </g>
  <g id="header_group" data-pptx-bounds="72 44 1140 112">
    <text x="72" y="76" font-size="{h1_sz}" font-weight="bold" fill="{p['primary']}">{title}</text>
    <text x="72" y="148" font-size="{h2_sz}" fill="{p['secondary']}">{msg}</text>
  </g>
{blocks_joined}
  <g id="footer_group" data-pptx-bounds="72 674 1140 28">
    <text x="72" y="694" font-size="{caption_sz}" fill="{p['text_muted']}">HPDS Archetype: {arch} | Slide {idx}</text>
  </g>
</svg>
'''
            fpath = os.path.join(svg_dir, f"slide_{idx:02d}.svg")
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(svg)
            created.append(fpath)
        return created

    def compile_via_ppt_master(
        self,
        project_dir: str,
        output_pptx: Optional[str] = None,
        native_charts_and_tables: bool = True,
    ) -> Dict[str, Any]:
        """Run stamp_native_fallbacks -> svg_quality_checker -> upstream svg_to_pptx.py."""
        svg_dir = os.path.join(project_dir, "svg_output")
        stamp_rc = 0
        stamp_stdout = ""
        stamp_stderr = ""
        if native_charts_and_tables:
            stamp_script = os.path.join(PPT_MASTER_DIR, "scripts", "stamp_native_fallbacks.py")
            stamp_res = subprocess.run(
                ["python", stamp_script, svg_dir, "--write"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            stamp_rc = stamp_res.returncode
            stamp_stdout = stamp_res.stdout
            stamp_stderr = stamp_res.stderr

        qc_script = os.path.join(PPT_MASTER_DIR, "scripts", "svg_quality_checker.py")
        qc_res = subprocess.run(
            ["python", qc_script, project_dir, "--canonical-authoring", "--stage", "final", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        svg_to_pptx = os.path.join(PPT_MASTER_DIR, "scripts", "svg_to_pptx.py")
        cmd = ["python", svg_to_pptx, project_dir]
        if native_charts_and_tables:
            cmd.append("--native-charts-and-tables")
        if output_pptx:
            cmd.extend(["-o", output_pptx])
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        return {
            "stamp_returncode": stamp_rc,
            "stamp_stdout": stamp_stdout,
            "stamp_stderr": stamp_stderr,
            "qc_returncode": qc_res.returncode,
            "qc_stdout": qc_res.stdout,
            "qc_stderr": qc_res.stderr,
            "returncode": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr,
        }

    def _add_editable_texture_group(self, slide, palette: Dict[str, Any], texture: Dict[str, Any]) -> None:
        """Create decorative textures as a real PowerPoint GroupShape of native vector shapes."""
        grp = slide.shapes.add_group_shape()
        c_accent = _hex_to_rgb(palette["accent"])
        c_primary = _hex_to_rgb(palette["primary"])
        c_grid = _hex_to_rgb(palette["grid_line"])

        # Top-left accent bar
        bar = grp.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(0.42), Inches(0.12), Inches(0.55))
        bar.fill.solid()
        bar.fill.fore_color.rgb = c_accent
        bar.line.fill.background()

        # Header divider strip (thin editable rectangle vector rule)
        rule = grp.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(1.12), Inches(12.43), Inches(0.025))
        rule.fill.solid()
        rule.fill.fore_color.rgb = c_grid
        rule.line.fill.background()

        # Texture-specific editable vector elements
        elem_kinds = {e.get("kind") for e in texture.get("elements", [])}
        if "grid_lines" in elem_kinds or "corner_crosshairs" in elem_kinds:
            for x_val in (0.45, 12.88):
                tick = grp.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x_val - 0.08), Inches(7.15), Inches(0.16), Inches(0.02))
                tick.fill.solid()
                tick.fill.fore_color.rgb = c_primary
                tick.line.fill.background()
        elif "dot_lattice" in elem_kinds:
            for r in range(2):
                for c in range(4):
                    dot = grp.shapes.add_shape(
                        MSO_SHAPE.OVAL,
                        Inches(11.9 + c * 0.2),
                        Inches(0.42 + r * 0.2),
                        Inches(0.08),
                        Inches(0.08),
                    )
                    dot.fill.solid()
                    dot.fill.fore_color.rgb = c_grid
                    dot.line.fill.background()
        else:
            badge = grp.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(12.1), Inches(0.44), Inches(0.75), Inches(0.12))
            badge.fill.solid()
            badge.fill.fore_color.rgb = c_accent
            badge.line.fill.background()

    def build_native_editable_pptx(self, spec: Dict[str, Any], output_pptx: str) -> str:
        """Build a 100% native editable PPTX directly using python-pptx primitives."""
        os.makedirs(os.path.dirname(os.path.abspath(output_pptx)), exist_ok=True)
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank_layout = prs.slide_layouts[6]

        visual = spec["visual_bundle"]
        palette = visual["palette"]
        typo = visual["typography"]
        texture = visual["texture"]

        c_bg = _hex_to_rgb(palette["background"])
        c_surface = _hex_to_rgb(palette["surface"])
        c_primary = _hex_to_rgb(palette["primary"])
        c_secondary = _hex_to_rgb(palette["secondary"])
        c_accent = _hex_to_rgb(palette["accent"])
        c_text = _hex_to_rgb(palette["text_primary"])
        c_muted = _hex_to_rgb(palette["text_muted"])

        for idx, s in enumerate(spec.get("slides", []), start=1):
            slide = prs.slides.add_slide(blank_layout)
            bg_fill = slide.background.fill
            bg_fill.solid()
            bg_fill.fore_color.rgb = c_bg

            # 1. Editable Grouped Vector Decorative Texture
            self._add_editable_texture_group(slide, palette, texture)

            # 2. Native Editable Title Textbox
            tb_title = slide.shapes.add_textbox(Inches(0.72), Inches(0.38), Inches(11.0), Inches(0.65))
            tf_t = tb_title.text_frame
            tf_t.word_wrap = True
            p_t = tf_t.paragraphs[0]
            r_t = p_t.add_run()
            r_t.text = s.get("title", f"Slide {idx}")
            r_t.font.name = typo["heading_font"]
            r_t.font.size = Pt(typo["sizes_pt"]["h1"])
            r_t.font.bold = True
            r_t.font.color.rgb = c_primary

            # 3. Native Editable Subtitle / Message Textbox
            if s.get("main_message"):
                tb_msg = slide.shapes.add_textbox(Inches(0.72), Inches(1.25), Inches(11.9), Inches(0.65))
                tf_m = tb_msg.text_frame
                tf_m.word_wrap = True
                p_m = tf_m.paragraphs[0]
                r_m = p_m.add_run()
                r_m.text = s["main_message"]
                r_m.font.name = typo["body_font"]
                r_m.font.size = Pt(typo["sizes_pt"]["h2"])
                r_m.font.color.rgb = c_secondary

            # 4. Archetype-Driven Native Content Composition
            top_y = Inches(2.05)
            bullets = s.get("bullets", [])
            chart_spec = s.get("chart")
            table_spec = s.get("table")
            diagram_nodes = s.get("diagram_nodes")
            image_path = s.get("image_path")
            equation_text = s.get("equation")

            if equation_text:
                eq_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.72), top_y, Inches(11.9), Inches(1.05))
                eq_box.fill.solid()
                eq_box.fill.fore_color.rgb = c_surface
                eq_box.line.color.rgb = c_accent
                eq_box.line.width = Pt(1.5)
                tf_eq = eq_box.text_frame
                tf_eq.word_wrap = True
                p_eq = tf_eq.paragraphs[0]
                r_eq = p_eq.add_run()
                r_eq.text = equation_text
                r_eq.font.name = typo["math_font"]
                r_eq.font.size = Pt(18)
                r_eq.font.bold = True
                r_eq.font.color.rgb = c_primary
                top_y = Inches(3.25)

            if diagram_nodes:
                n = len(diagram_nodes)
                node_w = min(2.4, 11.0 / max(1, n) - 0.35)
                for ni, node_label in enumerate(diagram_nodes):
                    nx = Inches(0.72 + ni * (node_w + 0.4))
                    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, nx, top_y, Inches(node_w), Inches(1.1))
                    shp.fill.solid()
                    shp.fill.fore_color.rgb = c_primary if ni == 0 else c_surface
                    shp.line.color.rgb = c_accent
                    tf_n = shp.text_frame
                    tf_n.word_wrap = True
                    rn = tf_n.paragraphs[0].add_run()
                    rn.text = node_label
                    rn.font.name = typo["body_font"]
                    rn.font.size = Pt(13)
                    rn.font.bold = True
                    rn.font.color.rgb = RGBColor(255, 255, 255) if ni == 0 else c_text
                    if ni < n - 1:
                        conn = slide.shapes.add_connector(
                            MSO_CONNECTOR.STRAIGHT,
                            nx + Inches(node_w),
                            top_y + Inches(0.55),
                            nx + Inches(node_w + 0.4),
                            top_y + Inches(0.55),
                        )
                        conn.line.color.rgb = c_accent
                        conn.line.width = Pt(2.0)
                top_y = Inches(3.45)

            if chart_spec:
                cdata = CategoryChartData()
                cdata.categories = chart_spec["categories"]
                for sname, vals in chart_spec["series"].items():
                    cdata.add_series(sname, vals)
                c_w = Inches(6.2) if (bullets or table_spec or image_path) else Inches(11.8)
                slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.72), top_y, c_w, Inches(3.7), cdata)

            if table_spec:
                rows_data = table_spec["rows"]
                cols_cnt = len(rows_data[0])
                tbl_x = Inches(7.15) if chart_spec else Inches(0.72)
                tbl_w = Inches(5.5) if chart_spec else Inches(11.9)
                tbl_shape = slide.shapes.add_table(len(rows_data), cols_cnt, tbl_x, top_y, tbl_w, Inches(0.45 * len(rows_data)))
                tbl = tbl_shape.table
                for ri, row_vals in enumerate(rows_data):
                    for ci, cell_val in enumerate(row_vals):
                        cell = tbl.cell(ri, ci)
                        cell.text = str(cell_val)
                        for p_cell in cell.text_frame.paragraphs:
                            for r_cell in p_cell.runs:
                                r_cell.font.name = typo["body_font"]
                                r_cell.font.size = Pt(11)
                                if ri == 0:
                                    r_cell.font.bold = True
                                    r_cell.font.color.rgb = RGBColor(255, 255, 255)
                                else:
                                    r_cell.font.color.rgb = c_text
                        if ri == 0:
                            cell.fill.solid()
                            cell.fill.fore_color.rgb = c_primary

            if image_path and os.path.exists(image_path):
                img_x = Inches(6.9) if bullets else Inches(0.72)
                slide.shapes.add_picture(image_path, img_x, top_y, width=Inches(5.6))

            if bullets and not (chart_spec and table_spec):
                b_x = Inches(7.15) if chart_spec else Inches(0.72)
                b_w = Inches(5.5) if (chart_spec or image_path) else Inches(11.9)
                tb_b = slide.shapes.add_textbox(b_x, top_y, b_w, Inches(3.6))
                tf_b = tb_b.text_frame
                tf_b.word_wrap = True
                for bi, b_txt in enumerate(bullets):
                    pb = tf_b.paragraphs[0] if bi == 0 else tf_b.add_paragraph()
                    pb.space_after = Pt(8)
                    rb = pb.add_run()
                    rb.text = f"• {b_txt}"
                    rb.font.name = typo["body_font"]
                    rb.font.size = Pt(typo["sizes_pt"]["body"])
                    rb.font.color.rgb = c_text

            # 5. Native Footer Caption / Traceability
            tb_foot = slide.shapes.add_textbox(Inches(0.72), Inches(7.05), Inches(11.9), Inches(0.32))
            rf = tb_foot.text_frame.paragraphs[0].add_run()
            rf.text = f"{visual['style']['name']} | Mode: {spec['alignment']['consistency_mode']} | Archetype: {s.get('archetype', '')} | Slide {idx}"
            rf.font.name = typo["mono_font"]
            rf.font.size = Pt(typo["sizes_pt"]["footnote"])
            rf.font.color.rgb = c_muted

        prs.save(output_pptx)
        return os.path.abspath(output_pptx)
