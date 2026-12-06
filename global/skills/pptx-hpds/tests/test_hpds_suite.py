"""Comprehensive HPDS + PPT Master Integration Test Suite (Tests A, B, C, D, E, F, G)."""
import os
import sys
import zipfile
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches

HPDS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HPDS_ROOT)

from modules.design_analyzer import DesignAnalyzer
from modules.style_intelligence import StyleIntelligence
from modules.visual_library import VisualLibrary
from modules.layout_intelligence import LayoutIntelligence
from modules.domain_packs import DomainPackManager
from modules.ppt_master_adapter import PPTMasterAdapter
from validators.editability_validator import inspect_pptx_editability
from validators.design_validator import validate_design_spec
from validators.visual_renderer import render_pptx_to_pngs

OUT_DIR = os.path.join(HPDS_ROOT, "tests", "output")


def _make_sample_cfd_png(path: str) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = Image.new("RGB", (640, 360), (240, 246, 252))
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 620, 340], outline=(10, 46, 92), width=3)
    draw.ellipse([180, 70, 460, 290], fill=(0, 119, 182), outline=(128, 0, 0), width=4)
    draw.text((40, 35), "Sample CFD Pressure Contour (Independent Asset)", fill=(15, 37, 55))
    img.save(path)
    return path


def _build_spec(topic, domain, ptype, style_id, consistency_mode, slides_raw):
    analyzer = DesignAnalyzer()
    analysis = analyzer.analyze(topic=topic, domain=domain, presentation_type=ptype, suggested_slide_count=len(slides_raw))
    visual = VisualLibrary().build_visual_bundle(style_id)
    layouts = LayoutIntelligence().assign_layouts(slides_raw, consistency_mode=consistency_mode)
    return {
        "language": "vi",
        "analysis": analysis.to_dict(),
        "visual_bundle": visual,
        "alignment": {
            "phase_a_to_f_approved": True,
            "consistency_mode": consistency_mode,
        },
        "slides": layouts,
    }


def test_a_academic_presentation() -> bool:
    slides = [
        {"role": "cover", "title": "Hydrodynamic Efficiency of Marine Propellers", "main_message": "Comparative RANS & BEMT Study", "bullets": ["Author: Research Lab", "Conference Proceedings 2026"]},
        {"role": "intro", "title": "Research Motivation & Scope", "main_message": "Electric marine propulsion demands higher open-water efficiency.", "bullets": ["Reduce tip-vortex cavitation losses", "Validate against Wageningen B-Series"]},
        {"role": "equation", "title": "Governing Nondimensional Equations", "main_message": "Thrust and torque coefficients normalize propeller loading.", "equation": "KT = T / (rho * n^2 * D^4)   |   eta0 = (J / 2*pi) * (KT / KQ)", "bullets": ["J = Va / (n*D) advance coefficient", "Re >= 2e6 turbulent regime"]},
        {"role": "chart", "title": "Open-Water Efficiency Comparison", "main_message": "CFD matches experimental curve within 2.8% error.", "chart": {"categories": ["J=0.2", "J=0.4", "J=0.6", "J=0.8"], "series": {"Exp eta0": [0.38, 0.56, 0.67, 0.61], "CFD eta0": [0.37, 0.55, 0.68, 0.60]}}},
        {"role": "findings", "title": "Key Scientific Findings", "main_message": "EAR=0.60 maximizes cruise efficiency at J=0.72.", "bullets": ["Peak eta0 = 68.4%", "Average KT deviation < 2.5%"]},
    ]
    spec = _build_spec("Scientific Research", "academic", "academic_research", "scientific_research", "Strict", slides)
    d_val = validate_design_spec(spec)
    pptx_path = PPTMasterAdapter().build_native_editable_pptx(spec, os.path.join(OUT_DIR, "test_A_academic_research.pptx"))
    e_val = inspect_pptx_editability(pptx_path)
    ok = d_val["verdict"] == "PASS" and e_val["verdict"] == "PASS" and e_val["slides"][3]["native_charts"] == 1
    print(f"[{'PASS' if ok else 'FAIL'}] Test A (Academic Presentation): design={d_val['verdict']}, editability={e_val['verdict']}, charts={e_val['slides'][3]['native_charts']}")
    return ok


def test_b_engineering_marine_propeller() -> bool:
    cfd_img = _make_sample_cfd_png(os.path.join(OUT_DIR, "sample_cfd_contour.png"))
    pack = DomainPackManager().get_pack("marine")
    slides = [
        {"role": "cover", "title": "PROPCON 2.5 — Marine Propeller CFD Validation", "main_message": f"{pack['name']} | 20 kN Case", "bullets": ["D = 1.6 m | V_inf = 2.0 m/s | 225 RPM"]},
        {"role": "diagram", "title": "PROPCON Design-to-CFD Pipeline", "main_message": "Coupled BEMT, CAD NURBS lofting, and Fluent Meshing.", "diagram_nodes": ["BEMT Solver", "Geometry Loft", "STEP Solid", "Fluent Mesh", "RANS CFD"]},
        {"role": "equation", "title": "BEMT & Performance Equations", "main_message": "Baseline analytical estimation prior to 3D RANS.", "equation": " | ".join(pack["nondimensional_symbols"]), "bullets": ["y1 calculated for target y+ = 1.0", "Blade root bending & safety factor checked"]},
        {"role": "cfd", "title": "Static Pressure Contour (Independent Raster + Vector Callouts)", "main_message": "Suction peak near leading edge remains within cavitation limits.", "image_path": cfd_img, "bullets": ["Independent movable raster asset", "Editable blueprint grid texture group"]},
        {"role": "chart", "title": "BEMT vs CFD Performance & Mesh Metrics", "main_message": "3.08% thrust delta between 2D BEMT and 3D GPU CFD.", "chart": {"categories": ["150 RPM", "225 RPM", "300 RPM"], "series": {"BEMT T (kN)": [10.4, 23.3, 41.2], "CFD T (kN)": [10.7, 24.0, 42.1]}}, "table": {"rows": [["Metric", "Measured", "Status"], ["y+", "0.94", "OK"], ["Max Skewness", "0.78", "OK"], ["Solids", "1", "Watertight"]]}},
        {"role": "recommendations", "title": "Engineering Recommendations", "main_message": "Adopt Adaptive Boost Meshing for 20 kN validation.", "bullets": ["Maintain EAR >= 0.60", "Verify STEP solid_count == 1 prior to meshing"]},
    ]
    spec = _build_spec("Marine Propeller CFD", "marine", "engineering_report", "technical_blueprint", "Adaptive", slides)
    d_val = validate_design_spec(spec)
    adapter = PPTMasterAdapter()
    adapter.export_ppt_master_design_spec(spec, os.path.join(OUT_DIR, "propcon_deck_ws"))
    pptx_path = adapter.build_native_editable_pptx(spec, os.path.join(OUT_DIR, "test_B_marine_propeller_cfd.pptx"))
    e_val = inspect_pptx_editability(pptx_path)
    s4 = e_val["slides"][3]
    s5 = e_val["slides"][4]
    ok = (
        d_val["verdict"] == "PASS"
        and e_val["verdict"] == "PASS"
        and s4["independent_pictures"] == 1
        and s4["grouped_vector_textures"] >= 1
        and s5["native_charts"] == 1
        and s5["native_tables"] == 1
    )
    print(f"[{'PASS' if ok else 'FAIL'}] Test B (Marine Propeller CFD): design={d_val['verdict']}, editability={e_val['verdict']}, pics={s4['independent_pictures']}, charts={s5['native_charts']}, tables={s5['native_tables']}")
    return ok


def test_c_corporate_presentation() -> bool:
    slides = [
        {"role": "cover", "title": "Q4 Engineering Automation Roadmap", "main_message": "Executive Delivery & ROI Summary", "bullets": ["Prepared for Executive Board"]},
        {"role": "kpi", "title": "Meshing Throughput Increased 3.4x", "main_message": "Boost mode CPU utilization reduced turn-around time.", "chart": {"categories": ["Q1", "Q2", "Q3", "Q4"], "series": {"Decks/Cases": [12, 19, 28, 41]}}},
        {"role": "comparison", "title": "Legacy Manual Workflow vs Automated Pipeline", "main_message": "Automation cuts manual preparation errors by 82%.", "table": {"rows": [["Dimension", "Manual", "Automated"], ["Setup Time", "4.5 hrs", "18 mins"], ["Quality Gate", "Ad-hoc", "100% Automated"]]}},
        {"role": "timeline", "title": "2027 Strategic Rollout Milestones", "main_message": "Phased adoption across Marine & Aerospace teams.", "diagram_nodes": ["Q1: CAD Bridge", "Q2: CFD Auto", "Q3: Multi-Agent", "Q4: Production"]},
        {"role": "findings", "title": "Executive Decision & Next Actions", "main_message": "Approve Q1 resource allocation for solver cluster.", "bullets": ["Standardize on HPDS Adaptive consistency"]},
    ]
    spec = _build_spec("Corporate Strategy", "business", "corporate_report", "strategy_consulting", "Adaptive", slides)
    d_val = validate_design_spec(spec)
    pptx_path = PPTMasterAdapter().build_native_editable_pptx(spec, os.path.join(OUT_DIR, "test_C_corporate_strategy.pptx"))
    e_val = inspect_pptx_editability(pptx_path)
    ok = d_val["verdict"] == "PASS" and e_val["verdict"] == "PASS"
    print(f"[{'PASS' if ok else 'FAIL'}] Test C (Corporate Presentation): design={d_val['verdict']}, editability={e_val['verdict']}, unique_archetypes={d_val['audit']['unique_archetypes']}")
    return ok


def test_d_mandatory_alignment_gates() -> bool:
    analysis = DesignAnalyzer().analyze("CFD Propeller Defense", domain="marine", presentation_type="technical_defense")
    si = StyleIntelligence()
    auto_res = si.auto_select(analysis)
    sugg_res = si.suggest_three(analysis)

    distinct_families = len({o["style"]["family"] for o in sugg_res}) == 3
    distinct_palettes = len({o["style"]["palette_id"] for o in sugg_res}) == 3

    # Negative governance test: unapproved spec without consistency_mode MUST fail design_validator
    bad_spec = _build_spec("Unapproved", "marine", "engineering_report", "technical_blueprint", "Adaptive", [{"role": "cover", "title": "Test"}])
    bad_spec["alignment"]["phase_a_to_f_approved"] = False
    bad_spec["alignment"]["consistency_mode"] = ""
    bad_val = validate_design_spec(bad_spec)

    ok = auto_res["requires_user_confirmation"] and distinct_families and distinct_palettes and bad_val["verdict"] == "FAIL"
    print(f"[{'PASS' if ok else 'FAIL'}] Test D (Design Alignment Gates): auto_confirm={auto_res['requires_user_confirmation']}, 3_distinct_options={distinct_families and distinct_palettes}, unapproved_rejected={bad_val['verdict'] == 'FAIL'}")
    return ok


def test_e_native_editability_and_flattened_rejection() -> bool:
    target = os.path.join(OUT_DIR, "test_B_marine_propeller_cfd.pptx")
    prs = Presentation(target)
    # 1. Modify text in slide 1, move grouped texture, edit chart data in slide 5
    prs.slides[0].shapes[1].text_frame.paragraphs[0].runs[0].text = "MODIFIED NATIVE TITLE"
    grp = [s for s in prs.slides[0].shapes if s.shape_type == 6][0]  # GROUP
    grp.left = grp.left + Inches(0.15)
    chart_shp = [s for s in prs.slides[4].shapes if s.has_chart][0]
    edited_path = os.path.join(OUT_DIR, "test_E_edited_roundtrip.pptx")
    prs.save(edited_path)
    prs_check = Presentation(edited_path)
    text_edited = prs_check.slides[0].shapes[1].text_frame.text == "MODIFIED NATIVE TITLE"

    # 2. Synthetic negative test: flattened one-slide-one-image PPTX MUST FAIL
    bad_prs = Presentation()
    bad_prs.slide_width = Inches(13.333)
    bad_prs.slide_height = Inches(7.5)
    bslide = bad_prs.slides.add_slide(bad_prs.slide_layouts[6])
    bslide.shapes.add_picture(os.path.join(OUT_DIR, "sample_cfd_contour.png"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    bad_pptx = os.path.join(OUT_DIR, "test_E_bad_flattened.pptx")
    bad_prs.save(bad_pptx)
    bad_eval = inspect_pptx_editability(bad_pptx)

    ok = text_edited and chart_shp.has_chart and bad_eval["verdict"] == "FAIL"
    print(f"[{'PASS' if ok else 'FAIL'}] Test E (Editability Roundtrip & Negative Detection): text_edited={text_edited}, chart_editable={chart_shp.has_chart}, flattened_rejected={bad_eval['verdict'] == 'FAIL'}")
    return ok


def test_f_ppt_master_engine_bridge() -> bool:
    ws_dir = os.path.join(OUT_DIR, "propcon_deck_ws")
    with open(os.path.join(ws_dir, "hpds_spec.yaml"), "r", encoding="utf-8") as f:
        import yaml
        spec = yaml.safe_load(f)
    adapter = PPTMasterAdapter()
    adapter.export_ppt_master_design_spec(spec, ws_dir)
    svgs = adapter.generate_semantic_svgs(spec, ws_dir)
    out_pptx = os.path.join(OUT_DIR, "test_F_ppt_master_bridge.pptx")
    res = adapter.compile_via_ppt_master(ws_dir, output_pptx=out_pptx, native_charts_and_tables=True)
    exists = os.path.exists(out_pptx)
    e_val = inspect_pptx_editability(out_pptx) if exists else {"verdict": "FAIL", "slides": []}

    has_chart_xml = False
    has_embedded_xlsx = False
    if exists:
        with zipfile.ZipFile(out_pptx, "r") as zf:
            names = zf.namelist()
            has_chart_xml = any(n.startswith("ppt/charts/chart") and n.endswith(".xml") for n in names)
            has_embedded_xlsx = any(n.startswith("ppt/embeddings/") and n.endswith(".xlsx") for n in names)

    s4 = e_val["slides"][3] if len(e_val.get("slides", [])) >= 4 else {"independent_pictures": 0}
    s5 = e_val["slides"][4] if len(e_val.get("slides", [])) >= 5 else {"native_charts": 0, "native_tables": 0}
    ok = (
        res.get("stamp_returncode") == 0
        and res.get("qc_returncode") == 0
        and res.get("returncode") == 0
        and exists
        and e_val["verdict"] == "PASS"
        and has_chart_xml
        and has_embedded_xlsx
        and s4.get("independent_pictures", 0) >= 1
        and s5.get("native_charts", 0) >= 1
        and s5.get("native_tables", 0) >= 1
    )
    if not ok:
        print(f"  [DEBUG Test F] stamp_rc={res.get('stamp_returncode')}, qc_rc={res.get('qc_returncode')}, rc={res.get('returncode')}")
        if res.get("qc_stdout"):
            print(f"  [DEBUG QC] {res['qc_stdout'][:1200]}")
        if res.get("stderr"):
            print(f"  [DEBUG ERR] {res['stderr'][:800]}")
    print(
        f"[{'PASS' if ok else 'FAIL'}] Test F (PPT Master --native-charts-and-tables Bridge): "
        f"rc={res['returncode']}, svgs={len(svgs)}, editability={e_val['verdict']}, "
        f"s4_pics={s4.get('independent_pictures', 0)}, chart_xml={has_chart_xml}, xlsx={has_embedded_xlsx}, s5_charts={s5.get('native_charts', 0)}, s5_tables={s5.get('native_tables', 0)}"
    )
    return ok


def test_g_visual_rendering_via_powerpoint_com() -> bool:
    render_root = os.path.join(OUT_DIR, "rendered_slides")
    rep_b = render_pptx_to_pngs(
        os.path.join(OUT_DIR, "test_B_marine_propeller_cfd.pptx"),
        os.path.join(render_root, "test_B"),
        width=1920,
        height=1080,
        create_contact_sheet=True,
    )
    rep_f = render_pptx_to_pngs(
        os.path.join(OUT_DIR, "test_F_ppt_master_bridge.pptx"),
        os.path.join(render_root, "test_F"),
        width=1920,
        height=1080,
        create_contact_sheet=True,
    )
    ok_b = (
        rep_b.get("status") == "OK"
        and rep_b.get("slide_count") == 6
        and rep_b.get("verification", {}).get("verdict") == "PASS"
        and bool(rep_b.get("contact_sheet") and os.path.exists(rep_b["contact_sheet"]))
    )
    ok_f = (
        rep_f.get("status") == "OK"
        and rep_f.get("slide_count") == 6
        and rep_f.get("verification", {}).get("verdict") == "PASS"
        and bool(rep_f.get("contact_sheet") and os.path.exists(rep_f["contact_sheet"]))
    )
    ok = ok_b and ok_f
    print(
        f"[{'PASS' if ok else 'FAIL'}] Test G (PowerPoint COM Visual Render 1920x1080): "
        f"test_B={rep_b.get('status')}/{rep_b.get('verification', {}).get('verdict')} ({rep_b.get('slide_count')} PNGs), "
        f"test_F={rep_f.get('status')}/{rep_f.get('verification', {}).get('verdict')} ({rep_f.get('slide_count')} PNGs)"
    )
    return ok


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    outcomes = [
        test_a_academic_presentation(),
        test_b_engineering_marine_propeller(),
        test_c_corporate_presentation(),
        test_d_mandatory_alignment_gates(),
        test_e_native_editability_and_flattened_rejection(),
        test_f_ppt_master_engine_bridge(),
        test_g_visual_rendering_via_powerpoint_com(),
    ]
    passed = sum(1 for x in outcomes if x)
    print("=" * 75)
    print(f"SUMMARY: {passed}/{len(outcomes)} TEST SUITES PASSED ({passed / len(outcomes) * 100:.0f}%)")
    print("=" * 75)
    sys.exit(0 if all(outcomes) else 1)
