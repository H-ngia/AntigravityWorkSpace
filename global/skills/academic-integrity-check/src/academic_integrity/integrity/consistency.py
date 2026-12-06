"""Cross-section consistency checks (methods vs results vs discussion)."""
from typing import List
from ..models import IntegrityFinding, ParsedDocument


def check_cross_section_consistency(doc: ParsedDocument) -> List[IntegrityFinding]:
    findings: List[IntegrityFinding] = []
    sections = {c.section.lower() for c in doc.chunks}
    has_methods = any("method" in s for s in sections)
    has_results = any("result" in s for s in sections)
    if has_results and not has_methods and len(doc.chunks) >= 4:
        findings.append(
            IntegrityFinding(
                category="CONSISTENCY",
                severity="MEDIUM",
                location="Document Structure",
                evidence="Results section detected without an explicit Methods section.",
                recommendation="Ensure methodology and experimental/numerical parameters are clearly documented.",
            )
        )
    return findings
