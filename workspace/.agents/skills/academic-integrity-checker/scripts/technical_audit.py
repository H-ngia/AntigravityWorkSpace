"""Technical Authenticity and Repository Alignment Audit Module.
Tailored specifically for PROPCON 2.5 and marine propeller CFD/BEMT scientific papers.
Cross-examines manuscript claims, algorithms, formulas, and parameters against
the actual PROPCON codebase, benchmark data, and verification logs.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

_script_dir = Path(__file__).resolve().parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

try:
    from .utils import parse_sections, split_sentences
except (ImportError, ValueError):
    from utils import parse_sections, split_sentences


# Canonical Benchmark Specifications from GEMINI.md & PROPCON configuration
CANONICAL_PROPCON_BENCHMARKS = {
    "diameter_mm": 600.0,
    "hub_diameter_mm": 90.0,
    "hub_height_mm": 100.4,
    "shaft_bore_mm": 31.5,
    "blades_default": 3,
    "sections_n": 25,
    "design_thrust_n": 1075.0,
    "v_inf_m_s": 1.0,
    "rpm_default": 300.0,
    "density_kg_m3": 1025.0,
    "airfoil_section": "naca66.dat",
    "midchord_alignment": 0.50,
}


class TechnicalAuthenticityAuditor:
    """Verifies technical authenticity, mathematical formulas, and repository consistency."""

    def __init__(self, repo_root: Optional[Path] = None):
        self.repo_root = repo_root or Path(".").resolve()
        self._code_text_cache: Optional[str] = None

    def _get_repository_code_text(self) -> str:
        """Collect all Python source code in key packages for symbol checking."""
        if self._code_text_cache is not None:
            return self._code_text_cache

        code_parts: List[str] = []
        target_dirs = ["bemt", "geometry", "cad", "mesh", "viewer", "config"]
        for tdir in target_dirs:
            dp = self.repo_root / tdir
            if dp.exists():
                for pyfile in dp.rglob("*.py"):
                    try:
                        code_parts.append(pyfile.read_text(encoding="utf-8", errors="replace"))
                    except Exception:
                        pass

        self._code_text_cache = "\n".join(code_parts)
        return self._code_text_cache

    def audit(self, manuscript_text: str) -> List[Dict[str, Any]]:
        """Run technical authenticity check on manuscript text.
        Returns a list of structured findings.
        """
        findings: List[Dict[str, Any]] = []
        finding_id = 1
        repo_code = self._get_repository_code_text()

        # Check 1: Verify Claimed Functions, Classes, and Algorithm Names
        # Look for code-like identifiers in text (e.g., `RPMPerformanceEstimator`, `BEMTSolver`, `compute_hub_friction`)
        code_identifier_matches = re.findall(r"`([a-zA-Z_][a-zA-Z0-9_]{4,})`", manuscript_text)
        checked_symbols: Set[str] = set()

        for symbol in code_identifier_matches:
            if symbol in checked_symbols:
                continue
            checked_symbols.add(symbol)

            # Skip common generic terms or language keywords
            if symbol.lower() in {"python", "numpy", "scipy", "pandas", "matplotlib", "ansys", "fluent", "step", "dxf"}:
                continue

            # Check if symbol exists in PROPCON code
            symbol_pattern = re.compile(rf"\b{re.escape(symbol)}\b")
            if not symbol_pattern.search(repo_code):
                findings.append({
                    "id": f"TECH-{finding_id:03d}",
                    "claim": f"Thuật toán / Hàm / Lớp `{symbol}` được đề cập trong bài báo",
                    "evidence": "Không tìm thấy định nghĩa hoặc lệnh gọi nào trong mã nguồn PROPCON (`bemt/`, `geometry/`, `cad/`, `mesh/`, `config/`).",
                    "issue": f"Mã nguồn hoặc thuật toán `{symbol}` không tồn tại trong repository. Có thể là tên cũ, tên giả định hoặc lỗi hallucination.",
                    "severity": "Critical",
                    "action": "Bắt buộc sửa lại đúng tên hàm/lớp đang vận hành trong repository hoặc bổ sung module thực tế.",
                })
                finding_id += 1

        # Check 2: Verify Benchmark Propeller Parameters
        # Check Diameter
        dia_match = re.search(r"\b(?:diameter|đường kính|D)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*(?:mm|m)\b", manuscript_text, re.IGNORECASE)
        if dia_match:
            val = float(dia_match.group(1))
            # Convert m to mm if val < 10
            val_mm = val * 1000.0 if val < 10.0 else val
            if abs(val_mm - CANONICAL_PROPCON_BENCHMARKS["diameter_mm"]) > 1.0 and abs(val_mm - 700.0) > 1.0 and abs(val_mm - 1600.0) > 1.0 and abs(val_mm - 2400.0) > 1.0 and abs(val_mm - 3930.0) > 1.0 and abs(val_mm - 2000.0) > 1.0:
                findings.append({
                    "id": f"TECH-{finding_id:03d}",
                    "claim": f"Đường kính chân vịt D = {val_mm} mm",
                    "evidence": f"Bộ benchmark chuẩn của PROPCON sử dụng D = {CANONICAL_PROPCON_BENCHMARKS['diameter_mm']} mm (hoặc các case thực nghiệm CFD: 700, 1600, 2400, 3930, 2000 mm).",
                    "issue": f"Thông số đường kính D = {val_mm} mm không khớp với bất kỳ case chuẩn nào trong hệ thống PROPCON 2.5.",
                    "severity": "Major",
                    "action": "Kiểm tra lại xem bản thảo đang tính toán trên mô hình nào; cập nhật đúng thông số mô hình hình học thực tế.",
                })
                finding_id += 1

        # Check Blade Count B
        blade_match = re.search(r"\b(?:blade count|số lá cánh|Z|B)\s*[:=]?\s*(\d+)\b", manuscript_text, re.IGNORECASE)
        if blade_match:
            b_val = int(blade_match.group(1))
            if b_val not in (2, 3, 4, 5, 6, 7):
                findings.append({
                    "id": f"TECH-{finding_id:03d}",
                    "claim": f"Số lá cánh B = {b_val}",
                    "evidence": "Số lá cánh chân vịt hàng hải tiêu chuẩn nằm trong khoảng 2 - 7 lá.",
                    "issue": f"Số lá cánh B = {b_val} bất thường.",
                    "severity": "Major",
                    "action": "Hiệu chỉnh lại số lá cánh phù hợp với mô hình thiết kế.",
                })
                finding_id += 1

        # Check 3: Check Mathematical Formulation Consistency
        # Check Prandtl tip loss factor formula
        if "prandtl" in manuscript_text.lower() and ("tip loss" in manuscript_text.lower() or "tổn thất mút" in manuscript_text.lower()):
            # Look for Prandtl formula: should involve (2/pi) * arccos(exp(-f))
            if "arccos" not in manuscript_text.lower() and "\\arccos" not in manuscript_text:
                findings.append({
                    "id": f"TECH-{finding_id:03d}",
                    "claim": "Công thức hệ số tổn thất mút cánh Prandtl (Prandtl tip loss factor)",
                    "evidence": "Code `bemt/performance_estimator.py` và `bemt/bemt_core.py` sử dụng công thức chuẩn: F = (2/pi) * arccos(exp(-f)).",
                    "issue": "Bản thảo nhắc tới Prandtl tip loss nhưng thiếu hàm arccos hoặc trình bày công thức không đầy đủ.",
                    "severity": "Minor",
                    "action": "Kiểm tra và chuẩn hóa công thức toán học của hệ số Prandtl theo dạng chính tắc $F = \\frac{2}{\\pi}\\arccos\\left(e^{-f}\\right)$.",
                })
                finding_id += 1

        # Check 4: Check ITTC-1957 Friction Line formula
        if "ittc-1957" in manuscript_text.lower() or "ittc 1957" in manuscript_text.lower():
            if "0.075" not in manuscript_text and "c_f" not in manuscript_text.lower() and "cf" not in manuscript_text.lower():
                findings.append({
                    "id": f"TECH-{finding_id:03d}",
                    "claim": "Đường ma sát phẳng ITTC-1957",
                    "evidence": "Mã nguồn hàm `_compute_hub_friction_torque()` sử dụng công thức ITTC-1957: C_f = 0.075 / (log10(Re) - 2)^2.",
                    "issue": "Bản thảo viện dẫn đường ma sát ITTC-1957 nhưng chưa trình bày biểu thức giải tích hoặc hệ số 0.075.",
                    "severity": "Minor",
                    "action": "Bổ sung công thức giải tích $C_f = \\frac{0.075}{(\\log_{10} Re - 2)^2}$ để người đọc có thể tái lập kết quả.",
                })
                finding_id += 1

        # Check 5: Overgeneralization beyond experimental data scope
        sections = parse_sections(manuscript_text)
        for sname, scontent in sections.items():
            if any(term in sname.lower() for term in ["conclusion", "kết luận", "discussion", "thảo luận"]):
                # Look for excessive generalizations
                if re.search(r"\b(?:all|every|mọi loại|bất kỳ)\s+(?:marine propellers|chân vịt|operating conditions)\b", scontent, re.IGNORECASE):
                    findings.append({
                        "id": f"TECH-{finding_id:03d}",
                        "claim": "Kết luận khái quát hóa cho 'mọi loại chân vịt / điều kiện vận hành'",
                        "evidence": "Hệ thống PROPCON 2.5 mới chỉ được thẩm định trên chân vịt B-Series, NACA 66 và 5 case benchmark CFD cụ thể.",
                        "issue": "Kết luận vượt quá phạm vi dữ liệu thực nghiệm đã kiểm chứng (Overgeneralization). Các tạp chí khoa học uy tín sẽ bắt bẻ luận điểm này.",
                        "severity": "Major",
                        "action": "Khu biệt rõ phạm vi áp dụng: 'Đã kiểm chứng độ tin cậy đối với chân vịt 3 lá biên dạng NACA-66 và B-Series trong dải tải trọng nghiên cứu'.",
                    })
                    finding_id += 1

        return findings
