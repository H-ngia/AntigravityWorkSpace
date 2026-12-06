"""Module 03: Visual Library — Resolves cohesive palettes, typography, and editable vector texture specs."""
import os
from typing import Dict, Any
import yaml
from modules.style_intelligence import StyleIntelligence

HPDS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class VisualLibrary:
    def __init__(self):
        with open(os.path.join(HPDS_ROOT, "libraries", "palettes", "palettes.yaml"), "r", encoding="utf-8") as f:
            self.palettes = yaml.safe_load(f)["palettes"]
        with open(os.path.join(HPDS_ROOT, "libraries", "typography", "typography.yaml"), "r", encoding="utf-8") as f:
            self.typography = yaml.safe_load(f)["typography_systems"]
        with open(os.path.join(HPDS_ROOT, "libraries", "textures", "vector_textures.yaml"), "r", encoding="utf-8") as f:
            self.textures = yaml.safe_load(f)["textures"]
        self.style_intel = StyleIntelligence()

    def build_visual_bundle(self, style_id: str) -> Dict[str, Any]:
        style = self.style_intel.get_style(style_id)
        return {
            "style": style,
            "palette": self.palettes[style["palette_id"]],
            "typography": self.typography[style["typography_id"]],
            "texture": self.textures[style["texture_id"]],
        }
