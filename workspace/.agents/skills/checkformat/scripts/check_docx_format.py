# -*- coding: utf-8 -*-
"""
DOCX Equation & Math Format Checker + Native Word OMML Converter (/checkformat).

Kiểm tra toàn diện mọi file .docx (document, header, footer, footnotes, endnotes,
tables, captions, LOF/LOT, headings) để phát hiện công thức / ký hiệu toán học chưa được
chuyển sang native Word OMML (<m:oMath>) và hỗ trợ tự động chuyển đổi hàng loạt qua Pandoc
OMML mà không làm mất định dạng, tab stops (LOF/LOT), bảng #800000 hay font chuẩn.

Usage:
  python check_docx_format.py <file.docx> [--check] [--json]
  python check_docx_format.py <file.docx> --fix [--output <fixed.docx>] [--export-pdf]
"""

import argparse
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Optional

from lxml import etree

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XML_NS = "http://www.w3.org/XML/1998/namespace"

W_P = f"{{{W_NS}}}p"
W_R = f"{{{W_NS}}}r"
W_T = f"{{{W_NS}}}t"
W_RPR = f"{{{W_NS}}}rPr"
W_PPR = f"{{{W_NS}}}pPr"
W_PSTYLE = f"{{{W_NS}}}pStyle"
W_RSTYLE = f"{{{W_NS}}}rStyle"
W_RFONTS = f"{{{W_NS}}}rFonts"
W_COLOR = f"{{{W_NS}}}color"
W_SZ = f"{{{W_NS}}}sz"
W_SZCS = f"{{{W_NS}}}szCs"
W_B = f"{{{W_NS}}}b"
W_I = f"{{{W_NS}}}i"
W_VAL = f"{{{W_NS}}}val"
W_ASCII = f"{{{W_NS}}}ascii"
W_HANSI = f"{{{W_NS}}}hAnsi"
W_TC = f"{{{W_NS}}}tc"
W_SHD = f"{{{W_NS}}}shd"
W_FILL = f"{{{W_NS}}}fill"
M_OMATH = f"{{{M_NS}}}oMath"
M_OMATH_PARA = f"{{{M_NS}}}oMathPara"
M_R = f"{{{M_NS}}}r"
M_T = f"{{{M_NS}}}t"

def _resolve_pandoc_bin() -> str:
    import shutil
    candidates = [
        os.environ.get("PANDOC_BIN"),
        shutil.which("pandoc"),
        r"C:\Users\PC\AppData\Local\Temp\pandoc_extract\pandoc-3.1.11\pandoc.exe",
        r"C:\Program Files\Pandoc\pandoc.exe",
        r"C:\Users\PC\AppData\Local\Pandoc\pandoc.exe",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    try:
        doc_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Document"))
        if doc_dir not in sys.path:
            sys.path.insert(0, doc_dir)
        from common_docx_formatter import DEFAULT_PANDOC_BIN
        if DEFAULT_PANDOC_BIN and os.path.exists(DEFAULT_PANDOC_BIN):
            return DEFAULT_PANDOC_BIN
    except Exception:
        pass
    return "pandoc"


DEFAULT_PANDOC = _resolve_pandoc_bin()

SKIP_PARA_STYLES = {"Source Code", "SourceCode", "Code", "Verbatim"}
SKIP_RUN_STYLES = {"VerbatimChar", "SourceCode", "Code"}
SKIP_MONOSPACE_FONTS = {"Consolas", "Courier New", "Fira Code", "JetBrains Mono"}

# Ordered replacement rules: convert raw LaTeX delimiters first, then known pseudo-math tokens.
# Each entry maps regex -> function(match) -> latex_inner (without outer $).
RAW_DOLLAR_PAT = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$")
RAW_PAREN_MATH_PAT = re.compile(r"\\\((.+?)\\\)|\\\[(.+?)\\\]")

PSEUDO_TO_LATEX: List[Tuple[re.Pattern, callable]] = [
    # Explicit LaTeX commands outside math mode, e.g. \Delta K_T(%), \eta_0
    (re.compile(r"(?:\\Delta\s*K_T\s*\(\\%\)|\\Delta\s*K_T\s*\(%\)|delta\s+KT\s*\(%\))"), lambda m: r"\Delta K_T (\%)"),
    (re.compile(r"\bdelta\s+KT\b"), lambda m: r"\Delta K_T"),
    # Turbulence model names in math notation
    (re.compile(r"\bk-omega\b"), lambda m: None),  # handled specially: split into $k$-$\omega$
    (re.compile(r"\bk-epsilon\b"), lambda m: None),
    # Equations & coordinate expressions in captions/headings/body
    (re.compile(r"\brho\s*=\s*1025\s*kg/m\^?3\b"), lambda m: r"\rho = 1025\text{ kg/m}^3"),
    (re.compile(r"\brho\s*=\s*998[.,]2\s*kg/m\^?3\b"), lambda m: r"\rho = 998.2\text{ kg/m}^3"),
    (re.compile(r"\brho\s*=\s*([0-9]+(?:[.,][0-9]+)?)\b"), lambda m: rf"\rho = {m.group(1)}"),
    (re.compile(r"\bY\s*=\s*0\b"), lambda m: r"Y = 0"),
    (re.compile(r"\bJ\s*=\s*([0-9]+(?:[.,][0-9]+)?)\b"), lambda m: rf"J = {m.group(1)}"),
    # Specific hydrodynamic / CFD math symbols
    (re.compile(r"\b10\s*K_?Q\b"), lambda m: r"10K_Q"),
    (re.compile(r"\bK_?T\b"), lambda m: r"K_T"),
    (re.compile(r"\bK_?Q\b"), lambda m: r"K_Q"),
    (re.compile(r"\bP_D\b"), lambda m: r"P_D"),
    (re.compile(r"\bV_A\b"), lambda m: r"V_A"),
    (re.compile(r"\bT_CFD\b"), lambda m: r"T_{\text{CFD}}"),
    (re.compile(r"\bT_Exp\b"), lambda m: r"T_{\text{Exp}}"),
    (re.compile(r"\bQ_CFD\b"), lambda m: r"Q_{\text{CFD}}"),
    (re.compile(r"\bQ_Exp\b"), lambda m: r"Q_{\text{Exp}}"),
    (re.compile(r"\bT_Lovibond\b"), lambda m: r"T_{\text{Lovibond}}"),
    (re.compile(r"\bQ_Lovibond\b"), lambda m: r"Q_{\text{Lovibond}}"),
    (re.compile(r"\btheta_rake\b"), lambda m: r"\theta_{\text{rake}}"),
    (re.compile(r"\bp_gauge\b"), lambda m: r"p_{\text{gauge}}"),
    (re.compile(r"\beta_?0\b"), lambda m: r"\eta_0"),
    (re.compile(r"\by\^\+|\by\+(?=[\s,;.)]|$)"), lambda m: r"y^+"),
    (re.compile(r"\bkg/m\^?3\b"), lambda m: r"\text{kg/m}^3"),
    (re.compile(r"\bm/s\^?2\b"), lambda m: r"\text{m/s}^2"),
    (re.compile(r"\b([a-zA-Z])\^([0-9]+)\b"), lambda m: rf"{m.group(1)}^{{{m.group(2)}}}"),
    (re.compile(r"\\([a-zA-Z]+)"), lambda m: rf"\{m.group(1)}"),
]

# Contextual single-letter math patterns (captions / LOF / LOT / prose)
CONTEXTUAL_SINGLE_LETTER_PATS: List[Tuple[re.Pattern, str, str]] = [
    # (pattern capturing letter in group(1), full latex formula or wrapper)
    (re.compile(r"(?<=lực đẩy )(T)\b"), "T", r"T"),
    (re.compile(r"(?<=mô-men xoắn )(Q)\b"), "Q", r"Q"),
    (re.compile(r"(?<=hệ số tiến )(J)\b"), "J", r"J"),
]

# Mask harmless code/file/URL/ID substrings during AUDIT scanning
HARMLESS_MASK_PATS = [
    re.compile(r"https?://\S+"),
    re.compile(r"[A-Za-z]:[/\\][^\s)]+"),
    re.compile(r"\b(?:Result|Document|document|mesh|solver|cad|geometry|bemt)/[^\s)]+"),
    re.compile(r"\b[A-Za-z0-9_.-]+\.(?:msh\.h5|cas\.h5|dat\.h5|scdocx|step|iges|docx|pdf|csv|png|jpg|py|md|txt|log|out|set|jou|json)\b", re.I),
    re.compile(r"\bPROPCON-[A-Z0-9-]+\b"),
    re.compile(r"\bB4-65\b"),
    re.compile(r"\b(?:TOC|LOF|LOT)_PLACEHOLDER\b"),
]

UNICODE_GREEK_SET = set("ηΔωεκρμνθφλπτκσ")


@dataclass
class FormatIssue:
    part: str
    location: str
    category: str
    token: str
    context: str


def _get_para_style(p) -> Optional[str]:
    pPr = p.find(W_PPR)
    if pPr is not None:
        ps = pPr.find(W_PSTYLE)
        if ps is not None:
            return ps.get(W_VAL)
    return None


def _is_code_run(r) -> bool:
    rPr = r.find(W_RPR)
    if rPr is None:
        return False
    rs = rPr.find(W_RSTYLE)
    if rs is not None and rs.get(W_VAL) in SKIP_RUN_STYLES:
        return True
    rf = rPr.find(W_RFONTS)
    if rf is not None:
        font_name = rf.get(W_ASCII) or rf.get(W_HANSI)
        if font_name in SKIP_MONOSPACE_FONTS:
            return True
    return False


def _extract_non_omath_runs(p) -> List[Tuple[etree._Element, str]]:
    """Return list of (w:r element, text) directly belonging to non-code runs outside oMath."""
    p_style = _get_para_style(p)
    if p_style in SKIP_PARA_STYLES:
        return []
    out = []
    for child in p:
        if child.tag in (M_OMATH, M_OMATH_PARA):
            continue
        if child.tag == W_R:
            if _is_code_run(child):
                continue
            texts = [t.text for t in child.findall(W_T) if t.text]
            txt = "".join(texts)
            if txt:
                out.append((child, txt))
        elif child.tag.endswith("hyperlink"):
            for sub in child:
                if sub.tag == W_R and not _is_code_run(sub):
                    txt = "".join(t.text for t in sub.findall(W_T) if t.text)
                    if txt:
                        out.append((sub, txt))
    return out


def _describe_paragraph_location(root, p, p_idx: int) -> str:
    # Check if inside table cell
    parent = p.getparent()
    while parent is not None:
        if parent.tag == W_TC:
            tr = parent.getparent()
            tbl = tr.getparent() if tr is not None else None
            row_idx = list(tr.getparent()).index(tr) if tr is not None else -1
            col_idx = list(tr).index(parent) if tr is not None else -1
            return f"Table(row={row_idx}, col={col_idx}, p#{p_idx})"
        parent = parent.getparent()
    p_style = _get_para_style(p) or "Normal"
    return f"Para#{p_idx}({p_style})"


def _mask_harmless(txt: str) -> str:
    s = txt
    for pat in HARMLESS_MASK_PATS:
        s = pat.sub(" ", s)
    return s


def _audit_text_string(txt: str) -> List[Tuple[str, str]]:
    """Return list of (category, token) for unconverted equations/pseudo-math in plain text."""
    findings: List[Tuple[str, str]] = []
    masked = _mask_harmless(txt)

    # 1. Raw LaTeX delimiters
    for m in RAW_DOLLAR_PAT.finditer(masked):
        findings.append(("RAW_TEX_DELIM", m.group(0)))
    for m in RAW_PAREN_MATH_PAT.finditer(masked):
        findings.append(("RAW_TEX_DELIM", m.group(0)))
    # Check stray unescaped $ remaining
    rem = RAW_DOLLAR_PAT.sub(" ", masked)
    if "$" in rem:
        findings.append(("STRAY_DOLLAR", "$"))

    # 2. Unconverted LaTeX commands
    for m in re.finditer(r"\\(?:eta|omega|Delta|delta|rho|varepsilon|epsilon|alpha|beta|gamma|theta|lambda|mu|pi|sigma|tau|phi|psi|frac|sqrt|cdot|times|approx|pm|le|ge|circ|text|mathrm)\b", rem):
        findings.append(("RAW_TEX_CMD", m.group(0)))

    # 3. Pseudo-math subscripts/superscripts/models/expressions
    pseudo_pats = [
        r"\b10\s*K_?Q\b",
        r"\bK_?T\b",
        r"\bK_?Q\b",
        r"\bP_D\b",
        r"\bV_A\b",
        r"\bT_CFD\b",
        r"\bT_Exp\b",
        r"\bQ_CFD\b",
        r"\bQ_Exp\b",
        r"\bT_Lovibond\b",
        r"\bQ_Lovibond\b",
        r"\btheta_rake\b",
        r"\bp_gauge\b",
        r"\beta_?0\b",
        r"\by\^\+",
        r"\by\+(?=[\s,;.)]|$)",
        r"\bk-omega\b",
        r"\bk-epsilon\b",
        r"\bdelta\s+KT\b",
        r"\brho\s*=\s*[0-9]+(?:[.,][0-9]+)?",
        r"\bkg/m\^?3\b",
        r"\bm/s\^?2\b",
        r"\bY\s*=\s*0\b",
        r"\bJ\s*=\s*[0-9]+(?:[.,][0-9]+)?\b",
        r"\b[a-zA-Z]\^[0-9{}]+",
    ]
    for pp in pseudo_pats:
        for m in re.finditer(pp, rem):
            findings.append(("PSEUDO_MATH", m.group(0)))

    # 4. Contextual single-letter variables not wrapped in oMath
    for pat, label, _ in CONTEXTUAL_SINGLE_LETTER_PATS:
        for m in pat.finditer(rem):
            findings.append(("PLAIN_VAR", m.group(0)))

    # 5. Standalone Greek math characters outside oMath
    grk = [ch for ch in rem if ch in UNICODE_GREEK_SET]
    if grk:
        findings.append(("PLAIN_GREEK", "".join(sorted(set(grk)))))

    return findings


def check_docx(docx_path: str) -> Dict:
    if not os.path.exists(docx_path):
        raise FileNotFoundError(f"DOCX not found: {docx_path}")

    issues: List[FormatIssue] = []
    omath_total = 0
    omath_para_total = 0
    shd_800000 = 0
    media_files: List[str] = []

    with zipfile.ZipFile(docx_path, "r") as z:
        for name in sorted(z.namelist()):
            if name.startswith("word/media/"):
                media_files.append(name)
                continue
            if not name.startswith("word/") or not name.endswith(".xml"):
                continue
            if not any(k in name for k in ("document", "header", "footer", "footnotes", "endnotes", "comments")):
                continue
            xml_bytes = z.read(name)
            root = etree.fromstring(xml_bytes)
            omath_total += len(root.findall(f".//{M_OMATH}"))
            omath_para_total += len(root.findall(f".//{M_OMATH_PARA}"))
            if name == "word/document.xml":
                for shd in root.findall(f".//{W_SHD}"):
                    fill = shd.get(W_FILL, "")
                    if fill.upper() == "800000":
                        shd_800000 += 1

            in_references = False
            for p_idx, p in enumerate(root.findall(f".//{W_P}")):
                runs = _extract_non_omath_runs(p)
                if not runs:
                    continue
                full_plain = "".join(t for _, t in runs)
                if not full_plain.strip():
                    continue
                p_st = (_get_para_style(p) or "").lower()
                if "heading" in p_st and ("tài liệu tham khảo" in full_plain.lower() or "references" in full_plain.lower()):
                    in_references = True
                found = _audit_text_string(full_plain)
                if in_references:
                    found = [(c, t) for (c, t) in found if c in ("RAW_TEX_DELIM", "STRAY_DOLLAR", "RAW_TEX_CMD")]
                if found:
                    loc = _describe_paragraph_location(root, p, p_idx)
                    # Deduplicate identical category+token per paragraph
                    seen = set()
                    for cat, tok in found:
                        key = (cat, tok)
                        if key in seen:
                            continue
                        seen.add(key)
                        issues.append(
                            FormatIssue(
                                part=name,
                                location=loc,
                                category=cat,
                                token=tok,
                                context=full_plain.strip()[:160],
                            )
                        )

    return {
        "docx_path": os.path.abspath(docx_path),
        "omath_count": omath_total,
        "omath_para_count": omath_para_total,
        "table_header_800000_cells": shd_800000,
        "embedded_media_count": len(media_files),
        "embedded_media": media_files,
        "issue_count": len(issues),
        "issues": [asdict(i) for i in issues],
        "passed": len(issues) == 0,
    }


def _compile_latex_batch_via_pandoc(latex_exprs: List[str], pandoc_bin: str) -> Dict[str, etree._Element]:
    """Compile unique LaTeX strings into native <m:oMath> XML elements using a single Pandoc pass."""
    mapping: Dict[str, etree._Element] = {}
    unique = [e for e in dict.fromkeys(latex_exprs) if e.strip()]
    if not unique:
        return mapping

    with tempfile.TemporaryDirectory() as tmpdir:
        md_file = os.path.join(tmpdir, "batch.md")
        docx_file = os.path.join(tmpdir, "batch.docx")
        lines = []
        for idx, expr in enumerate(unique):
            lines.append(f"EQMARKER_{idx}_START ${expr}$ EQMARKER_{idx}_END\n")
        with open(md_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        cmd = [
            pandoc_bin,
            md_file,
            "-o",
            docx_file,
            "--from=markdown+tex_math_dollars",
            "--to=docx",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if res.returncode != 0:
            raise RuntimeError(f"Pandoc OMML batch compile failed: {res.stderr}")

        with zipfile.ZipFile(docx_file, "r") as z:
            doc_xml = z.read("word/document.xml")
        root = etree.fromstring(doc_xml)
        for p in root.findall(f".//{W_P}"):
            full_t = "".join(t.text or "" for t in p.findall(f".//{W_T}"))
            m = re.search(r"EQMARKER_(\d+)_START", full_t)
            if not m:
                continue
            idx = int(m.group(1))
            om = p.find(M_OMATH)
            if om is not None:
                mapping[unique[idx]] = copy.deepcopy(om)
    return mapping


def _tokenize_plain_segment(text: str) -> List[Tuple[str, str]]:
    """
    Split plain text into [("text", s) | ("math", latex_inner), ...],
    keeping URLs/paths/filenames/code IDs untouched.
    """
    # Protect harmless tokens temporarily via placeholders
    protected: Dict[str, str] = {}
    work = text

    def _protect(m):
        k = f"\uE000PROT{len(protected)}\uE001"
        protected[k] = m.group(0)
        return k

    for pat in HARMLESS_MASK_PATS:
        work = pat.sub(_protect, work)

    # First extract explicit $...$ or \(...\) spans as math tokens, convert remainder recursively
    segments: List[Tuple[str, str]] = []
    pos = 0
    combined_explicit = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$|\\\((.+?)\\\)|\\\[(.+?)\\\]")
    for m in combined_explicit.finditer(work):
        if m.start() > pos:
            segments.extend(_tokenize_plain_non_delimited(work[pos:m.start()]))
        inner = next(g for g in m.groups() if g is not None).strip()
        segments.append(("math", inner))
        pos = m.end()
    if pos < len(work):
        segments.extend(_tokenize_plain_non_delimited(work[pos:]))

    # Restore protected tokens inside "text" segments
    restored: List[Tuple[str, str]] = []
    prot_re = re.compile(r"\uE000PROT\d+\uE001")
    for kind, val in segments:
        if kind == "text":
            val = prot_re.sub(lambda mm: protected.get(mm.group(0), mm.group(0)), val)
            if val:
                if restored and restored[-1][0] == "text":
                    restored[-1] = ("text", restored[-1][1] + val)
                else:
                    restored.append(("text", val))
        else:
            restored.append((kind, val))
    return restored


def _tokenize_plain_non_delimited(chunk: str) -> List[Tuple[str, str]]:
    """Convert pseudo-math tokens inside plain text without explicit $...$ delimiters."""
    if not chunk:
        return []

    # Build a sequential token matcher covering k-omega, k-epsilon, and PSEUDO_TO_LATEX + contextual vars
    token_specs = [
        ("K_OMEGA", r"\bk-omega\b"),
        ("K_EPS", r"\bk-epsilon\b"),
        ("DELTA_KT_PCT", r"(?:\\Delta\s*K_T\s*\(\\%\)|\\Delta\s*K_T\s*\(%\)|delta\s+KT\s*\(%\))"),
        ("DELTA_KT", r"\bdelta\s+KT\b"),
        ("RHO_1025", r"\brho\s*=\s*1025\s*kg/m\^?3\b"),
        ("RHO_998", r"\brho\s*=\s*998[.,]2\s*kg/m\^?3\b"),
        ("RHO_EQ", r"\brho\s*=\s*[0-9]+(?:[.,][0-9]+)?\b"),
        ("Y_EQ_0", r"\bY\s*=\s*0\b"),
        ("J_EQ", r"\bJ\s*=\s*[0-9]+(?:[.,][0-9]+)?\b"),
        ("TEN_KQ", r"\b10\s*K_?Q\b"),
        ("KT", r"\bK_?T\b"),
        ("KQ", r"\bK_?Q\b"),
        ("PD", r"\bP_D\b"),
        ("VA", r"\bV_A\b"),
        ("TCFD", r"\bT_CFD\b"),
        ("TEXP", r"\bT_Exp\b"),
        ("QCFD", r"\bQ_CFD\b"),
        ("QEXP", r"\bQ_Exp\b"),
        ("ETA0", r"\beta_?0\b"),
        ("YPLUS", r"\by\^\+|\by\+(?=[\s,;.)]|$)"),
        ("KGM3", r"\bkg/m\^?3\b"),
        ("MS2", r"\bm/s\^?2\b"),
        ("CTX_T", r"(?<=lực đẩy )T\b"),
        ("CTX_Q", r"(?<=mô-men xoắn )Q\b"),
        ("CTX_J", r"(?<=hệ số tiến )J\b"),
        ("SUP", r"\b[A-Za-z]\^[0-9]+\b"),
        ("TEXCMD", r"\\(?:eta|omega|Delta|delta|rho|varepsilon|epsilon|alpha|beta|gamma|theta|lambda|mu|pi|sigma|tau|phi|psi|times|approx|pm|le|ge|circ)\b"),
    ]
    master = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in token_specs))

    out: List[Tuple[str, str]] = []
    pos = 0
    for m in master.finditer(chunk):
        if m.start() > pos:
            out.append(("text", chunk[pos:m.start()]))
        kind = m.lastgroup
        txt = m.group(0)
        if kind == "K_OMEGA":
            out.append(("math", "k"))
            out.append(("text", "-"))
            out.append(("math", r"\omega"))
        elif kind == "K_EPS":
            out.append(("math", "k"))
            out.append(("text", "-"))
            out.append(("math", r"\varepsilon"))
        elif kind == "DELTA_KT_PCT":
            out.append(("math", r"\Delta K_T (\%)"))
        elif kind == "DELTA_KT":
            out.append(("math", r"\Delta K_T"))
        elif kind == "RHO_1025":
            out.append(("math", r"\rho = 1025\text{ kg/m}^3"))
        elif kind == "RHO_998":
            out.append(("math", r"\rho = 998.2\text{ kg/m}^3"))
        elif kind == "RHO_EQ":
            num = txt.split("=", 1)[1].strip()
            out.append(("math", rf"\rho = {num}"))
        elif kind == "Y_EQ_0":
            out.append(("math", "Y = 0"))
        elif kind == "J_EQ":
            num = txt.split("=", 1)[1].strip()
            out.append(("math", rf"J = {num}"))
        elif kind == "TEN_KQ":
            out.append(("math", "10K_Q"))
        elif kind == "KT":
            out.append(("math", "K_T"))
        elif kind == "KQ":
            out.append(("math", "K_Q"))
        elif kind == "PD":
            out.append(("math", "P_D"))
        elif kind == "VA":
            out.append(("math", "V_A"))
        elif kind == "TCFD":
            out.append(("math", r"T_{\text{CFD}}"))
        elif kind == "TEXP":
            out.append(("math", r"T_{\text{Exp}}"))
        elif kind == "QCFD":
            out.append(("math", r"Q_{\text{CFD}}"))
        elif kind == "QEXP":
            out.append(("math", r"Q_{\text{Exp}}"))
        elif kind == "ETA0":
            out.append(("math", r"\eta_0"))
        elif kind == "YPLUS":
            out.append(("math", "y^+"))
        elif kind == "KGM3":
            out.append(("math", r"\text{kg/m}^3"))
        elif kind == "MS2":
            out.append(("math", r"\text{m/s}^2"))
        elif kind == "CTX_T":
            out.append(("math", "T"))
        elif kind == "CTX_Q":
            out.append(("math", "Q"))
        elif kind == "CTX_J":
            out.append(("math", "J"))
        elif kind == "SUP":
            base, exp = txt.split("^", 1)
            out.append(("math", rf"{base}^{{{exp}}}"))
        elif kind == "TEXCMD":
            out.append(("math", txt))
        pos = m.end()
    if pos < len(chunk):
        out.append(("text", chunk[pos:]))
    return out


def _apply_omath_run_style(om_elem: etree._Element, template_rPr: Optional[etree._Element], in_dark_header: bool):
    """Apply matching font size, bold, and #FFFFFF/#000000 color to every <m:r> inside <m:oMath>."""
    sz_val = None
    is_bold = False
    color_val = "FFFFFF" if in_dark_header else "000000"
    if template_rPr is not None:
        sz = template_rPr.find(W_SZ)
        if sz is not None and sz.get(W_VAL):
            sz_val = sz.get(W_VAL)
        b = template_rPr.find(W_B)
        if b is not None and b.get(W_VAL, "1") not in ("0", "false"):
            is_bold = True
        col = template_rPr.find(W_COLOR)
        if col is not None and col.get(W_VAL) and col.get(W_VAL).upper() != "AUTO":
            color_val = col.get(W_VAL)
    if in_dark_header:
        color_val = "FFFFFF"
        is_bold = True

    for mr in om_elem.findall(f".//{M_R}"):
        rPr = mr.find(W_RPR)
        if rPr is None:
            rPr = etree.Element(W_RPR)
            mr.insert(0, rPr)
        # Ensure Cambria Math
        rf = rPr.find(W_RFONTS)
        if rf is None:
            rf = etree.SubElement(rPr, W_RFONTS)
        rf.set(W_ASCII, "Cambria Math")
        rf.set(W_HANSI, "Cambria Math")
        # Ensure color
        c_el = rPr.find(W_COLOR)
        if c_el is None:
            c_el = etree.SubElement(rPr, W_COLOR)
        c_el.set(W_VAL, color_val)
        # Ensure font size matches surrounding run
        if sz_val:
            for tag in (W_SZ, W_SZCS):
                s_el = rPr.find(tag)
                if s_el is None:
                    s_el = etree.SubElement(rPr, tag)
                s_el.set(W_VAL, sz_val)
        if is_bold and rPr.find(W_B) is None:
            etree.SubElement(rPr, W_B)


def _is_in_dark_header_cell(p) -> bool:
    parent = p.getparent()
    while parent is not None:
        if parent.tag == W_TC:
            for shd in parent.findall(f".//{W_SHD}"):
                if shd.get(W_FILL, "").upper() == "800000":
                    return True
            return False
        parent = parent.getparent()
    return False


def _make_run_with_text(template_rPr: Optional[etree._Element], text: str) -> etree._Element:
    r = etree.Element(W_R)
    if template_rPr is not None:
        r.append(copy.deepcopy(template_rPr))
    t = etree.SubElement(r, W_T)
    if text.startswith(" ") or text.endswith(" "):
        t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    return r


def fix_docx_equations(
    docx_path: str,
    output_path: Optional[str] = None,
    pandoc_bin: str = DEFAULT_PANDOC,
    export_pdf: bool = False,
    pdf_path: Optional[str] = None,
) -> Dict:
    """Convert all unconverted math/pseudo-math tokens in a DOCX into native Word OMML."""
    if output_path is None:
        output_path = docx_path

    before_report = check_docx(docx_path)
    if before_report["issue_count"] == 0:
        return {
            "status": "ALREADY_CLEAN",
            "before": before_report,
            "after": before_report,
            "converted_runs": 0,
            "output_docx": os.path.abspath(output_path),
            "output_pdf": None,
        }

    # First pass: collect all tokenized replacements across XML parts
    with zipfile.ZipFile(docx_path, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}

    parsed_roots: Dict[str, etree._Element] = {}
    planned_runs: List[Tuple[str, etree._Element, etree._Element, List[Tuple[str, str]], bool]] = []
    all_latex: List[str] = []

    for name, raw_bytes in entries.items():
        if not name.startswith("word/") or not name.endswith(".xml"):
            continue
        if not any(k in name for k in ("document", "header", "footer", "footnotes", "endnotes", "comments")):
            continue
        root = etree.fromstring(raw_bytes)
        parsed_roots[name] = root

        in_references = False
        for p in root.findall(f".//{W_P}"):
            p_style_low = (_get_para_style(p) or "").lower()
            if _get_para_style(p) in SKIP_PARA_STYLES:
                continue
            p_txt = "".join(t.text or "" for t in p.findall(f".//{W_T}"))
            if "heading" in p_style_low and ("tài liệu tham khảo" in p_txt.lower() or "references" in p_txt.lower()):
                in_references = True
            # Merge consecutive identically formatted text runs so split $...$ stays intact
            children = list(p)
            i = 0
            while i < len(children) - 1:
                c1, c2 = children[i], children[i + 1]
                if (
                    c1.tag == W_R
                    and c2.tag == W_R
                    and not _is_code_run(c1)
                    and not _is_code_run(c2)
                    and [x.tag for x in c1 if x.tag != W_RPR] == [W_T]
                    and [x.tag for x in c2 if x.tag != W_RPR] == [W_T]
                ):
                    rPr1 = etree.tostring(c1.find(W_RPR)) if c1.find(W_RPR) is not None else b""
                    rPr2 = etree.tostring(c2.find(W_RPR)) if c2.find(W_RPR) is not None else b""
                    if rPr1 == rPr2:
                        t1 = c1.find(W_T)
                        t2 = c2.find(W_T)
                        merged = (t1.text or "") + (t2.text or "")
                        t1.text = merged
                        if merged.startswith(" ") or merged.endswith(" "):
                            t1.set(f"{{{XML_NS}}}space", "preserve")
                        p.remove(c2)
                        children.pop(i + 1)
                        continue
                i += 1

            in_dark = _is_in_dark_header_cell(p)
            for child in list(p):
                if child.tag != W_R or _is_code_run(child):
                    continue
                # Only split runs whose sole content is <w:rPr> + <w:t>
                subtags = [c.tag for c in child if c.tag != W_RPR]
                if not subtags or any(tg != W_T for tg in subtags):
                    continue
                full_t = "".join(t.text or "" for t in child.findall(W_T))
                if not full_t.strip():
                    continue
                issues_here = _audit_text_string(full_t)
                if in_references:
                    issues_here = [(c, tok) for (c, tok) in issues_here if c in ("RAW_TEX_DELIM", "STRAY_DOLLAR", "RAW_TEX_CMD")]
                if not issues_here:
                    continue
                tokens = _tokenize_plain_segment(full_t)
                if any(k == "math" for k, _ in tokens):
                    planned_runs.append((name, p, child, tokens, in_dark))
                    for k, val in tokens:
                        if k == "math":
                            all_latex.append(val)

    omath_map = _compile_latex_batch_via_pandoc(all_latex, pandoc_bin)

    converted_runs = 0
    for name, p, orig_r, tokens, in_dark in planned_runs:
        template_rPr = orig_r.find(W_RPR)
        parent = orig_r.getparent()
        idx = list(parent).index(orig_r)
        new_nodes = []
        changed = False
        for k, val in tokens:
            if k == "text":
                if val:
                    new_nodes.append(_make_run_with_text(template_rPr, val))
            elif k == "math":
                om = omath_map.get(val)
                if om is not None:
                    om_copy = copy.deepcopy(om)
                    _apply_omath_run_style(om_copy, template_rPr, in_dark)
                    new_nodes.append(om_copy)
                    changed = True
                else:
                    new_nodes.append(_make_run_with_text(template_rPr, val))
        if changed:
            parent.remove(orig_r)
            for offset, node in enumerate(new_nodes):
                parent.insert(idx + offset, node)
            converted_runs += 1

    # Write updated DOCX cleanly preserving all other ZIP entries
    tmp_out = output_path + ".tmp.docx"
    with zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, raw_bytes in entries.items():
            if name in parsed_roots:
                xml_out = etree.tostring(
                    parsed_roots[name],
                    xml_declaration=True,
                    encoding="UTF-8",
                    standalone="yes",
                )
                zout.writestr(name, xml_out)
            else:
                zout.writestr(name, raw_bytes)

    os.replace(tmp_out, output_path)
    after_report = check_docx(output_path)

    exported_pdf = None
    if export_pdf:
        if pdf_path is None:
            pdf_path = os.path.splitext(output_path)[0] + ".pdf"
        sys.path.insert(0, r"G:\My Drive\PROPCON2.5\Document")
        from common_docx_formatter import export_pdf_via_word_com
        if export_pdf_via_word_com(output_path, pdf_path):
            exported_pdf = os.path.abspath(pdf_path)

    return {
        "status": "FIXED" if after_report["passed"] else "PARTIAL",
        "converted_runs": converted_runs,
        "omath_compiled": len(omath_map),
        "before": before_report,
        "after": after_report,
        "output_docx": os.path.abspath(output_path),
        "output_pdf": exported_pdf,
    }


def main():
    parser = argparse.ArgumentParser(description="Check and convert unconverted equations in DOCX files.")
    parser.add_argument("docx", help="Path to target .docx file")
    parser.add_argument("--check", action="store_true", help="Audit only (default if --fix not set)")
    parser.add_argument("--fix", action="store_true", help="Convert detected unconverted math to native Word OMML")
    parser.add_argument("--output", help="Output .docx path when using --fix (default: overwrite input)")
    parser.add_argument("--export-pdf", action="store_true", help="Re-export PDF via Word COM after --fix")
    parser.add_argument("--pdf-path", help="Custom output PDF path")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    if args.fix:
        res = fix_docx_equations(
            args.docx,
            output_path=args.output,
            export_pdf=args.export_pdf,
            pdf_path=args.pdf_path,
        )
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            b, a = res["before"], res["after"]
            print(f"[CHECKFORMAT --fix] File: {res['output_docx']}")
            print(f"  Converted runs: {res['converted_runs']} | Unique OMML compiled: {res['omath_compiled']}")
            print(f"  Before: oMath={b['omath_count']}, issues={b['issue_count']}")
            print(f"  After : oMath={a['omath_count']}, issues={a['issue_count']}, passed={a['passed']}")
            for iss in a["issues"]:
                print(f"  [REMAINING] {iss['part']} {iss['location']} ({iss['category']}: {iss['token']}) -> {iss['context']}")
            if res["output_pdf"]:
                print(f"  Exported PDF: {res['output_pdf']}")
        sys.exit(0 if res["after"]["passed"] else 2)
    else:
        rep = check_docx(args.docx)
        if args.json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(f"[CHECKFORMAT --check] File: {rep['docx_path']}")
            print(f"  OMML equations: {rep['omath_count']} (<m:oMathPara>: {rep['omath_para_count']})")
            print(f"  #800000 cells : {rep['table_header_800000_cells']} | Embedded media: {rep['embedded_media_count']}")
            print(f"  Unconverted issues: {rep['issue_count']} | PASSED: {rep['passed']}")
            for iss in rep["issues"]:
                print(f"  - [{iss['category']}] {iss['part']} {iss['location']} token={iss['token']!r}")
                print(f"    Context: {iss['context']}")
        sys.exit(0 if rep["passed"] else 2)


if __name__ == "__main__":
    main()
