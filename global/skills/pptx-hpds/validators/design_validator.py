"""Design Alignment & Diversity Validator for HPDS Design Specifications."""
import os
import sys
import yaml
from typing import Dict, Any, List

HPDS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HPDS_ROOT)

from modules.design_auditor import DesignAuditor


def validate_design_spec(spec: Dict[str, Any]) -> Dict[str, Any]:
    rules_path = os.path.join(HPDS_ROOT, "configurations", "design-rules.yaml")
    with open(rules_path, "r", encoding="utf-8") as f:
        rules = yaml.safe_load(f)["rules"]

    auditor = DesignAuditor()
    audit = auditor.audit_spec(spec)
    errors: List[str] = [i["message"] for i in audit["issues"] if i["severity"] in ("CRITICAL", "ERROR")]

    slides = spec.get("slides", [])
    if len(slides) >= 5:
        min_uniq = rules["layout_diversity"]["min_unique_archetypes_for_5_plus_slides"]
        if audit["unique_archetypes"] < min_uniq:
            errors.append(f"Layout diversity too low: {audit['unique_archetypes']} < {min_uniq} unique archetypes.")

    return {
        "verdict": "PASS" if len(errors) == 0 else "FAIL",
        "errors": errors,
        "audit": audit,
    }
