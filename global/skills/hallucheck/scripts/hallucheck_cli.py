"""Unified CLI & Programmatic Wrapper for `/hallucheck` v2.0.0.
Preserves 100% backward compatibility with `run_hallucheck_audit` while delegating
to `orchestrator.run_audit` across QUICK, FULL, DEEP, and specialized modes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

_script_dir = Path(__file__).resolve().parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

try:
    from .audit_database import compare_audits, list_audits
    from .orchestrator import run_audit
except (ImportError, ValueError):
    from audit_database import compare_audits, list_audits
    from orchestrator import run_audit


def run_hallucheck_audit(
    source: str | Path,
    is_raw_text: bool = False,
    mode: str = "full",
    section_filter: Optional[str] = None,
    online: bool = True,
    evidence_paths: Optional[List[str | Path]] = None,
    custom_resolver: Optional[Callable[[Dict[str, Any]], Optional[Dict[str, Any]]]] = None,
    json_out: Optional[Path] = None,
    md_out: Optional[Path] = None,
    html_out: Optional[Path] = None,
    docx_out: Optional[Path] = None,
    matrix_md_out: Optional[Path] = None,
    save_db: bool = False,
    db_dir: Optional[Path | str] = None,
) -> Dict[str, Any]:
    """Execute the full `/hallucheck` audit pipeline via `orchestrator.run_audit`."""
    return run_audit(
        source=source,
        is_raw_text=is_raw_text,
        mode=mode,
        section_filter=section_filter,
        online=online,
        evidence_paths=evidence_paths,
        custom_resolver=custom_resolver,
        json_out=json_out,
        md_out=md_out,
        matrix_md_out=matrix_md_out,
        html_out=html_out,
        docx_out=docx_out,
        save_db=save_db,
        db_dir=db_dir,
    )


def main() -> None:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="/hallucheck v2.0 — Research Integrity & Evidence Verification CLI")
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--input", "-i", help="Path to manuscript, PDF, DOCX, Markdown, TeX, or .bib file")
    group.add_argument("--text", "-t", help="Raw text or research prompt to audit directly")

    parser.add_argument(
        "--mode",
        type=str.lower,
        choices=["quick", "full", "deep", "references", "citations", "equations", "prompt"],
        default="full",
        help="Audit scope mode (quick, full, deep, or focused modes; default: full)",
    )
    parser.add_argument("--section", help="Optional section filter (e.g., 'Literature Review')")
    parser.add_argument("--evidence", nargs="*", help="Local PDF/DOCX/MD files or directories containing source full-texts")
    parser.add_argument("--offline", action="store_true", help="Disable live internet API checks")
    parser.add_argument("--json", help="Output path for JSON report")
    parser.add_argument("--md", help="Output path for Markdown report")
    parser.add_argument("--matrix-md", help="Output path for standalone Evidence Matrix Markdown")
    parser.add_argument("--html", help="Output path for HTML report")
    parser.add_argument("--docx", help="Output path for Word DOCX report")
    parser.add_argument("--save-db", action="store_true", help="Persist audit snapshot to SQLite/JSONL database")
    parser.add_argument("--db-dir", help="Directory for audit_store.sqlite and audit_records.jsonl")
    parser.add_argument("--compare-with", help="Compare current or listed audit IDs (or '--list-db')")
    parser.add_argument("--list-db", action="store_true", help="List historical audits stored in database")

    args = parser.parse_args()

    if args.list_db:
        rows = list_audits(db_dir=args.db_dir)
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return

    if not args.input and not args.text:
        parser.error("One of --input / --text (or --list-db) is required.")

    save_flag = bool(args.save_db or args.db_dir or args.mode == "deep" or args.compare_with)
    res = run_hallucheck_audit(
        source=args.text if args.text else args.input,
        is_raw_text=bool(args.text),
        mode=args.mode,
        section_filter=args.section,
        online=not args.offline,
        evidence_paths=args.evidence,
        json_out=Path(args.json) if args.json else None,
        md_out=Path(args.md) if args.md else None,
        matrix_md_out=Path(args.matrix_md) if args.matrix_md else None,
        html_out=Path(args.html) if args.html else None,
        docx_out=Path(args.docx) if args.docx else None,
        save_db=save_flag,
        db_dir=args.db_dir,
    )

    if res.get("written_files"):
        print(f"[OK] Audit {res['report']['audit_id']} completed ({res['report']['final_audit_status']}).")
        for fmt, fpath in res["written_files"].items():
            print(f"  - {fmt.upper()}: {fpath}")
        if res.get("db_record"):
            print(f"  - DB: {res['db_record']['sqlite_path']} (v{res['db_record']['file_version']})")
    else:
        print(res["markdown"])

    if args.compare_with:
        diff = compare_audits(args.compare_with, res["report"]["audit_id"], db_dir=args.db_dir)
        print("\n[AUDIT COMPARISON]")
        print(json.dumps(diff, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
