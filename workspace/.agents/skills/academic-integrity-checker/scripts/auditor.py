"""Master Orchestrator for Academic Integrity and Manuscript Audit.
CLI & Programmatic entry point supporting modular and comprehensive audits:
  - CHECK MANUSCRIPT
  - CHECK PLAGIARISM
  - CHECK AI
  - CHECK CITATIONS
  - CHECK TECHNICAL
  - CHECK FINAL
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_script_dir = Path(__file__).resolve().parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

try:
    from .ai_writing_audit import AIWritingAuditor
    from .citation_audit import CitationAuditor
    from .report_generator import generate_markdown_report
    from .similarity_audit import SimilarityAuditor
    from .technical_audit import TechnicalAuthenticityAuditor
    from .utils import read_document_file
except (ImportError, ValueError):
    from ai_writing_audit import AIWritingAuditor
    from citation_audit import CitationAuditor
    from report_generator import generate_markdown_report
    from similarity_audit import SimilarityAuditor
    from technical_audit import TechnicalAuthenticityAuditor
    from utils import read_document_file


class ManuscriptAuditor:
    """Master Coordinator for academic manuscript integrity audits."""

    def __init__(
        self,
        repo_root: Optional[Path] = None,
        corpus_dirs: Optional[List[Path]] = None,
        check_online_doi: bool = True,
    ):
        self.repo_root = repo_root or Path(".").resolve()
        self.corpus_dirs = corpus_dirs or [
            self.repo_root / "Document",
            self.repo_root / "test",
        ]
        self.check_online_doi = check_online_doi

        # Sub-auditors
        self.sim_auditor = SimilarityAuditor(corpus_dirs=self.corpus_dirs)
        self.ai_auditor = AIWritingAuditor()
        self.cit_auditor = CitationAuditor(check_online_doi=self.check_online_doi)
        self.tech_auditor = TechnicalAuthenticityAuditor(repo_root=self.repo_root)

    def run_audit(
        self,
        manuscript_path: str | Path,
        mode: str = "all",
    ) -> Dict[str, Any]:
        """Execute audit on a target manuscript according to specified mode."""
        p = Path(manuscript_path)
        if not p.exists():
            raise FileNotFoundError(f"Manuscript not found: {manuscript_path}")

        raw_text = read_document_file(p)
        mode = mode.lower()

        sim_findings: List[Dict[str, Any]] = []
        ai_findings: List[Dict[str, Any]] = []
        cit_findings: List[Dict[str, Any]] = []
        tech_findings: List[Dict[str, Any]] = []

        tools_used: List[str] = []
        limitations: List[str] = []

        # Scope definition
        if mode in ("all", "final"):
            audit_scope = "Toàn diện 4 giai đoạn (Plagiarism/Similarity, AI-Writing, Citations, Technical Authenticity)"
        elif mode == "plagiarism":
            audit_scope = "Chuyên biệt Đạo văn & Trùng lặp (Similarity & Plagiarism Audit)"
        elif mode == "ai":
            audit_scope = "Chuyên biệt Chẩn đoán Văn phong Máy móc (AI-Writing Diagnostic)"
        elif mode == "citations":
            audit_scope = "Chuyên biệt Thẩm định Trích dẫn & DOI (Citation & Reference Verification)"
        elif mode == "technical":
            audit_scope = "Chuyên biệt Thẩm định Tính xác thực Kỹ thuật (Technical Authenticity & Repository Alignment)"
        else:
            audit_scope = f"Tùy biến ({mode})"

        # 1. Similarity
        if mode in ("all", "final", "plagiarism"):
            tools_used.append("Local N-gram Shingle & Jaccard Matcher")
            limitations.append("Kiểm tra sơ bộ trên cơ sở dữ liệu tài liệu nội bộ; không truy cập kho CSDL toàn cầu của Turnitin/iThenticate.")
            sim_findings = self.sim_auditor.audit(raw_text, current_file_path=str(p))

        # 2. AI-Writing
        if mode in ("all", "final", "ai"):
            tools_used.append("Humanizer Heuristic Engine & Stylometric Burstiness Analyzer")
            limitations.append("Đánh giá dựa trên mẫu hình ngữ phong học (Stylometric indicators); không khẳng định chắc chắn 100% danh tính tác giả.")
            ai_findings = self.ai_auditor.audit(raw_text)

        # 3. Citations
        if mode in ("all", "final", "citations"):
            tools_used.append("CrossRef Public REST API Live DOI Resolver & Cross-Referencer")
            if not self.check_online_doi:
                limitations.append("Chế độ ngoại tuyến (Offline Mode): Kiểm tra định dạng và trích dẫn chéo; không kiểm tra trạng thái DOI trực tiếp trên CrossRef.")
            cit_findings = self.cit_auditor.audit(raw_text)

        # 4. Technical
        if mode in ("all", "final", "technical"):
            tools_used.append("PROPCON Codebase & Benchmark Parameter Auditor")
            limitations.append("Đối chiếu trực tiếp với mã nguồn và kịch bản benchmark hiện có trong repository PROPCON.")
            tech_findings = self.tech_auditor.audit(raw_text)

        report_md = generate_markdown_report(
            manuscript_name=p.name,
            audit_scope=audit_scope,
            tools_used=tools_used,
            limitations=limitations,
            sim_findings=sim_findings,
            ai_findings=ai_findings,
            cit_findings=cit_findings,
            tech_findings=tech_findings,
        )

        return {
            "manuscript_path": str(p),
            "mode": mode,
            "report_md": report_md,
            "sim_findings": sim_findings,
            "ai_findings": ai_findings,
            "cit_findings": cit_findings,
            "tech_findings": tech_findings,
        }


def main():
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Academic Integrity and Manuscript Audit Tool for PROPCON.")
    parser.add_argument("--manuscript", "-m", required=True, help="Path to manuscript file (.md, .docx, .txt, .tex)")
    parser.add_argument(
        "--mode",
        choices=["all", "plagiarism", "ai", "citations", "technical", "final"],
        default="all",
        help="Audit mode (default: all)",
    )
    parser.add_argument("--repo-dir", default=".", help="Root directory of PROPCON repository")
    parser.add_argument("--output", "-o", help="Optional path to output markdown report file")
    parser.add_argument("--no-online", action="store_true", help="Disable online CrossRef API calls")

    args = parser.parse_args()

    auditor = ManuscriptAuditor(
        repo_root=Path(args.repo_dir),
        check_online_doi=not args.no_online,
    )

    try:
        result = auditor.run_audit(args.manuscript, mode=args.mode)
        report_text = result["report_md"]

        if args.output:
            out_p = Path(args.output)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(report_text, encoding="utf-8")
            print(f"[OK] Report saved to: {out_p.resolve()}")
        else:
            print(report_text)

    except Exception as e:
        print(f"[ERROR] Audit failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
