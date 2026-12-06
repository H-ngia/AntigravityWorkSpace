"""DOI resolver querying Crossref/OpenAlex with strict API_ERROR vs UNVERIFIED separation."""
from typing import Any, Dict, Optional
import requests


def resolve_doi_crossref(doi: str, timeout: int = 8) -> Dict[str, Any]:
    """Query Crossref Works API for a DOI only (never sends manuscript body)."""
    url = f"https://api.crossref.org/works/{doi}"
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "academic-integrity-check/1.0"})
        if resp.status_code == 404:
            return {"status": "UNVERIFIED", "source_api": "crossref", "data": None}
        if resp.status_code != 200:
            return {"status": "API_ERROR", "source_api": "crossref", "error": f"HTTP {resp.status_code}"}
        msg = resp.json().get("message", {})
        titles = msg.get("title") or []
        authors = [
            f"{a.get('family', '')} {a.get('given', '')}".strip()
            for a in (msg.get("author") or [])
        ]
        year = None
        for key in ("published-print", "published-online", "created"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = int(parts[0][0])
                break
        return {
            "status": "OK",
            "source_api": "crossref",
            "data": {
                "title": titles[0] if titles else "",
                "authors": authors,
                "year": year,
                "raw": msg,
            },
        }
    except requests.RequestException as exc:
        return {"status": "API_ERROR", "source_api": "crossref", "error": str(exc)}
