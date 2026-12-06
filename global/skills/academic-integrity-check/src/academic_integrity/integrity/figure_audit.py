"""Figure and table provenance checks."""
import re
from typing import List
from ..models import IntegrityFinding, ParsedDocument


def audit_figures_and_tables(doc: ParsedDocument) -> List[IntegrityFinding]:
    findings: List[IntegrityFinding] = []
    full = doc.full_text
    for fig in doc.figures:
        cap = fig.get("caption", "")
        m = re.search(r"(?:Figure|Fig\.?)\s+(\d+)", cap, re.IGNORECASE)
        if m:
            num = m.group(1)
            # Check if referenced in body outside caption
            mentions = re.findall(rf"\b(?:Figure|Fig\.?)\s+{num}\b", full, re.IGNORECASE)
            if len(mentions) <= 1:
                findings.append(
                    IntegrityFinding(
                        category="FIGURE_AUDIT",
                        severity="LOW",
                        location=f"paragraph_{fig.get('paragraph_index', 0)}",
                        evidence=cap[:140],
                        recommendation=f"Figure {num} caption found without clear in-text discussion; verify figure provenance and text reference.",
                    )
                )
    return findings
