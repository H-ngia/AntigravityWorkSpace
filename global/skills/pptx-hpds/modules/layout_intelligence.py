"""Module 04: Layout Intelligence — Diverse archetype assignment and anti-repetition enforcement."""
import os
from typing import List, Dict, Any
import yaml

HPDS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ROLE_ARCHETYPE_MAP = {
    "cover": "cover_hero",
    "divider": "section_divider",
    "intro": "editorial_intro",
    "diagram": "technical_diagram_split",
    "equation": "equation_and_derivation",
    "cad": "cad_illustration_callouts",
    "cfd": "image_technical_annotation",
    "architecture": "architecture_layered",
    "chart": "large_chart_spotlight",
    "multi_chart": "multi_chart_comparison",
    "kpi": "kpi_dashboard_grid",
    "table": "engineering_data_table",
    "comparison": "side_by_side_comparison",
    "matrix": "comparison_matrix_table",
    "timeline": "horizontal_timeline",
    "process": "methodology_pipeline",
    "findings": "key_findings_synthesis",
    "recommendations": "actionable_recommendations",
    "closing": "closing_qna",
}


class LayoutIntelligence:
    def __init__(self):
        with open(os.path.join(HPDS_ROOT, "libraries", "layouts", "archetypes.yaml"), "r", encoding="utf-8") as f:
            self.archetypes = yaml.safe_load(f)["archetypes"]

    def assign_layouts(self, slide_outlines: List[Dict[str, Any]], consistency_mode: str = "Adaptive") -> List[Dict[str, Any]]:
        """Assign diverse layout archetypes based on slide role, preventing adjacent duplicates."""
        assigned: List[Dict[str, Any]] = []
        prev_arch = None
        fallback_rotation = [
            "editorial_intro", "technical_diagram_split", "large_chart_spotlight",
            "side_by_side_comparison", "engineering_data_table", "methodology_pipeline",
        ]

        for idx, slide in enumerate(slide_outlines):
            role = slide.get("role", "intro").lower()
            requested_arch = slide.get("archetype") or ROLE_ARCHETYPE_MAP.get(role, "editorial_intro")
            if requested_arch not in self.archetypes:
                requested_arch = "editorial_intro"

            # Enforce no adjacent duplicates (except Adaptive variations)
            if requested_arch == prev_arch and role not in ("cover", "closing"):
                for alt in fallback_rotation:
                    if alt != prev_arch:
                        requested_arch = alt
                        break

            slide_copy = dict(slide)
            slide_copy["archetype"] = requested_arch
            slide_copy["archetype_meta"] = self.archetypes[requested_arch]
            slide_copy["consistency_mode"] = consistency_mode
            assigned.append(slide_copy)
            prev_arch = requested_arch

        return assigned
