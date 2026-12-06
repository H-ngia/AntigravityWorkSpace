"""Citation and Reference Audit Module.
Cross-examines in-text citations against the References list.
Verifies DOIs, titles, and publication years using the CrossRef Public REST API.
Detects orphan citations, dangling references, and hallucinated/fabricated citations.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

_script_dir = Path(__file__).resolve().parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

try:
    from .utils import (
        extract_in_text_citations,
        extract_references_section,
        parse_sections,
    )
except (ImportError, ValueError):
    from utils import (
        extract_in_text_citations,
        extract_references_section,
        parse_sections,
    )


def verify_doi_crossref(doi: str, timeout: int = 6) -> Tuple[bool, Optional[str], Optional[str]]:
    """Query CrossRef Public REST API to verify if a DOI exists and fetch its metadata.
    Returns: (is_valid, fetched_title, fetched_year).
    """
    clean_doi = doi.strip().rstrip(".,;")
    # Strip URL prefix if present
    clean_doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", clean_doi)

    url = f"https://api.crossref.org/works/{urllib.parse.quote(clean_doi)}"
    headers = {
        "User-Agent": "PROPCON-AcademicIntegrityChecker/1.0 (mailto:propcon-audit@local)",
        "Accept": "application/json",
    }

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            if response.status == 200:
                data = json.loads(response.read().decode("utf-8"))
                message = data.get("message", {})
                title_list = message.get("title", [])
                title = title_list[0] if title_list else "Unknown Title"
                published = message.get("published-print", {}) or message.get("published-online", {})
                date_parts = published.get("date-parts", [[]])
                year = str(date_parts[0][0]) if date_parts and date_parts[0] else None
                return True, title, year
    except urllib.error.HTTPError as e:
        if e.code == 404:
            # DOI definitely not found in CrossRef registry -> Hallucinated / Fabricated or invalid
            return False, "404 Not Found (DOI does not exist in CrossRef)", None
        return False, f"HTTP Error {e.code}", None
    except Exception as e:
        return False, f"Connection Error: {str(e)}", None

    return False, "Unknown Error", None


class CitationAuditor:
    """Performs cross-referencing and live DOI validation of academic citations."""

    def __init__(self, check_online_doi: bool = True):
        self.check_online_doi = check_online_doi

    def audit(self, manuscript_text: str) -> List[Dict[str, Any]]:
        """Audit citations in the manuscript.
        Returns a list of structured findings.
        """
        findings: List[Dict[str, Any]] = []
        finding_id = 1

        # 1. Parse sections and exclude References section when gathering in-text citations
        sections = parse_sections(manuscript_text)
        body_text_parts = []
        ref_text_raw = ""

        for sname, scontent in sections.items():
            if any(term in sname.lower() for term in ["reference", "tài liệu tham khảo", "bibliography"]):
                ref_text_raw += "\n" + scontent
            else:
                body_text_parts.append(scontent)

        body_text = "\n\n".join(body_text_parts)

        # Extract in-text citations
        in_text_citations = extract_in_text_citations(body_text)

        # Extract references section items
        _, ref_items = extract_references_section(manuscript_text)

        # Build reference lookup
        ref_id_map: Dict[str, Dict[str, Any]] = {item["id"]: item for item in ref_items}
        cited_ref_ids: Set[str] = set()

        # Check 1: In-text citations vs Reference entries (Orphan citations)
        for cite in in_text_citations:
            if cite.isdigit():
                if cite in ref_id_map:
                    cited_ref_ids.add(cite)
                else:
                    findings.append({
                        "id": f"CIT-{finding_id:03d}",
                        "citation_reference": f"[{cite}]",
                        "issue": f"Trích dẫn mồ côi (Orphan Citation): Trích dẫn [{cite}] xuất hiện trong thân bài nhưng không có mục tương ứng trong danh mục References.",
                        "verification_status": "Missing in References",
                        "action": "Bắt buộc bổ sung tài liệu tham khảo cho trích dẫn này hoặc điều chỉnh lại số thứ tự trích dẫn.",
                    })
                    finding_id += 1
            else:
                # Author-year citation: match author and year in ref_items
                matched = False
                for ref in ref_items:
                    ref_raw_lower = ref["raw"].lower()
                    # e.g. "Nguyen et al., 2023" -> check "nguyen" and "2023"
                    cite_words = re.findall(r"[a-zA-Z]+|\d{4}", cite.lower())
                    if any(w in ref_raw_lower for w in cite_words if len(w) > 3):
                        matched = True
                        cited_ref_ids.add(ref["id"])
                        break
                if not matched:
                    findings.append({
                        "id": f"CIT-{finding_id:03d}",
                        "citation_reference": f"({cite})",
                        "issue": f"Trích dẫn tác giả-năm '{cite}' không tìm thấy mục tương ứng trong danh mục References.",
                        "verification_status": "Missing in References",
                        "action": "Bổ sung nguồn tương ứng vào danh mục References.",
                    })
                    finding_id += 1

        # Check 2: Dangling references (Present in References, but never cited in body)
        for ref in ref_items:
            rid = ref["id"]
            if rid not in cited_ref_ids:
                # Double-check if the raw string or author is mentioned anywhere in body_text
                is_mentioned = False
                author_guess = ref["raw"].split(",")[0].strip() if "," in ref["raw"] else ""
                if author_guess and len(author_guess) > 3 and author_guess.lower() in body_text.lower():
                    is_mentioned = True

                if not is_mentioned:
                    ref_snippet = ref["raw"][:100] + "..." if len(ref["raw"]) > 100 else ref["raw"]
                    findings.append({
                        "id": f"CIT-{finding_id:03d}",
                        "citation_reference": f"Reference [{rid}]: {ref_snippet}",
                        "issue": f"Tài liệu tham khảo treo (Dangling Reference): Mục [{rid}] có trong danh mục nhưng không được trích dẫn ở bất cứ đâu trong thân bài.",
                        "verification_status": "Unreferenced in Body",
                        "action": "Trích dẫn tài liệu này tại đoạn văn phù hợp hoặc xóa bỏ khỏi danh mục References.",
                    })
                    finding_id += 1

        # Check 3: DOI Verification via CrossRef REST API
        for ref in ref_items:
            rid = ref["id"]
            doi = ref.get("doi")
            ref_snippet = ref["raw"][:90] + "..." if len(ref["raw"]) > 90 else ref["raw"]

            if not doi:
                # No DOI provided
                continue

            if self.check_online_doi:
                is_valid, fetched_title, fetched_year = verify_doi_crossref(doi)
                if not is_valid:
                    if "404" in str(fetched_title):
                        findings.append({
                            "id": f"CIT-{finding_id:03d}",
                            "citation_reference": f"[{rid}] DOI: {doi}",
                            "issue": f"DOI không tồn tại trên hệ thống CrossRef toàn cầu (Lỗi 404). Khả năng cao là DOI giả mạo hoặc do AI tự suy diễn (Hallucinated DOI).",
                            "verification_status": "Suspicious / Fake DOI (404)",
                            "action": "CRITICAL: Kiểm tra lại tài liệu gốc và thay thế bằng DOI chính thức, hoặc xóa bỏ DOI sai.",
                        })
                        finding_id += 1
                    else:
                        findings.append({
                            "id": f"CIT-{finding_id:03d}",
                            "citation_reference": f"[{rid}] DOI: {doi}",
                            "issue": f"Không thể xác minh DOI qua CrossRef: {fetched_title}",
                            "verification_status": "Unverified (Network/Service)",
                            "action": "Kiểm tra thủ công trên trình duyệt tại https://doi.org/" + doi,
                        })
                        finding_id += 1
                else:
                    # DOI is valid, check title congruence
                    local_title = ref.get("title") or ""
                    # If both titles exist, check keyword overlap
                    if local_title and len(local_title) > 10 and fetched_title:
                        local_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", local_title.lower()))
                        fetched_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", fetched_title.lower()))
                        overlap = local_words.intersection(fetched_words)
                        if not overlap and len(local_words) >= 3:
                            findings.append({
                                "id": f"CIT-{finding_id:03d}",
                                "citation_reference": f"[{rid}] DOI: {doi}",
                                "issue": f"Bất nhất thông tin thư mục: DOI trỏ tới bài báo '{fetched_title}', nhưng bản thảo ghi '{local_title}'.",
                                "verification_status": "Metadata Mismatch",
                                "action": "CRITICAL: Xác minh lại DOI thuộc về bài báo nào; tránh trích dẫn nhầm mã định danh.",
                            })
                            finding_id += 1

        return findings
