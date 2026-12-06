"""Calibration & language validation registry."""
VALIDATED_LANGUAGES = {"en"}


def get_language_validation_status(language: str) -> str:
    """Return VALIDATED only for languages with calibrated benchmarks; otherwise NOT VALIDATED."""
    if (language or "").strip().lower() in VALIDATED_LANGUAGES:
        return "VALIDATED"
    return "NOT VALIDATED"
