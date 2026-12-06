"""STEP 3 (Tier 2 & Tier 4) — Metadata Matcher & Multi-Database Lookup.
Verifies reference metadata (Title, Authors, Year, Journal, Volume, Pages)
against Crossref, OpenAlex, and Semantic Scholar APIs.
Also resolves references that lack a DOI via bibliographic title/author search.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple


HEADERS = {
    "User-Agent": "PROPCON-HalluCheck/2.0 (mailto:propcon-audit@local)",
    "Accept": "application/json",
}

try:
    from .reference_parser import fold_unicode, normalize_author_name, normalize_journal_name
except (ImportError, ValueError):
    try:
        from reference_parser import fold_unicode, normalize_author_name, normalize_journal_name
    except ImportError:
        def fold_unicode(text: str) -> str:
            return re.sub(r"[^a-z0-9\s]", " ", (text or "").lower()).strip()

        def normalize_journal_name(journal: Optional[str]) -> str:
            return fold_unicode(journal or "")

        def normalize_author_name(author: str) -> Dict[str, str]:
            s = fold_unicode(author)
            toks = s.split()
            sn = toks[-1] if toks else ""
            return {"surname": sn, "given_initials": "", "canonical": sn}


def _normalize_text(text: str) -> str:
    return fold_unicode(text)


def _reconstruct_openalex_abstract(inverted_index: Optional[Dict[str, List[int]]]) -> Optional[str]:
    """Reconstruct plain-text abstract from OpenAlex inverted index format."""
    if not inverted_index or not isinstance(inverted_index, dict):
        return None
    words_pos: List[Tuple[int, str]] = []
    for word, positions in inverted_index.items():
        for pos in positions:
            words_pos.append((pos, word))
    if not words_pos:
        return None
    words_pos.sort(key=lambda x: x[0])
    return " ".join(w for _, w in words_pos)


def compute_title_similarity(claimed_title: Optional[str], resolved_title: Optional[str]) -> float:
    """Compute similarity score [0.0, 1.0] combining token overlap and SequenceMatcher."""
    if not claimed_title or not resolved_title:
        return 0.0
    c_norm = re.sub(r"\s+", " ", _normalize_text(claimed_title))
    r_norm = re.sub(r"\s+", " ", _normalize_text(resolved_title))
    if not c_norm or not r_norm:
        return 0.0
    seq = SequenceMatcher(None, c_norm, r_norm).ratio()
    c_tok = set(c_norm.split())
    r_tok = set(r_norm.split())
    jac = len(c_tok & r_tok) / len(c_tok | r_tok) if (c_tok | r_tok) else 0.0
    containment = len(c_tok & r_tok) / len(c_tok) if c_tok else 0.0
    return max(seq, 0.5 * jac + 0.5 * containment)


def _extract_surnames(authors: List[str]) -> List[str]:
    surnames: List[str] = []
    for a in authors:
        norm = normalize_author_name(a)
        sn = norm.get("surname", "")
        if len(sn) >= 2:
            surnames.append(sn)
    return surnames


def compare_metadata_fields(claimed: Dict[str, Any], resolved: Dict[str, Any]) -> Dict[str, Any]:
    """Compare claimed metadata against resolved metadata field by field."""
    res: Dict[str, Any] = {
        "title_match": None,
        "title_similarity": None,
        "author_match": None,
        "year_match": None,
        "journal_match": None,
        "mismatches": [],
    }

    # 1. Title check
    c_title = claimed.get("title")
    r_title = resolved.get("title")
    if c_title and r_title:
        sim = compute_title_similarity(c_title, r_title)
        res["title_similarity"] = round(sim, 3)
        if sim >= 0.65:
            res["title_match"] = True
        else:
            res["title_match"] = False
            res["mismatches"].append("TITLE_MISMATCH")

    # 2. Author check
    c_authors = claimed.get("authors") or []
    r_authors = resolved.get("authors") or []
    if c_authors and r_authors:
        c_surnames = set(_extract_surnames(c_authors))
        r_surnames = set(_extract_surnames(r_authors))
        if c_surnames and r_surnames:
            overlap = c_surnames & r_surnames
            if overlap:
                res["author_match"] = True
            else:
                res["author_match"] = False
                res["mismatches"].append("AUTHOR_MISMATCH")

    # 3. Year check
    c_year = claimed.get("year")
    r_year = resolved.get("year")
    if c_year and r_year:
        try:
            diff = abs(int(str(c_year)[:4]) - int(str(r_year)[:4]))
            if diff <= 1:
                res["year_match"] = True
            else:
                res["year_match"] = False
                res["mismatches"].append("YEAR_MISMATCH")
        except ValueError:
            pass

    # 4. Journal / Venue check (handles abbreviations and "&" vs "and")
    c_journal = claimed.get("journal")
    r_journal = resolved.get("journal")
    if c_journal and r_journal:
        cj_canon = normalize_journal_name(c_journal)
        rj_canon = normalize_journal_name(r_journal)
        cj = set(cj_canon.split()) - {"of", "the", "and", "in", "for", "on", "journal"}
        rj = set(rj_canon.split()) - {"of", "the", "and", "in", "for", "on", "journal"}
        if cj and rj:
            sim_j = compute_title_similarity(cj_canon, rj_canon)
            if (cj & rj) or sim_j >= 0.50:
                res["journal_match"] = True
            else:
                res["journal_match"] = False
                res["mismatches"].append("JOURNAL_MISMATCH")

    # 5. Optional Volume / Pages / Publisher checks (when explicitly present in both)
    c_vol, r_vol = claimed.get("volume"), resolved.get("volume")
    if c_vol and r_vol and str(c_vol).strip() != str(r_vol).strip():
        res["volume_match"] = False
        res["mismatches"].append("VOLUME_MISMATCH")
    elif c_vol and r_vol:
        res["volume_match"] = True

    c_pages, r_pages = claimed.get("pages"), resolved.get("pages")
    if c_pages and r_pages:
        cp = re.sub(r"\s+|–", "-", str(c_pages).strip())
        rp = re.sub(r"\s+|–", "-", str(r_pages).strip())
        if cp != rp and cp.split("-")[0] != rp.split("-")[0]:
            res["pages_match"] = False
            res["mismatches"].append("PAGES_MISMATCH")
        else:
            res["pages_match"] = True

    c_pub, r_pub = claimed.get("publisher"), resolved.get("publisher")
    if c_pub and r_pub:
        if fold_unicode(str(c_pub)) not in fold_unicode(str(r_pub)) and fold_unicode(str(r_pub)) not in fold_unicode(str(c_pub)):
            res["publisher_match"] = False
            res["mismatches"].append("PUBLISHER_MISMATCH")
        else:
            res["publisher_match"] = True

    return res


def fetch_crossref_by_doi(doi: str, timeout: int = 8) -> Optional[Dict[str, Any]]:
    """Query Crossref Works API by exact DOI."""
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            msg = json.loads(resp.read().decode("utf-8")).get("message", {})
            title = (msg.get("title") or [None])[0]
            authors = []
            for a in msg.get("author", []):
                fam = a.get("family", "")
                giv = a.get("given", "")
                if fam:
                    authors.append(f"{fam}, {giv}".strip(", "))
            pub = msg.get("published-print") or msg.get("published-online") or msg.get("issued") or {}
            dp = pub.get("date-parts", [[]])
            year = str(dp[0][0]) if dp and dp[0] else None
            journal = (msg.get("container-title") or [None])[0]
            return {
                "source": "Crossref",
                "doi": msg.get("DOI"),
                "title": title,
                "authors": authors,
                "year": year,
                "journal": journal,
                "publisher": msg.get("publisher"),
                "volume": msg.get("volume"),
                "issue": msg.get("issue"),
                "pages": msg.get("page"),
                "abstract": re.sub(r"<[^>]+>", "", msg.get("abstract") or "").strip() or None,
                "url": msg.get("URL"),
            }
    except Exception:
        return None


def fetch_openalex_by_doi(doi: str, timeout: int = 8) -> Optional[Dict[str, Any]]:
    """Query OpenAlex Works API by DOI (also retrieves reconstructed abstract)."""
    url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            data = json.loads(resp.read().decode("utf-8"))
            authors = [
                a.get("author", {}).get("display_name", "")
                for a in data.get("authorships", [])
                if a.get("author", {}).get("display_name")
            ]
            loc = data.get("primary_location") or {}
            src = loc.get("source") or {}
            return {
                "source": "OpenAlex",
                "doi": (data.get("doi") or "").replace("https://doi.org/", "") or None,
                "title": data.get("title"),
                "authors": authors,
                "year": str(data.get("publication_year")) if data.get("publication_year") else None,
                "journal": src.get("display_name"),
                "abstract": _reconstruct_openalex_abstract(data.get("abstract_inverted_index")),
                "url": data.get("doi") or loc.get("landing_page_url"),
            }
    except Exception:
        return None


def search_scholarly_databases(
    title: Optional[str],
    authors: Optional[List[str]] = None,
    year: Optional[str] = None,
    raw_text: Optional[str] = None,
    timeout: int = 8,
) -> Optional[Dict[str, Any]]:
    """Tier 4: Search Crossref, OpenAlex, and Semantic Scholar by title/query when DOI is absent."""
    query = (title or "").strip()
    if len(query) < 8 and raw_text:
        query = raw_text[:180]
    if not query:
        return None

    # 1. Try OpenAlex Search
    try:
        oa_url = f"https://api.openalex.org/works?search={urllib.parse.quote(query)}&per-page=3"
        req = urllib.request.Request(oa_url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                results = json.loads(resp.read().decode("utf-8")).get("results", [])
                for item in results:
                    r_title = item.get("title")
                    if title and compute_title_similarity(title, r_title) >= 0.72:
                        r_authors = [
                            a.get("author", {}).get("display_name", "")
                            for a in item.get("authorships", [])
                            if a.get("author", {}).get("display_name")
                        ]
                        src = (item.get("primary_location") or {}).get("source") or {}
                        return {
                            "source": "OpenAlex Search",
                            "doi": (item.get("doi") or "").replace("https://doi.org/", "") or None,
                            "title": r_title,
                            "authors": r_authors,
                            "year": str(item.get("publication_year")) if item.get("publication_year") else None,
                            "journal": src.get("display_name"),
                            "abstract": _reconstruct_openalex_abstract(item.get("abstract_inverted_index")),
                            "url": item.get("doi"),
                        }
    except Exception:
        pass

    # 2. Try Crossref Bibliographic Query
    try:
        q_full = f"{query} {' '.join(_extract_surnames(authors or [])[:2])} {year or ''}".strip()
        cr_url = f"https://api.crossref.org/works?query.bibliographic={urllib.parse.quote(q_full)}&rows=3"
        req = urllib.request.Request(cr_url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                items = json.loads(resp.read().decode("utf-8")).get("message", {}).get("items", [])
                for msg in items:
                    r_title = (msg.get("title") or [None])[0]
                    if title and compute_title_similarity(title, r_title) >= 0.72:
                        r_authors = [
                            f"{a.get('family', '')}, {a.get('given', '')}".strip(", ")
                            for a in msg.get("author", [])
                            if a.get("family")
                        ]
                        pub = msg.get("published-print") or msg.get("published-online") or msg.get("issued") or {}
                        dp = pub.get("date-parts", [[]])
                        r_year = str(dp[0][0]) if dp and dp[0] else None
                        return {
                            "source": "Crossref Search",
                            "doi": msg.get("DOI"),
                            "title": r_title,
                            "authors": r_authors,
                            "year": r_year,
                            "journal": (msg.get("container-title") or [None])[0],
                            "abstract": re.sub(r"<[^>]+>", "", msg.get("abstract") or "").strip() or None,
                            "url": msg.get("URL"),
                        }
    except Exception:
        pass

    # 3. Try Semantic Scholar Search
    try:
        ss_url = (
            f"https://api.semanticscholar.org/graph/v1/paper/search?"
            f"query={urllib.parse.quote(query)}&limit=3&fields=title,authors,year,venue,externalIds,abstract"
        )
        req = urllib.request.Request(ss_url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                items = json.loads(resp.read().decode("utf-8")).get("data", [])
                for item in items:
                    r_title = item.get("title")
                    if title and compute_title_similarity(title, r_title) >= 0.72:
                        return {
                            "source": "Semantic Scholar",
                            "doi": (item.get("externalIds") or {}).get("DOI"),
                            "title": r_title,
                            "authors": [a.get("name", "") for a in item.get("authors", [])],
                            "year": str(item.get("year")) if item.get("year") else None,
                            "journal": item.get("venue") or None,
                            "abstract": item.get("abstract"),
                            "url": None,
                        }
    except Exception:
        pass

    # 4. Try PubMed E-utilities (Tier B) for biomedical/general indexed papers
    pubmed_hit = fetch_pubmed_by_query(query, timeout=timeout)
    if pubmed_hit:
        return pubmed_hit

    return None


def fetch_pubmed_by_query(title: str, timeout: int = 8) -> Optional[Dict[str, Any]]:
    """Query NCBI PubMed E-utilities by title when applicable."""
    if not title or len(title.strip()) < 10:
        return None
    try:
        es_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
            f"db=pubmed&retmode=json&retmax=3&term={urllib.parse.quote(title.strip())}"
        )
        req = urllib.request.Request(es_url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            ids = json.loads(resp.read().decode("utf-8")).get("esearchresult", {}).get("idlist", [])
        if not ids:
            return None

        sum_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?"
            f"db=pubmed&retmode=json&id={','.join(ids[:3])}"
        )
        req2 = urllib.request.Request(sum_url, headers=HEADERS)
        with urllib.request.urlopen(req2, timeout=timeout) as resp2:
            if resp2.status != 200:
                return None
            result = json.loads(resp2.read().decode("utf-8")).get("result", {})
        for pid in ids[:3]:
            rec = result.get(pid)
            if not isinstance(rec, dict):
                continue
            r_title = rec.get("title")
            if compute_title_similarity(title, r_title) >= 0.72:
                authors = [a.get("name", "") for a in rec.get("authors", []) if a.get("name")]
                pubdate = rec.get("pubdate", "")
                ym = re.search(r"\b((?:18|19|20)\d{2})\b", pubdate)
                doi = None
                for aid in rec.get("articleids", []):
                    if aid.get("idtype") == "doi":
                        doi = aid.get("value")
                        break
                return {
                    "source": "PubMed",
                    "doi": doi,
                    "title": r_title,
                    "authors": authors,
                    "year": ym.group(1) if ym else None,
                    "journal": rec.get("fulljournalname") or rec.get("source"),
                    "volume": rec.get("volume") or None,
                    "issue": rec.get("issue") or None,
                    "pages": rec.get("pages") or None,
                    "abstract": None,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pid}/",
                }
    except Exception:
        return None
    return None
