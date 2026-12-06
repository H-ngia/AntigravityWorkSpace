"""Data and source provenance checks."""
import re
from typing import List
from ..models import IntegrityFinding, ParsedDocument

_NOVELTY_RE = re.compile(r"\b(first time|novel|unprecedented|breakthrough|never before)\b", re.IGNORECASE)


def check_provenance(doc: ParsedDocument) -> List[IntegrityFinding]:
    findings: List[IntegrityFinding] = []
    for c in doc.chunks:
        if _NOVELTY_RE.search(c.text) and not c.citations:
            findings.append(
                IntegrityFinding(
                    category="PROVENANCE",
                    severity="MEDIUM",
                    location=c.chunk_id,
                    evidence=c.text[:180],
                    recommendation="Unsupported novelty claim without comparative citation; add prior-art references.",
                )
            )
    return findings
