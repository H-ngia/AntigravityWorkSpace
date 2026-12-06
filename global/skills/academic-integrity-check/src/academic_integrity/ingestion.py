"""Document ingestion preserving pages, paragraphs, sections, equations, citations, figures, and tables."""
import json
import os
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .models import DocumentChunk, ParsedDocument
from .security import sanitize_untrusted_text, validate_input_path

_EQ_PATTERN = re.compile(r"(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$|\\begin\{equation\*?\}[\s\S]+?\\end\{equation\*?\})")
_CIT_PATTERN = re.compile(r"(\[[0-9,\s\-]+\]|\\cite[a-zA-Z]*\{[^}]+\}|\([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?,?\s*\d{4}[a-z]?\))")
_FIG_CAP_PATTERN = re.compile(r"^(?:Figure|Fig\.?)\s+\d+[:.\s].+", re.IGNORECASE)
_TBL_CAP_PATTERN = re.compile(r"^(?:Table|Tab\.?)\s+\d+[:.\s].+", re.IGNORECASE)


def _extract_meta(text: str) -> Dict[str, Any]:
    return {
        "equations": _EQ_PATTERN.findall(text),
        "citations": _CIT_PATTERN.findall(text),
    }


def _parse_plain_or_md(text: str, source_path: str, fmt: str) -> ParsedDocument:
    clean = sanitize_untrusted_text(text)
    lines = clean.splitlines()
    title = Path(source_path).stem
    current_section = "Body"
    chunks: List[DocumentChunk] = []
    figures: List[Dict[str, Any]] = []
    tables: List[Dict[str, Any]] = []
    all_eqs: List[str] = []
    refs_raw: List[str] = []

    buf: List[str] = []
    para_idx = 0
    in_refs = False

    def flush_buf() -> None:
        nonlocal para_idx
        if not buf:
            return
        para = "\n".join(buf).strip()
        buf.clear()
        if not para:
            return
        if in_refs:
            refs_raw.extend([ln.strip() for ln in para.splitlines() if ln.strip()])
        meta = _extract_meta(para)
        all_eqs.extend(meta["equations"])
        if _FIG_CAP_PATTERN.match(para):
            figures.append({"caption": para, "section": current_section, "paragraph_index": para_idx})
        if _TBL_CAP_PATTERN.match(para):
            tables.append({"caption": para, "section": current_section, "paragraph_index": para_idx})
        chunks.append(
            DocumentChunk(
                chunk_id=f"p_{para_idx:04d}",
                text=para,
                page=None,
                paragraph_index=para_idx,
                section=current_section,
                equations=meta["equations"],
                citations=meta["citations"],
            )
        )
        para_idx += 1

    for ln in lines:
        s = ln.strip()
        if s.startswith("# ") and title == Path(source_path).stem:
            title = s[2:].strip()
        if re.match(r"^#{1,4}\s+", s) or re.match(r"^\\(?:section|subsection)\*?\{", s):
            flush_buf()
            sec = re.sub(r"^#{1,4}\s+", "", s)
            sec = re.sub(r"^\\(?:section|subsection)\*?\{([^}]*)\}.*", r"\1", sec).strip()
            current_section = sec or current_section
            in_refs = any(k in current_section.lower() for k in ("reference", "bibliography", "tài liệu tham khảo"))
            continue
        if not s:
            flush_buf()
        else:
            buf.append(ln)
    flush_buf()

    return ParsedDocument(
        source_path=source_path,
        file_format=fmt,
        title=title,
        chunks=chunks,
        references_raw=refs_raw,
        figures=figures,
        tables=tables,
        equations=all_eqs,
    )


def _parse_pdf(path: Path, ocr_fn: Optional[Callable[[bytes], str]] = None) -> ParsedDocument:
    import fitz  # PyMuPDF

    doc = fitz.open(str(path))
    chunks: List[DocumentChunk] = []
    figures: List[Dict[str, Any]] = []
    tables: List[Dict[str, Any]] = []
    all_eqs: List[str] = []
    para_idx = 0
    title = (doc.metadata or {}).get("title") or path.stem

    for page_num, page in enumerate(doc, start=1):
        txt = page.get_text("text") or ""
        if not txt.strip() and ocr_fn is not None:
            pix = page.get_pixmap(dpi=150)
            txt = ocr_fn(pix.tobytes("png"))
        txt = sanitize_untrusted_text(txt)
        for para in [p.strip() for p in re.split(r"\n\s*\n", txt) if p.strip()]:
            meta = _extract_meta(para)
            all_eqs.extend(meta["equations"])
            if _FIG_CAP_PATTERN.match(para):
                figures.append({"caption": para, "page": page_num, "paragraph_index": para_idx})
            if _TBL_CAP_PATTERN.match(para):
                tables.append({"caption": para, "page": page_num, "paragraph_index": para_idx})
            chunks.append(
                DocumentChunk(
                    chunk_id=f"p_{para_idx:04d}",
                    text=para,
                    page=page_num,
                    paragraph_index=para_idx,
                    section=f"Page {page_num}",
                    equations=meta["equations"],
                    citations=meta["citations"],
                )
            )
            para_idx += 1
    doc.close()
    return ParsedDocument(
        source_path=str(path),
        file_format="pdf",
        title=title,
        chunks=chunks,
        figures=figures,
        tables=tables,
        equations=all_eqs,
    )


def _parse_docx(path: Path) -> ParsedDocument:
    import docx

    d = docx.Document(str(path))
    chunks: List[DocumentChunk] = []
    figures: List[Dict[str, Any]] = []
    tables: List[Dict[str, Any]] = []
    all_eqs: List[str] = []
    refs_raw: List[str] = []
    current_section = "Body"
    in_refs = False
    para_idx = 0

    for p in d.paragraphs:
        txt = sanitize_untrusted_text(p.text or "").strip()
        if not txt:
            continue
        style_name = (p.style.name or "").lower() if p.style else ""
        if "heading" in style_name:
            current_section = txt
            in_refs = any(k in txt.lower() for k in ("reference", "bibliography"))
            continue
        if in_refs:
            refs_raw.append(txt)
        meta = _extract_meta(txt)
        all_eqs.extend(meta["equations"])
        if _FIG_CAP_PATTERN.match(txt):
            figures.append({"caption": txt, "section": current_section, "paragraph_index": para_idx})
        if _TBL_CAP_PATTERN.match(txt):
            tables.append({"caption": txt, "section": current_section, "paragraph_index": para_idx})
        chunks.append(
            DocumentChunk(
                chunk_id=f"p_{para_idx:04d}",
                text=txt,
                page=None,
                paragraph_index=para_idx,
                section=current_section,
                equations=meta["equations"],
                citations=meta["citations"],
            )
        )
        para_idx += 1

    for t_idx, tbl in enumerate(d.tables):
        tables.append({"table_index": t_idx, "rows": len(tbl.rows), "cols": len(tbl.columns)})

    return ParsedDocument(
        source_path=str(path),
        file_format="docx",
        title=path.stem,
        chunks=chunks,
        references_raw=refs_raw,
        figures=figures,
        tables=tables,
        equations=all_eqs,
    )


def ingest_document(file_path: str, ocr_fn: Optional[Callable[[bytes], str]] = None) -> ParsedDocument:
    """Ingest PDF, DOCX, LaTeX, Markdown, TXT, BibTeX, RIS, or CSL-JSON safely."""
    path = validate_input_path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        return _parse_pdf(path, ocr_fn=ocr_fn)
    if ext == ".docx":
        return _parse_docx(path)
    if ext in {".md", ".txt", ".tex"}:
        text = path.read_text(encoding="utf-8", errors="replace")
        return _parse_plain_or_md(text, str(path), ext.lstrip("."))
    if ext in {".bib", ".ris", ".json"}:
        text = sanitize_untrusted_text(path.read_text(encoding="utf-8", errors="replace"))
        return ParsedDocument(
            source_path=str(path),
            file_format=ext.lstrip("."),
            title=path.stem,
            chunks=[DocumentChunk(chunk_id="bib_0000", text=text, paragraph_index=0, section="Bibliography")],
            references_raw=[text] if ext != ".json" else [json.dumps(json.loads(text), ensure_ascii=False)],
        )
    raise ValueError(f"Unsupported extension: {ext}")
