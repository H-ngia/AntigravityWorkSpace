"""Module 06: Design Auditor — Audits spec coherence, layout diversity, and visual rules."""
from typing import Dict, Any, List


class DesignAuditor:
    def audit_spec(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        issues: List[Dict[str, str]] = []
        slides = spec.get("slides", [])
        alignment = spec.get("alignment", {})

        # 1. Design Alignment Check
        if not alignment.get("phase_a_to_f_approved", False):
            issues.append({"category": "governance", "severity": "CRITICAL", "message": "Design Alignment (Phases A-F) has not been approved by user."})
        if alignment.get("consistency_mode") not in ("Strict", "Adaptive", "Creative", "Custom"):
            issues.append({"category": "governance", "severity": "CRITICAL", "message": "Missing explicit user-selected consistency_mode."})

        # 2. Layout Diversity Check
        archetypes = [s.get("archetype") for s in slides]
        for i in range(1, len(archetypes)):
            if archetypes[i] == archetypes[i - 1] and slides[i].get("role") not in ("cover", "closing"):
                issues.append({"category": "design", "severity": "WARNING", "message": f"Adjacent slides {i} and {i+1} reuse archetype '{archetypes[i]}'."})

        # 3. Typography & Content Density Check
        typo = spec.get("visual_bundle", {}).get("typography", {})
        body_pt = typo.get("sizes_pt", {}).get("body", 14)
        if body_pt < 10:
            issues.append({"category": "typography", "severity": "ERROR", "message": f"Body font size {body_pt}pt below minimum 10pt."})

        return {
            "passed": not any(i["severity"] in ("CRITICAL", "ERROR") for i in issues),
            "issue_count": len(issues),
            "issues": issues,
            "unique_archetypes": len(set(archetypes)),
        }
