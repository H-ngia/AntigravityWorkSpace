"""Optional AI detector adapter with strict provenance and language coverage."""
from typing import Any, Callable, Dict, Optional
from ..models import AIWritingFinding
from .calibration import get_language_validation_status
from .pattern_analysis import analyze_patterns
from .stylometry import compute_stylometry


def audit_paragraph(
    text: str,
    paragraph_index: int,
    location: str,
    language: str = "en",
    use_external_detector: bool = False,
    detector_fn: Optional[Callable[[str], Dict[str, Any]]] = None,
) -> AIWritingFinding:
    """Run rule-based stylometry/pattern audit; optionally invoke an external detector adapter."""
    styl = compute_stylometry(text)
    pat = analyze_patterns(text)
    lang_status = get_language_validation_status(language)

    signals: Dict[str, Any] = {
        "stylometry": styl,
        "patterns": pat,
    }
    provenance = "rule-based-stylometry-v1 (offline, no ML weights)"
    flagged = False

    # Flag only for human review when multiple structural uniformity signals co-occur
    if styl["word_count"] >= 45 and (
        (styl["sentence_count"] >= 3 and styl["sentence_len_std"] < 2.2)
        or len(pat["formulaic_transitions"]) >= 2
        or pat["repeated_sentence_starts"] >= 2
    ):
        flagged = True

    if use_external_detector and detector_fn is not None:
        ext = detector_fn(text)
        signals["external_detector"] = ext
        provenance = f"{provenance} + {ext.get('model', 'unknown-detector')}@{ext.get('version', 'unknown')}"
        if ext.get("score", 0.0) >= 0.8:
            flagged = True

    note = (
        "Review signal only — NOT proof of AI authorship. Verify clarity, specificity, and citations."
        if flagged
        else "No strong uniformity/repetition review signals."
    )
    return AIWritingFinding(
        paragraph_index=paragraph_index,
        location=location,
        word_count=styl["word_count"],
        signals=signals,
        flagged_for_review=flagged,
        detector_provenance=provenance,
        language_status=lang_status,
        note=note,
    )
