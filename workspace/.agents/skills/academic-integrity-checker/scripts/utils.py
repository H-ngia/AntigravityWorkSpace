"""Utility functions for document parsing, text normalization, and citation extraction.
Supports Markdown (.md), Word (.docx), plain text (.txt), and LaTeX (.tex).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def read_document_file(file_path: str | Path) -> str:
    """Read document text from various file formats (.md, .docx, .txt, .tex)."""
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Manuscript file not found: {file_path}")

    suffix = p.suffix.lower()
    if suffix in [".md", ".markdown", ".txt"]:
        return p.read_text(encoding="utf-8", errors="replace")
    elif suffix == ".docx":
        return read_docx_file(p)
    elif suffix == ".tex":
        return read_tex_file(p)
    else:
        # Fallback to UTF-8 text read
        return p.read_text(encoding="utf-8", errors="replace")


def read_docx_file(file_path: Path) -> str:
    """Extract plain text from a Word .docx document using python-docx."""
    try:
        import docx
    except ImportError:
        raise ImportError("python-docx is required to parse .docx files. Install via `pip install python-docx`.")

    doc = docx.Document(str(file_path))
    lines: List[str] = []

    # Process paragraphs
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        # Convert heading styles to markdown style headings if possible
        style_name = para.style.name.lower() if para.style else ""
        if "heading 1" in style_name:
            lines.append(f"# {text}")
        elif "heading 2" in style_name:
            lines.append(f"## {text}")
        elif "heading 3" in style_name:
            lines.append(f"### {text}")
        elif "heading 4" in style_name:
            lines.append(f"#### {text}")
        else:
            lines.append(text)

    # Process tables
    for table in doc.tables:
        lines.append("\n[TABLE]")
        for row in table.rows:
            row_cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
            lines.append(" | ".join(row_cells))
        lines.append("[END TABLE]\n")

    return "\n\n".join(lines)


def read_tex_file(file_path: Path) -> str:
    """Extract text from a LaTeX .tex file with light command stripping."""
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    # Strip comments
    raw = re.sub(r"(?<!\\)%.*$", "", raw, flags=re.MULTILINE)
    # Convert section commands to markdown headers
    raw = re.sub(r"\\section\*?\{([^}]+)\}", r"# \1", raw)
    raw = re.sub(r"\\subsection\*?\{([^}]+)\}", r"## \1", raw)
    raw = re.sub(r"\\subsubsection\*?\{([^}]+)\}", r"### \1", raw)
    return raw


def parse_sections(content: str) -> Dict[str, str]:
    """Parse text into logical sections based on markdown headers or standard section names.
    Returns a dictionary of {section_title: section_content}.
    """
    sections: Dict[str, List[str]] = {}
    current_section = "Header / Preamble"
    sections[current_section] = []

    lines = content.splitlines()
    header_regex = re.compile(r"^(#{1,4})\s+(.+)$")

    for line in lines:
        match = header_regex.match(line.strip())
        if match:
            current_section = match.group(2).strip()
            # Clean up number prefixes like "1. Introduction" -> "Introduction"
            if current_section not in sections:
                sections[current_section] = []
        else:
            # Check for uppercase standalone headers without # (e.g. REFERENCES, INTRODUCTION)
            stripped = line.strip()
            if stripped.isupper() and len(stripped) < 40 and len(stripped.split()) <= 4:
                current_section = stripped.title()
                if current_section not in sections:
                    sections[current_section] = []
            else:
                sections[current_section].append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items() if "\n".join(v).strip()}


def split_sentences(text: str) -> List[str]:
    """Split text into sentences while respecting common scientific abbreviations.
    E.g., Fig., Eq., Ref., i.e., e.g., al., vs., approx., etc.
    """
    if not text.strip():
        return []

    # Protect abbreviations by temporarily replacing period with a sentinel
    abbrevs = [
        "Fig.", "Eq.", "Ref.", "Refs.", "i.e.", "e.g.", "et al.", "vs.",
        "approx.", "cf.", "vol.", "no.", "pp.", "Dr.", "Prof.", "sec.", "Sec."
    ]
    protected = text
    for i, abbr in enumerate(abbrevs):
        token = f"__ABBR_{i}__"
        protected = protected.replace(abbr, token)
        protected = protected.replace(abbr.lower(), token.lower())

    # Protect numbers with decimals (e.g., 3.14, 0.50c)
    protected = re.sub(r"(\d+)\.(\d+)", r"\1__DECIMAL__\2", protected)

    # Split on terminal punctuation followed by whitespace or end of line
    raw_sentences = re.split(r"(?<=[.!?])\s+", protected)

    sentences: List[str] = []
    for s in raw_sentences:
        # Restore sentinels
        restored = s.replace("__DECIMAL__", ".")
        for i, abbr in enumerate(abbrevs):
            restored = restored.replace(f"__ABBR_{i}__", abbr)
            restored = restored.replace(f"__abbr_{i}__", abbr.lower())
        restored = restored.strip()
        if len(restored) > 5 and not restored.startswith("#"):
            sentences.append(restored)

    return sentences


def extract_in_text_citations(text: str) -> List[str]:
    """Extract all in-text citations from text.
    Handles numerical brackets [1], [1, 2], [1-4] and author-year forms (Smith, 2020), (Le et al., 2022).
    """
    citations: List[str] = []

    # 1. Numerical citations: e.g. [1], [1, 3], [1-4]
    bracket_matches = re.findall(r"\[([0-9\s,\-]+)\]", text)
    for m in bracket_matches:
        parts = re.split(r"[,\s]+", m.strip())
        for part in parts:
            if not part:
                continue
            if "-" in part:
                # Range like 1-3
                try:
                    start_str, end_str = part.split("-", 1)
                    start, end = int(start_str), int(end_str)
                    for num in range(start, end + 1):
                        citations.append(str(num))
                except ValueError:
                    citations.append(part)
            else:
                try:
                    citations.append(str(int(part)))
                except ValueError:
                    pass

    # 2. Author-year citations: e.g., (Breslin and Andersen, 1994) or [Abbott and von Doenhoff, 1959]
    author_year_matches = re.findall(
        r"[\(\[]([A-Z][A-Za-z\s]+(?:et al\.?|and [A-Z][A-Za-z\s]+)?,\s*\d{4}[a-z]?)[\)\]]",
        text
    )
    for ay in author_year_matches:
        citations.append(ay.strip())

    return list(dict.fromkeys(citations))  # Preserve order, unique


def extract_references_section(content: str) -> Tuple[str, List[Dict[str, str]]]:
    """Find and parse the References / Bibliography section.
    Returns (section_text, parsed_reference_items).
    Each item contains {'id': str, 'raw': str, 'doi': Optional[str], 'title': Optional[str], 'year': Optional[str]}.
    """
    sections = parse_sections(content)
    ref_keys = [k for k in sections.keys() if any(
        term in k.lower() for term in ["reference", "tài liệu tham khảo", "bibliography", "literature cited"]
    )]

    if not ref_keys:
        return "", []

    ref_text = "\n\n".join([sections[k] for k in ref_keys])
    ref_items: List[Dict[str, str]] = []

    # Split references: either numbered [1] ..., 1. ..., or blank-line separated
    lines = ref_text.splitlines()
    current_entry = ""
    current_id = ""

    def flush_entry(eid: str, raw: str):
        if not raw.strip():
            return
        doi_match = re.search(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", raw)
        doi = doi_match.group(0).rstrip(".,;") if doi_match else None

        year_match = re.search(r"\b(19\d\d|20\d\d)\b", raw)
        year = year_match.group(0) if year_match else None

        # Rough title extraction: text inside quotes or between first and second period
        title = None
        quoted = re.search(r'["“]([^"”]+)["”]', raw)
        if quoted:
            title = quoted.group(1).strip()
        else:
            parts = raw.split(".")
            if len(parts) >= 2:
                title = parts[1].strip()

        ref_items.append({
            "id": eid,
            "raw": raw.strip(),
            "doi": doi,
            "year": year,
            "title": title
        })

    for line in lines:
        line_s = line.strip()
        if not line_s:
            continue

        # Check for start of new reference
        m_num_bracket = re.match(r"^\[(\d+)\]\s*(.*)$", line_s)
        m_num_dot = re.match(r"^(\d+)\.\s+(.*)$", line_s)
        m_author_year = re.match(r"^([A-Z][a-zA-Z\s]+(?:\([12]\d{3}\)|,\s*[12]\d{3}))\s*(.*)$", line_s)

        if m_num_bracket:
            if current_entry:
                flush_entry(current_id, current_entry)
            current_id = m_num_bracket.group(1)
            current_entry = m_num_bracket.group(2)
        elif m_num_dot:
            if current_entry:
                flush_entry(current_id, current_entry)
            current_id = m_num_dot.group(1)
            current_entry = m_num_dot.group(2)
        elif m_author_year and (not current_entry or len(current_entry) > 100):
            if current_entry:
                flush_entry(current_id, current_entry)
            current_id = str(len(ref_items) + 1)
            current_entry = line_s
        else:
            if current_entry:
                current_entry += " " + line_s
            else:
                current_id = str(len(ref_items) + 1)
                current_entry = line_s

    if current_entry:
        flush_entry(current_id, current_entry)

    return ref_text, ref_items
