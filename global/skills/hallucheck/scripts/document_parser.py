"""Structured Document Parser for `/hallucheck` v2.0.0.
Parses `.pdf`, `.docx`, `.md`, `.tex`, `.bib`, `.txt`, and raw text into
sections, numbered paragraphs, extracted tables, figure captions, and equations.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from .claim_registry import extract_text_from_source, split_into_sections
except (ImportError, ValueError):
    from claim_registry import extract_text_from_source, split_into_sections


def _parse_markdown_tables(text: str, section_name: str) -> List[Dict[str, Any]]:
    """Extract Markdown pipe tables and [TABLE]...[/TABLE] blocks into structured rows."""
    tables: List[Dict[str, Any]] = []
    lines = text.splitlines()
    i = 0
    tbl_idx = 1

    while i < len(lines):
        line = lines[i].strip()
        if line == "[TABLE]":
            block: List[str] = []
            i += 1
            while i < len(lines) and lines[i].strip() != "[/TABLE]":
                if lines[i].strip():
                    block.append(lines[i].strip())
                i += 1
            if block:
                headers = [c.strip() for c in block[0].split("|")]
                rows = [[c.strip() for c in r.split("|")] for r in block[1:]]
                tables.append({
                    "table_id": f"TBL-{tbl_idx:03d}",
                    "section": section_name,
                    "headers": headers,
                    "rows": rows,
                    "raw_text": "\n".join(block),
                })
                tbl_idx += 1
            i += 1
            continue

        if "|" in line and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}:?\s*\|", lines[i + 1].strip()):
            hdr_cells = [c.strip() for c in line.strip("|").split("|")]
            i += 2
            data_rows: List[List[str]] = []
            raw_lines = [line]
            while i < len(lines) and "|" in lines[i].strip():
                row_line = lines[i].strip()
                raw_lines.append(row_line)
                data_rows.append([c.strip() for c in row_line.strip("|").split("|")])
                i += 1
            tables.append({
                "table_id": f"TBL-{tbl_idx:03d}",
                "section": section_name,
                "headers": hdr_cells,
                "rows": data_rows,
                "raw_text": "\n".join(raw_lines),
            })
            tbl_idx += 1
            continue

        i += 1

    return tables


def _extract_figures(text: str, section_name: str) -> List[Dict[str, Any]]:
    """Extract figure captions and mentions (Figure N / Fig. N)."""
    figs: List[Dict[str, Any]] = []
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^(?:Figure|Fig\.?|Hình)\s+(\d+(?:\.\d+)?)\s*[:.\-—]\s*(.+)$", s, re.IGNORECASE)
        if m:
            figs.append({
                "figure_number": m.group(1),
                "section": section_name,
                "caption": m.group(2).strip(),
                "raw_text": s,
            })
    return figs


def _extract_equations(text: str, section_name: str) -> List[Dict[str, Any]]:
    """Extract display equations and inline symbolic equations."""
    eqs: List[Dict[str, Any]] = []
    seen = set()

    for m in re.finditer(r"\$\$([^$]+)\$\$|\\begin\{equation\*?\}(.*?)\\end\{equation\*?\}", text, re.DOTALL):
        expr = (m.group(1) or m.group(2) or "").strip()
        if expr and expr not in seen:
            seen.add(expr)
            eqs.append({"section": section_name, "expression": expr, "kind": "display"})

    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("|") or s.startswith("#"):
            continue
        for m in re.finditer(
            r"\b(?:K_?[TQ]|eta_?0|\\eta_?0|η_?0|J|C_?[pLTDP]|sigma|\\sigma|σ)\s*=\s*[^.;,\n]+",
            s,
        ):
            expr = m.group(0).strip()
            if ("/" in expr or re.search(r"[a-zA-Z\\]", expr.split("=", 1)[1])) and expr not in seen:
                seen.add(expr)
                eqs.append({"section": section_name, "expression": expr, "kind": "symbolic"})
    return eqs


def parse_document(
    source: str | Path,
    is_raw_text: bool = False,
    section_filter: Optional[str] = None,
) -> Dict[str, Any]:
    """Parse any supported document or text into rich structured elements."""
    raw_text, doc_type, sha256_hash = extract_text_from_source(source, is_raw_text=is_raw_text)
    sections_raw = split_into_sections(raw_text)

    structured_sections: List[Dict[str, Any]] = []
    all_tables: List[Dict[str, Any]] = []
    all_figures: List[Dict[str, Any]] = []
    all_equations: List[Dict[str, Any]] = []

    current_page: Optional[int] = 1 if doc_type == "pdf" else None
    tbl_offset = 0

    for sec_name, sec_body in sections_raw:
        if section_filter and section_filter.lower() not in sec_name.lower():
            continue

        paragraphs: List[Dict[str, Any]] = []
        para_idx = 1
        for block in re.split(r"\n{2,}", sec_body):
            b = block.strip()
            if not b:
                continue
            pm = re.search(r"<!--\s*Page\s+(\d+)\s*-->", b)
            if pm:
                current_page = int(pm.group(1))
                b_clean = re.sub(r"<!--\s*Page\s+\d+\s*-->", "", b).strip()
                if not b_clean:
                    continue
                b = b_clean
            paragraphs.append({
                "paragraph_index": para_idx,
                "text": b,
                "page": current_page,
            })
            para_idx += 1

        sec_tables = _parse_markdown_tables(sec_body, sec_name)
        for t in sec_tables:
            tbl_offset += 1
            t["table_id"] = f"TBL-{tbl_offset:03d}"
        all_tables.extend(sec_tables)
        all_figures.extend(_extract_figures(sec_body, sec_name))
        all_equations.extend(_extract_equations(sec_body, sec_name))

        structured_sections.append({
            "section": sec_name,
            "body": sec_body,
            "paragraphs": paragraphs,
        })

    return {
        "target_source": "<inline_prompt_or_text>" if is_raw_text else str(source),
        "raw_text": raw_text,
        "document_type": doc_type,
        "sha256": sha256_hash,
        "sections": structured_sections,
        "tables": all_tables,
        "figures": all_figures,
        "equations": all_equations,
    }
