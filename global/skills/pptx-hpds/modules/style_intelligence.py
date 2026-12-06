"""Module 02: Style Intelligence — Auto & 3-Option Distinct Suggest Mode."""
import os
from typing import Dict, Any, List
import yaml
from modules.design_analyzer import DesignAnalysis

HPDS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StyleIntelligence:
    def __init__(self, catalog_path: str | None = None):
        path = catalog_path or os.path.join(HPDS_ROOT, "libraries", "styles", "style_catalog.yaml")
        with open(path, "r", encoding="utf-8") as f:
            self.catalog = yaml.safe_load(f)
        self.all_styles: List[Dict[str, Any]] = []
        for fam_data in self.catalog.get("families", {}).values():
            for st in fam_data.get("styles", []):
                self.all_styles.append(st)

    def get_style(self, style_id: str) -> Dict[str, Any]:
        for st in self.all_styles:
            if st["id"] == style_id:
                return st
        raise KeyError(f"Unknown style_id: {style_id}")

    def auto_select(self, analysis: DesignAnalysis) -> Dict[str, Any]:
        """Select optimal style + structured rationale based on presentation_type, domain, and complexity."""
        domain = analysis.domain
        ptype = analysis.presentation_type

        if domain in ("marine", "marine_engineering", "propcon", "cfd"):
            chosen_id = "technical_blueprint"
            rationale = "High technical complexity marine/CFD domain benefits from CAD title-block blueprint grid, monospace telemetry, and equation/contour framing."
        elif domain in ("aerospace", "defense"):
            chosen_id = "aerospace_engineering"
            rationale = "Aerospace telemetry framing supports high-contrast trajectory/Mach data and clear system callouts."
        elif ptype in ("academic_research", "technical_defense") or domain == "academic":
            chosen_id = "scientific_research"
            rationale = "Academic defense requires clear methodology hierarchy, serif mathematical legibility, and citation discipline."
        elif ptype in ("corporate_report", "business_presentation") or domain == "business":
            chosen_id = "strategy_consulting"
            rationale = "Executive consulting layout prioritizes Action Titles and structured evidence exhibits."
        elif ptype == "marketing_presentation":
            chosen_id = "magazine_editorial"
            rationale = "Editorial magazine spreads deliver high visual expressiveness without sacrificing editability."
        else:
            chosen_id = "swiss_international"
            rationale = "Swiss International grid balances clean typography, negative space, and structural clarity."

        style = self.get_style(chosen_id)
        return {"mode": "AUTO", "selected_style": style, "rationale": rationale, "requires_user_confirmation": True}

    def suggest_three(self, analysis: DesignAnalysis) -> List[Dict[str, Any]]:
        """Propose 3 genuinely distinct design directions across different families, palettes, typography, and textures."""
        auto_choice = self.auto_select(analysis)["selected_style"]
        chosen_families = {auto_choice["family"]}
        chosen_palettes = {auto_choice["palette_id"]}
        chosen_textures = {auto_choice["texture_id"]}

        options = [
            {
                "option": 1,
                "style": auto_choice,
                "pros": "Highest domain fit and dedicated layout zoning for subject matter.",
                "cons": "More structured grid leaves less room for freeform artistic asymmetry.",
                "fit_score": 0.95,
            }
        ]

        for candidate in self.all_styles:
            if (
                candidate["family"] not in chosen_families
                and candidate["palette_id"] not in chosen_palettes
                and candidate["texture_id"] not in chosen_textures
            ):
                chosen_families.add(candidate["family"])
                chosen_palettes.add(candidate["palette_id"])
                chosen_textures.add(candidate["texture_id"])
                options.append({
                    "option": len(options) + 1,
                    "style": candidate,
                    "pros": f"Distinct {candidate['family']} visual language with {candidate['grid_system']}.",
                    "cons": "Requires adapting dense technical content into its distinct visual rhythm.",
                    "fit_score": round(0.90 - 0.04 * len(options), 2),
                })
            if len(options) == 3:
                break

        return options
