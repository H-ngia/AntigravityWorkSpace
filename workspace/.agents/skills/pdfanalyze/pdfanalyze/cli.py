"""
Command-Line Interface for /pdfanalyze
=======================================
Usage:
    python -m pdfanalyze.cli <pdf_path> [--mode standard|high_accuracy|ocr|audit] [--output-dir <dir>]
"""

import os
import sys
import argparse
import time

from .orchestrator import Orchestrator

def main():
    parser = argparse.ArgumentParser(
        description="/pdfanalyze — Advanced Document Intelligence Pipeline for Antigravity & Gravity",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Modes:
  standard       High-speed layout parsing + selective OCR + PDFPlumber tables (Default)
  high_accuracy  IBM Docling deep semantic layout tree + PyMuPDF graphics
  ocr            Standalone offline neural OCR (RapidOCR) on all pages
  audit          Quality gate audit and classification only (no text synthesis)
"""
    )
    
    parser.add_argument("pdf_path", help="Path to input PDF file (or directory if --batch is set)")
    parser.add_argument("--mode", choices=["standard", "high_accuracy", "ocr", "audit"], default="standard",
                        help="Extraction mode (default: standard)")
    parser.add_argument("--output-dir", default=None,
                        help="Output directory base (default: ./pdfanalyze_output)")
    parser.add_argument("--dpi", type=int, default=150,
                        help="Rendering DPI for verification images and page renders (default: 150)")
    parser.add_argument("--retries", type=int, default=1,
                        help="Maximum self-healing recovery retry passes (default: 1)")
    parser.add_argument("--no-study-guide", action="store_true",
                        help="Skip generating the student exam study guide")
    parser.add_argument("--batch", action="store_true",
                        help="Process all PDF files in the specified directory")

    args = parser.parse_args()

    options = {
        "generate_study_guide": not args.no_study_guide,
        "render_dpi": args.dpi
    }

    orchestrator = Orchestrator(
        mode=args.mode,
        output_dir=args.output_dir,
        render_dpi=args.dpi,
        max_retries=args.retries,
        options=options
    )

    if args.batch:
        if not os.path.isdir(args.pdf_path):
            print(f"[ERROR] --batch specified but '{args.pdf_path}' is not a directory.")
            sys.exit(1)
        pdf_files = [os.path.join(args.pdf_path, f) for f in os.listdir(args.pdf_path) if f.lower().endswith(".pdf")]
        print(f"[pdfanalyze] Found {len(pdf_files)} PDF files in batch directory: {args.pdf_path}")
        for p in pdf_files:
            _run_single(orchestrator, p)
    else:
        _run_single(orchestrator, args.pdf_path)

def _run_single(orchestrator: Orchestrator, pdf_path: str):
    if not os.path.exists(pdf_path):
        print(f"[ERROR] PDF file not found: {pdf_path}")
        sys.exit(1)

    print("\n" + "="*70)
    print("  /pdfanalyze — DOCUMENT INTELLIGENCE PIPELINE")
    print(f"  Target File: {os.path.basename(pdf_path)}")
    print(f"  Mode:        {orchestrator.mode.upper()}")
    print("="*70)

    start_time = time.time()
    try:
        res = orchestrator.process_file(pdf_path)
    except Exception as e:
        print(f"\n[FATAL ERROR] Execution failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(2)

    duration = time.time() - start_time
    stats = res.get("summary_stats", {})

    status_color = res["status"]
    print("\n" + "-"*70)
    print(f"  AUDIT RESULT:      [{status_color}]")
    print(f"  Pages Processed:   {stats.get('total_pages', 0)}")
    print(f"  Text Blocks:       {stats.get('total_blocks', 0)}")
    print(f"  Data Tables:       {stats.get('total_tables', 0)}")
    print(f"  Visuals/Drawings:  {stats.get('total_images', 0)}")
    print(f"  Math Equations:    {stats.get('total_equations', 0)}")
    print(f"  Duration:          {duration:.2f}s")
    print(f"  SHA-256 Provenance:{res['sha256'][:16]}...")
    print("-"*70)
    print(f"  Run Artifacts Dir: {res['output_dir']}")
    print(f"  Manifest:          {res['manifest_path']}")
    print(f"  Quality Report:    {res['quality_report']}")
    for k, v in res.get("synthesized_files", {}).items():
        print(f"  Artifact ({k}): {v}")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
