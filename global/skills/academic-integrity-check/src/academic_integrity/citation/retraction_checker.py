"""Retraction status checker from Crossref/OpenAlex metadata."""
from typing import Any, Dict


def is_retracted_crossref(crossref_msg: Dict[str, Any]) -> bool:
    """Check Crossref update-to / relation fields for retraction notices."""
    if not crossref_msg:
        return False
    for upd in crossref_msg.get("update-to", []) or []:
        if str(upd.get("type", "")).lower() == "retraction":
            return True
    rel = crossref_msg.get("relation") or {}
    if "is-retracted-by" in rel:
        return True
    return False
