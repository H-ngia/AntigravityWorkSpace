"""Strict Native Editability Validator for PPTX files using python-pptx and OpenXML inspection."""
import os
import sys
import json
import zipfile
from typing import Dict, Any, List
from lxml import etree
from pptx import Presentation

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
}


def inspect_pptx_editability(pptx_path: str) -> Dict[str, Any]:
    """Audit every slide for native text, shapes, grouped decorations, charts, tables, and flattened-slide traps."""
    if not os.path.exists(pptx_path):
        raise FileNotFoundError(pptx_path)

    prs = Presentation(pptx_path)
    slide_w = float(prs.slide_width)
    slide_h = float(prs.slide_height)
    slide_area = max(1.0, slide_w * slide_h)

    slide_reports: List[Dict[str, Any]] = []
    failures: List[str] = []

    with zipfile.ZipFile(pptx_path, "r") as zf:
        slide_xml_names = sorted(
            [n for n in zf.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")],
            key=lambda x: int(os.path.splitext(os.path.basename(x))[0].replace("slide", "")),
        )

        for idx, xml_name in enumerate(slide_xml_names, start=1):
            root = etree.fromstring(zf.read(xml_name))
            text_nodes = root.xpath(".//p:sp//a:t[normalize-space(text())!='']", namespaces=NS)
            sp_count = len(root.xpath(".//p:sp", namespaces=NS))
            grp_count = len(root.xpath(".//p:grpSp", namespaces=NS))
            cxn_count = len(root.xpath(".//p:cxnSp", namespaces=NS))
            tbl_count = len(root.xpath(".//a:tbl", namespaces=NS))
            chart_count = len(root.xpath(".//p:graphicFrame//a:graphicData[contains(@uri,'chart')]", namespaces=NS))
            pic_count = len(root.xpath(".//p:pic", namespaces=NS))

            # Detect full-slide single-image flattening via python-pptx geometry
            s_obj = prs.slides[idx - 1]
            full_bleed_pics = 0
            for shp in s_obj.shapes:
                if shp.shape_type == 13:  # PICTURE
                    area_ratio = (float(shp.width) * float(shp.height)) / slide_area
                    if area_ratio >= 0.85:
                        full_bleed_pics += 1

            is_flattened = (len(text_nodes) == 0 and pic_count >= 1) or (full_bleed_pics >= 1 and len(text_nodes) == 0)
            if is_flattened:
                failures.append(f"Slide {idx}: Flattened one-slide-one-image pattern detected (0 editable text runs).")
            elif len(text_nodes) == 0:
                failures.append(f"Slide {idx}: Zero editable native text objects found.")

            slide_reports.append({
                "slide": idx,
                "editable_text_runs": len(text_nodes),
                "native_shapes": sp_count,
                "grouped_vector_textures": grp_count,
                "connectors": cxn_count,
                "native_tables": tbl_count,
                "native_charts": chart_count,
                "independent_pictures": pic_count,
                "full_bleed_pictures": full_bleed_pics,
                "is_flattened": is_flattened,
            })

    return {
        "file": os.path.abspath(pptx_path),
        "slide_count": len(slide_reports),
        "verdict": "PASS" if len(failures) == 0 else "FAIL",
        "failures": failures,
        "slides": slide_reports,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python editability_validator.py <path_to_pptx>")
        sys.exit(2)
    report = inspect_pptx_editability(sys.argv[1])
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\nVERDICT: {report['verdict']} ({report['slide_count']} slides checked, failures={len(report['failures'])})")
    sys.exit(0 if report["verdict"] == "PASS" else 1)
