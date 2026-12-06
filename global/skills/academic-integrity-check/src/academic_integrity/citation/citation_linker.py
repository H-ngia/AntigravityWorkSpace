"""Map in-text citations to bibliography entries and detect missing/unused references."""
import re
from typing import Dict, List, Set
from ..models import ParsedDocument


def link_citations_to_bibliography(doc: ParsedDocument, ref_ids: List[str]) -> Dict[str, List[str]]:
    """Detect in-text citation keys, missing bibliography entries, and unused references."""
    in_text_keys: Set[str] = set()
    for chunk in doc.chunks:
        for cit in chunk.citations:
            # Extract numeric [1] or \cite{key}
            for num in re.findall(r"\d+", cit):
                in_text_keys.add(f"ref_{num}")
            for key_m in re.findall(r"\\cite[a-zA-Z]*\{([^}]+)\}", cit):
                for k in key_m.split(","):
                    in_text_keys.add(k.strip())

    bib_set = set(ref_ids)
    missing = sorted(in_text_keys - bib_set)
    unused = sorted(bib_set - in_text_keys)
    return {
        "in_text_keys": sorted(in_text_keys),
        "missing_bibliography": missing,
        "unused_references": unused,
    }
