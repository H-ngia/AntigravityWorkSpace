"""Module 01: Design Analyzer — Semantic analysis of presentation topic, domain, audience, and constraints."""
from dataclasses import dataclass, asdict
from typing import List, Dict, Any

PRESENTATION_TYPES = (
    "academic_research",
    "engineering_report",
    "technical_defense",
    "business_presentation",
    "corporate_report",
    "educational_presentation",
    "technology_showcase",
    "marketing_presentation",
)


@dataclass
class DesignAnalysis:
    topic: str
    presentation_type: str
    domain: str
    purpose: str
    audience: str
    technical_complexity: str
    communication_objective: str
    desired_tone: str
    visual_density: str
    presentation_format: str
    available_materials: List[str]
    suggested_slide_count: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DesignAnalyzer:
    """Analyzes user intent and source materials without relying on brittle single-keyword rules."""

    def analyze(
        self,
        topic: str,
        purpose: str = "Inform and align technical/executive stakeholders",
        audience: str = "Technical & decision-making audience",
        domain: str = "engineering",
        presentation_type: str = "engineering_report",
        technical_complexity: str = "high",
        desired_tone: str = "authoritative_precise",
        visual_density: str = "balanced",
        presentation_format: str = "16:9 widescreen interactive",
        available_materials: List[str] | None = None,
        suggested_slide_count: int = 8,
    ) -> DesignAnalysis:
        ptype = presentation_type if presentation_type in PRESENTATION_TYPES else "engineering_report"
        comm_obj = f"{purpose}; deliver verified evidence tailored to {audience}"
        return DesignAnalysis(
            topic=topic,
            presentation_type=ptype,
            domain=domain.lower().strip(),
            purpose=purpose,
            audience=audience,
            technical_complexity=technical_complexity,
            communication_objective=comm_obj,
            desired_tone=desired_tone,
            visual_density=visual_density,
            presentation_format=presentation_format,
            available_materials=list(available_materials or []),
            suggested_slide_count=max(3, suggested_slide_count),
        )
