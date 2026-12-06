"""Module 05: Domain Design Packs (8 Specialized Engineering, Academic, Business, Tech Domains)."""
from typing import Dict, Any, List


DOMAIN_PACKS: Dict[str, Dict[str, Any]] = {
    "academic": {
        "name": "Academic Research Pack",
        "required_elements": ["citations", "methodology", "validation_metrics", "limitations"],
        "preferred_style": "scientific_research",
    },
    "engineering": {
        "name": "General Engineering Pack",
        "required_elements": ["equations", "technical_drawings", "tables", "tolerances"],
        "preferred_style": "technical_blueprint",
    },
    "aerospace": {
        "name": "Aerospace Engineering Pack",
        "required_elements": ["airfoil_polars", "mach_reynolds_regime", "structural_load_factor", "telemetry_diagrams"],
        "preferred_style": "aerospace_engineering",
    },
    "marine": {
        "name": "Marine Engineering & Propeller CFD Pack (PROPCON-ready)",
        "required_elements": ["bemt_equations", "propeller_geometry_params", "cfd_contours", "mesh_yplus_skewness", "kt_kq_eta_curves"],
        "preferred_style": "technical_blueprint",
        "nondimensional_symbols": ["J = Va/(nD)", "KT = T/(rho*n^2*D^4)", "10KQ = 10*Q/(rho*n^2*D^5)", "eta0 = (J/(2*pi))*(KT/KQ)"],
    },
    "business": {
        "name": "Corporate & Business Pack",
        "required_elements": ["action_titles", "kpi_metrics", "financial_tables", "recommendations"],
        "preferred_style": "strategy_consulting",
    },
    "technology": {
        "name": "Technology & Software Showcase Pack",
        "required_elements": ["system_architecture", "benchmark_latency_throughput", "roadmap"],
        "preferred_style": "futuristic_tech",
    },
    "education": {
        "name": "Education & Training Pack",
        "required_elements": ["learning_objectives", "worked_examples", "summary_takeaways"],
        "preferred_style": "academic_editorial",
    },
    "marketing": {
        "name": "Marketing & Storytelling Pack",
        "required_elements": ["value_proposition", "visual_hero", "social_proof_metrics"],
        "preferred_style": "magazine_editorial",
    },
}


class DomainPackManager:
    def get_pack(self, domain: str) -> Dict[str, Any]:
        key = domain.lower().strip()
        if key in ("marine_engineering", "propcon", "cfd"):
            key = "marine"
        return DOMAIN_PACKS.get(key, DOMAIN_PACKS["engineering"])

    def list_domains(self) -> List[str]:
        return list(DOMAIN_PACKS.keys())
