"""STEP 1 — Content Decomposition & Claim Registry Module.
Ingests documents (.pdf, .docx, .md, .tex, .bib, .txt) or raw text, computes SHA-256
file hashes for integrity tracking, splits content by sections, and decomposes prose
and equations into atomic, uniquely identified claims (CLM-001, CLM-002, ...).
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


CLAIM_CATEGORIES = (
    "factual",
    "scientific",
    "engineering",
    "numerical",
    "equation",
    "mathematical_derivation",
    "experimental_result",
    "cfd_simulation_result",
    "comparative",
    "literature_review",
    "historical",
    "definition",
    "methodological",
    "conclusion",
    "recommendation",
    "other",
)


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_text_from_source(source: str | Path, is_raw_text: bool = False) -> Tuple[str, str, str]:
    """Read document content and detect document type and SHA-256 hash.
    Returns (text, document_type, sha256_or_na).
    """
    if is_raw_text:
        text = str(source)
        text_hash = hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()
        return text, "raw_text", text_hash

    p = Path(source)
    if not p.exists():
        raise FileNotFoundError(f"Input file not found: {source}")

    file_hash = compute_sha256(p)
    suffix = p.suffix.lower()

    if suffix == ".pdf":
        import pymupdf
        doc = pymupdf.open(str(p))
        pages = []
        for idx, page in enumerate(doc, start=1):
            pages.append(f"<!-- Page {idx} -->\n{page.get_text('text')}")
        doc.close()
        return "\n\n".join(pages), "pdf", file_hash

    if suffix == ".docx":
        import docx
        doc = docx.Document(str(p))
        lines: List[str] = []
        for para in doc.paragraphs:
            txt = para.text.strip()
            if not txt:
                continue
            sname = para.style.name.lower() if para.style else ""
            if "heading 1" in sname:
                lines.append(f"# {txt}")
            elif "heading 2" in sname:
                lines.append(f"## {txt}")
            elif "heading 3" in sname:
                lines.append(f"### {txt}")
            else:
                lines.append(txt)
        for tbl in doc.tables:
            lines.append("[TABLE]")
            for row in tbl.rows:
                lines.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))
            lines.append("[/TABLE]")
        return "\n\n".join(lines), "docx", file_hash

    if suffix == ".bib":
        return p.read_text(encoding="utf-8", errors="replace"), "bibtex", file_hash

    if suffix == ".tex":
        raw = p.read_text(encoding="utf-8", errors="replace")
        raw = re.sub(r"(?<!\\)%.*$", "", raw, flags=re.MULTILINE)
        raw = re.sub(r"\\section\*?\{([^}]+)\}", r"# \1", raw)
        raw = re.sub(r"\\subsection\*?\{([^}]+)\}", r"## \1", raw)
        raw = re.sub(r"\\subsubsection\*?\{([^}]+)\}", r"### \1", raw)
        return raw, "latex", file_hash

    doc_type = "markdown" if suffix in (".md", ".markdown") else "text"
    return p.read_text(encoding="utf-8", errors="replace"), doc_type, file_hash


def split_into_sections(text: str) -> List[Tuple[str, str]]:
    """Split text into ordered (section_name, section_body) tuples."""
    sections: List[Tuple[str, List[str]]] = []
    current_name = "Preamble"
    current_lines: List[str] = []

    header_re = re.compile(r"^(#{1,4})\s+(.+)$")
    num_header_re = re.compile(r"^(\d+(?:\.\d+)?)\.\s+([A-ZÀ-Ỹ][A-Za-zÀ-ỹ0-9\s,&:/()-]{2,70})$")

    for line in text.splitlines():
        s = line.strip()
        m_md = header_re.match(s)
        m_num = num_header_re.match(s)
        is_upper_heading = (
            s.isupper()
            and 3 <= len(s) <= 60
            and not s.startswith("[")
            and not re.search(r"[=;{}]", s)
        )
        if m_md:
            if current_lines:
                sections.append((current_name, current_lines))
            current_name = m_md.group(2).strip()
            current_lines = []
        elif m_num:
            if current_lines:
                sections.append((current_name, current_lines))
            current_name = s
            current_lines = []
        elif is_upper_heading:
            if current_lines:
                sections.append((current_name, current_lines))
            current_name = s
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_name, current_lines))

    return [(name, "\n".join(lines).strip()) for name, lines in sections if "\n".join(lines).strip()]


def _split_sentences_preserving_math(text: str) -> List[str]:
    """Split prose into sentences and standalone equation lines."""
    abbrevs = [
        "Fig.", "Figs.", "Eq.", "Eqs.", "Ref.", "Refs.", "i.e.", "e.g.",
        "et al.", "vs.", "approx.", "cf.", "vol.", "no.", "pp.", "Dr.", "Prof.",
        "Sec.", "Res.", "No.",
    ]
    protected = text
    for idx, abbr in enumerate(abbrevs):
        token = f"__ABBR{idx}__"
        protected = protected.replace(abbr, token)
        protected = protected.replace(abbr.lower(), token.lower())

    protected = re.sub(r"(\d+)\.(\d+)", r"\1__DEC__\2", protected)
    protected = re.sub(r"([A-Z])\.([A-Z])", r"\1__INIT__\2", protected)

    # First separate display equations $$...$$ or standalone lines with '='
    chunks: List[str] = []
    for para in re.split(r"\n{2,}", protected):
        p = para.strip()
        if not p:
            continue
        if p.startswith("$$") or p.startswith("\\begin{equation") or p.startswith("[TABLE]"):
            chunks.append(p)
        else:
            sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9À-Ỹ`$\(\[])", p.replace("\n", " "))
            chunks.extend(sents)

    restored_list: List[str] = []
    for c in chunks:
        r = c.replace("__DEC__", ".").replace("__INIT__", ".")
        for idx, abbr in enumerate(abbrevs):
            r = r.replace(f"__ABBR{idx}__", abbr)
            r = r.replace(f"__abbr{idx}__", abbr.lower())
        r = r.strip()
        if len(r) >= 4:
            restored_list.append(r)
    return restored_list


def extract_citation_markers(sentence: str) -> List[str]:
    """Extract inline citation markers present in a single sentence/claim."""
    markers: List[str] = []
    # Numerical: [1], [1, 2], [1-3]
    for m in re.findall(r"\[([0-9\s,\-–]+)\]", sentence):
        for part in re.split(r"[,\s]+", m.strip()):
            if not part:
                continue
            part_norm = part.replace("–", "-")
            if "-" in part_norm:
                try:
                    a, b = part_norm.split("-", 1)
                    for n in range(int(a), int(b) + 1):
                        markers.append(f"[{n}]")
                except ValueError:
                    markers.append(f"[{part}]")
            elif part_norm.isdigit():
                markers.append(f"[{int(part_norm)}]")

    # Author-year: (Lovibond et al., 2023), [Glauert, 1935], Lovibond et al. (2023)
    for ay in re.findall(
        r"[\(\[]([A-ZÀ-Ỹ][A-Za-zÀ-ỹ\-]+(?:\s+(?:et al\.?|and|&)\s+[A-ZÀ-Ỹ][A-Za-zÀ-ỹ\-]+|\s+et al\.?)?,\s*(?:19|20)\d{2}[a-z]?)[\)\]]",
        sentence,
    ):
        markers.append(f"({ay.strip()})")

    for ay_narrative in re.findall(
        r"\b([A-ZÀ-Ỹ][A-Za-zÀ-ỹ\-]+(?:\s+et al\.?)?)\s*\(((?:19|20)\d{2}[a-z]?)\)",
        sentence,
    ):
        markers.append(f"({ay_narrative[0].strip()}, {ay_narrative[1]})")

    return list(dict.fromkeys(markers))


def classify_claim(sentence: str, section_name: str, citations: List[str]) -> str:
    """Classify an atomic statement into one of the 16 canonical categories."""
    low = sentence.lower()
    sec_low = section_name.lower()

    if sentence.startswith("$$") or re.search(r"\b(?:J|K_T|K_Q|KT|KQ|eta_0|eta0|C_f|Cf|F|Re)\s*=", sentence):
        return "equation"
    if re.search(r"(?:deriving|substituting|rearranging|integrating|from eq\.|suy ra|biến đổi)", low) and "=" in sentence:
        return "mathematical_derivation"
    if any(k in low for k in ["is defined as", "denotes the", "refers to", "được định nghĩa là", "ký hiệu là"]):
        return "definition"
    if any(k in low for k in ["cfd", "rans", "k-omega", "sst", "poly-hexcore", "mesh", "residual", "y+", "fluent", "mrf", "gci"]):
        return "cfd_simulation_result"
    if any(k in low for k in ["wind-tunnel", "wind tunnel", "model-basin", "towing tank", "experimental measurement", "bể thử", "hầm gió", "thực nghiệm đo"]):
        return "experimental_result"
    if any(k in sec_low for k in ["conclusion", "kết luận"]) or any(k in low for k in ["in conclusion", "this study concludes", "kết luận rằng", "prove optimal"]):
        return "conclusion"
    if any(k in sec_low for k in ["recommendation", "future", "kiến nghị"]) or any(k in low for k in ["recommend", "future work", "should be", "cần bổ sung", "khuyến nghị"]):
        return "recommendation"
    if any(k in low for k in ["higher than", "lower than", "outperforms", "compared to", "compared with", "reduces", "improvement over", "vượt trội", "so với"]):
        return "comparative"
    if re.search(r"\d+(?:\.\d+)?\s*(?:%|mm|m/s|kg/m|rpm|pa|n\b|hours?|days?|minutes?|seconds?)", low):
        return "numerical"
    if any(k in low for k in ["originally formulated", "historically", "developed in 19", "since 19", "in 1929", "in 1935"]):
        return "historical"
    if citations or any(k in sec_low for k in ["literature", "related work", "tổng quan"]):
        return "literature_review"
    if any(k in sec_low for k in ["method", "formulation", "phương pháp"]) or any(k in low for k in ["pipeline", "algorithm", "procedure", "boundary condition", "bemt", "lofting"]):
        return "methodological"
    if any(k in low for k in ["propeller", "cad", "step", "iges", "b-spline", "chord", "blade"]):
        return "engineering"
    if any(k in low for k in ["conservation", "momentum", "hydrodynamic", "cavitation", "viscosity", "turbulence"]):
        return "scientific"
    if re.search(r"\d{4}|%", low):
        return "factual"
    return "other"


def decompose_document(
    text: str,
    section_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Decompose document text into uniquely identified atomic claims (CLM-001...)."""
    sections = split_into_sections(text)
    claims: List[Dict[str, Any]] = []
    idx = 1

    for sec_name, sec_body in sections:
        if any(r in sec_name.lower() for r in ["reference", "bibliography", "tài liệu tham khảo"]):
            continue
        if section_filter and section_filter.lower() not in sec_name.lower():
            continue
        if sec_name.lower() == "keywords":
            continue

        sentences = _split_sentences_preserving_math(sec_body)
        for sent in sentences:
            if sent.startswith("<!-- Page"):
                continue
            if sent.startswith("[TABLE]") or sent.startswith("[/TABLE]"):
                # Keep table rows only if they contain numerical data
                if "|" not in sent:
                    continue
            if sent.lower().startswith("keywords:"):
                continue
            if len(sent) < 8:
                continue

            cits = extract_citation_markers(sent)
            cat = classify_claim(sent, sec_name, cits)
            claims.append({
                "claim_id": f"CLM-{idx:03d}",
                "category": cat,
                "location": sec_name,
                "raw_text": sent,
                "citations": cits,
                "verification_status": "UNVERIFIABLE",
                "evidence": [],
                "notes": "",
            })
            idx += 1

    return claims
