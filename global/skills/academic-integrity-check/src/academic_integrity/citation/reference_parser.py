"""Parse references from BibTeX, RIS, CSL-JSON, and plain bibliography lines."""
import json
import re
from typing import Any, Dict, List

_DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")
_YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")


def extract_doi(text: str) -> str | None:
    m = _DOI_RE.search(text or "")
    if not m:
        return None
    return m.group(1).rstrip(".,;)")


def parse_bibtex(raw: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    blocks = re.split(r"@\w+\s*\{", raw)
    for blk in blocks[1:]:
        key_m = re.match(r"\s*([^,\s]+)\s*,", blk)
        ref_id = key_m.group(1) if key_m else f"bib_{len(entries)+1}"
        title_m = re.search(r"title\s*=\s*[\{\"]([^\}\"]+)[\}\"]", blk, re.IGNORECASE)
        author_m = re.search(r"author\s*=\s*[\{\"]([^\}\"]+)[\}\"]", blk, re.IGNORECASE)
        year_m = re.search(r"year\s*=\s*[\{\"]?(\d{4})[\}\"]?", blk, re.IGNORECASE)
        doi = extract_doi(blk)
        entries.append(
            {
                "ref_id": ref_id,
                "title": title_m.group(1).strip() if title_m else "",
                "authors": [a.strip() for a in author_m.group(1).split(" and ")] if author_m else [],
                "year": int(year_m.group(1)) if year_m else None,
                "doi": doi,
                "raw_text": blk[:300].strip(),
            }
        )
    return entries


def parse_ris(raw: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    cur: Dict[str, Any] = {"authors": []}
    for ln in raw.splitlines():
        if ln.startswith("ER  -"):
            if cur.get("title") or cur.get("doi"):
                cur.setdefault("ref_id", f"ris_{len(entries)+1}")
                cur.setdefault("raw_text", cur.get("title", ""))
                entries.append(cur)
            cur = {"authors": []}
        elif ln.startswith(("TI  -", "T1  -")):
            cur["title"] = ln[6:].strip()
        elif ln.startswith(("AU  -", "A1  -")):
            cur["authors"].append(ln[6:].strip())
        elif ln.startswith(("PY  -", "Y1  -")):
            ym = _YEAR_RE.search(ln[6:])
            if ym:
                cur["year"] = int(ym.group(1))
        elif ln.startswith("DO  -"):
            cur["doi"] = extract_doi(ln[6:])
    return entries


def parse_csl_json(raw: str) -> List[Dict[str, Any]]:
    data = json.loads(raw)
    if isinstance(data, dict):
        data = [data]
    entries: List[Dict[str, Any]] = []
    for item in data:
        authors = []
        for a in item.get("author", []):
            if isinstance(a, dict):
                authors.append(f"{a.get('family', '')} {a.get('given', '')}".strip())
        year = None
        issued = item.get("issued", {}).get("date-parts", [[]])
        if issued and issued[0]:
            year = int(issued[0][0])
        entries.append(
            {
                "ref_id": str(item.get("id") or f"csl_{len(entries)+1}"),
                "title": str(item.get("title") or ""),
                "authors": authors,
                "year": year,
                "doi": extract_doi(str(item.get("DOI") or "")),
                "raw_text": str(item.get("title") or ""),
            }
        )
    return entries


def parse_references(raw_list: List[str], fmt: str = "txt") -> List[Dict[str, Any]]:
    joined = "\n".join(raw_list)
    if fmt == "bib" or "@" in joined and "title" in joined.lower():
        parsed = parse_bibtex(joined)
        if parsed:
            return parsed
    if fmt == "ris" or "TY  -" in joined:
        parsed = parse_ris(joined)
        if parsed:
            return parsed
    if fmt == "json":
        try:
            return parse_csl_json(joined)
        except Exception:
            pass
    entries: List[Dict[str, Any]] = []
    for i, ln in enumerate(raw_list, start=1):
        s = ln.strip()
        if not s:
            continue
        ym = _YEAR_RE.search(s)
        entries.append(
            {
                "ref_id": f"ref_{i}",
                "title": s,
                "authors": [],
                "year": int(ym.group(1)) if ym else None,
                "doi": extract_doi(s),
                "raw_text": s,
            }
        )
    return entries
