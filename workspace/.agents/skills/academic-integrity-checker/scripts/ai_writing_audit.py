"""AI-Writing Diagnostic Module.
Analyzes academic manuscripts for stylistic markers of LLM-generated prose
based on the Humanizer rules, Wikipedia Signs of AI Writing, and academic cliches.

IMPORTANT DISCLAIMER:
Confidence levels (Low, Medium, High) indicate the strength of stylistic pattern
matching, NOT a statistical probability of non-human authorship. Scientific manuscripts
often exhibit formulaic prose due to strict academic conventions.
"""

from __future__ import annotations

import re
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

_script_dir = Path(__file__).resolve().parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

try:
    from .utils import parse_sections, split_sentences
except (ImportError, ValueError):
    from utils import parse_sections, split_sentences


# 1. Classic AI stock phrases and academic clichés
ACADEMIC_AI_BUZZWORDS = [
    (r"\bdelve(?:s|d|ing)?\s+into\b", "Lạm dụng cụm từ sáo rỗng của AI ('delve into')"),
    (r"\bplays?\s+a\s+(?:pivotal|crucial|vital|paramount)\s+role\b", "Lạm dụng cụm từ sáo rỗng ('plays a pivotal/crucial role')"),
    (r"\ba\s+testament\s+to\b", "Cụm từ tán dương máy móc ('a testament to')"),
    (r"\bharnessing\s+the\s+power\s+of\b", "Khẩu hiệu tiếp thị/AI ('harnessing the power of')"),
    (r"\bseamlessly\s+integrat(?:es?|ed|ing)\b", "Tuyên bố định tính thiếu định lượng ('seamlessly integrated')"),
    (r"\bcutting-edge\s+(?:framework|methodology|solution|technology)\b", "Ngôn từ tiếp thị thổi phồng ('cutting-edge')"),
    (r"\bcomprehensive\s+(?:framework|paradigm|ecosystem)\b", "Từ ngữ bao quát chung chung thiếu chi tiết kỹ thuật"),
    (r"\bit\s+is\s+worth\s+noting\s+that\b", "Mở đầu dàn dựng rỗng ('it is worth noting that')"),
    (r"\bin\s+the\s+realm\s+of\b", "Lối hành văn khoa trương ('in the realm of')"),
    (r"\bfosters?\s+a\s+deeper\s+understanding\b", "Diễn đạt máy móc thiếu số liệu cụ thể"),
    (r"\bpaves?\s+the\s+way\s+for\b", "Cụm từ kết sáo rỗng ('paves the way for')"),
    (r"\bmultifaceted\s+nature\b", "Từ đệm sáo rỗng ('multifaceted nature')"),
]

# 2. Structural Patterns from Humanizer
# Not X but Y: e.g. "is not merely a ... but rather a ..."
NOT_X_BUT_Y_REGEX = re.compile(
    r"\b(?:is|are|was|were)\s+not\s+(?:merely|only|just)\s+([^,]+),\s*but\s+(?:rather|also|instead)\s+([^.]+)",
    re.IGNORECASE
)

# Staged openers: e.g. "In today's rapidly evolving world of..."
STAGED_OPENER_REGEX = re.compile(
    r"^(?:in\s+an\s+era\s+of|in\s+today'?s\s+rapidly|in\s+the\s+rapidly\s+evolving|with\s+the\s+advent\s+of|as\s+technology\s+continues\s+to)\b",
    re.IGNORECASE
)

# Forced triads: "accuracy, reliability, and robustness"
FORCED_TRIAD_REGEX = re.compile(
    r"\b([a-zA-Z]+),\s+([a-zA-Z]+),\s+and\s+([a-zA-Z]+)\b",
    re.IGNORECASE
)

# Ungrounded superlative claims: "unprecedented accuracy", "remarkable improvement"
SUPERLATIVE_CLAIMS_REGEX = re.compile(
    r"\b(?:unprecedented|revolutionary|groundbreaking|astonishing|remarkable|game-changing)\b",
    re.IGNORECASE
)


class AIWritingAuditor:
    """Diagnoses stylistic markers, structural patterns, and burstiness in manuscripts."""

    def audit(self, manuscript_text: str) -> List[Dict[str, Any]]:
        """Run AI writing audit on the text.
        Returns a list of structured findings.
        """
        findings: List[Dict[str, Any]] = []
        sections = parse_sections(manuscript_text)
        finding_id = 1

        for sec_name, sec_content in sections.items():
            if any(term in sec_name.lower() for term in ["reference", "tài liệu tham khảo", "bibliography"]):
                continue

            sentences = split_sentences(sec_content)
            if not sentences:
                continue

            # Analyze sentence length variance (burstiness)
            word_counts = [len(s.split()) for s in sentences]
            mean_length = statistics.mean(word_counts) if word_counts else 0
            stdev_length = statistics.stdev(word_counts) if len(word_counts) > 2 else 10.0

            # If section has many sentences with virtually identical length and low stdev, flag potential cadence monotony
            if len(sentences) >= 5 and stdev_length < 3.2 and 18 <= mean_length <= 26:
                findings.append({
                    "id": f"AI-{finding_id:03d}",
                    "section": sec_name,
                    "snippet": f"[Toàn bộ đoạn/mục gồm {len(sentences)} câu có độ dài đồng đều bất thường (Trung bình: {mean_length:.1f} từ, Độ lệch chuẩn: {stdev_length:.1f} từ)]",
                    "reason": "Nhịp điệu câu thiếu biến thiên (Low burstiness / Cadence monotony). Văn phong con người thường đan xen tự nhiên giữa câu ngắn và câu dài.",
                    "confidence": "Medium",
                    "recommendation": "Thay đổi nhịp điệu: tách các câu phức dài thành câu đơn dứt khoát, hoặc nối các mệnh đề phụ có quan hệ nhân quả trực tiếp.",
                })
                finding_id += 1

            for s_idx, sentence in enumerate(sentences):
                s_strip = sentence.strip()
                tells: List[Tuple[str, str, str]] = []  # (reason, confidence, recommendation)

                # Check 1: Not X but Y
                if NOT_X_BUT_Y_REGEX.search(s_strip):
                    tells.append((
                        "Cấu trúc đối lập sáo rỗng kiểu 'Not X but Y' (đặc trưng cấu trúc của AI).",
                        "High",
                        "Xóa vế phủ định dàn dựng; đi thẳng vào việc khẳng định bản chất kỹ thuật hoặc kết quả cụ thể.",
                    ))

                # Check 2: Staged opener
                if STAGED_OPENER_REGEX.search(s_strip):
                    tells.append((
                        "Mở đầu mang tính dàn dựng, sáo rỗng ('In an era of / In the rapidly evolving...').",
                        "High",
                        "Cắt bỏ phần dẫn nhập bao quát; bắt đầu trực tiếp bằng bối cảnh kỹ thuật hoặc mục tiêu nghiên cứu cụ thể.",
                    ))

                # Check 3: Stock academic AI buzzwords
                for pattern, desc in ACADEMIC_AI_BUZZWORDS:
                    m = re.search(pattern, s_strip, re.IGNORECASE)
                    if m:
                        matched_word = m.group(0)
                        tells.append((
                            f"{desc} (từ phát hiện: '{matched_word}').",
                            "Medium",
                            f"Thay thế '{matched_word}' bằng thuật ngữ kỹ thuật chính xác, tường minh hoặc số liệu thực nghiệm.",
                        ))

                # Check 4: Ungrounded superlative claims
                m_sup = SUPERLATIVE_CLAIMS_REGEX.search(s_strip)
                if m_sup:
                    # Check if there is an empirical number in the same sentence
                    has_number = bool(re.search(r"\d+(?:\.\d+)?%?", s_strip))
                    if not has_number:
                        tells.append((
                            f"Khẳng định định tính vượt mức ('{m_sup.group(0)}') mà không có số liệu thực nghiệm bảo chứng.",
                            "High",
                            "Thay bằng số liệu định lượng cụ thể (sai số $\\Delta\\%$, thời gian hội tụ $t$, hoặc giá trị benchmark) hoặc giảm cấp độ tuyên bố.",
                        ))

                # Check 5: One-line closer (sentence at the end of a section that merely restates the obvious)
                if s_idx == len(sentences) - 1 and len(sentences) >= 3:
                    if re.search(r"^(?:thus|in\s+summary|in\s+conclusion|overall|consequently),\s+this\s+(?:study|approach|framework)\b", s_strip, re.IGNORECASE):
                        tells.append((
                            "Câu chốt một dòng nhắc lại ý vừa nói mà không mang giá trị thông tin kỹ thuật mới.",
                            "Medium",
                            "Loại bỏ câu chốt hình thức hoặc thay thế bằng kết luận định lượng rút ra từ số liệu.",
                        ))

                # Check 6: Excessive em-dashes
                dash_count = s_strip.count("—") + s_strip.count(" - ") + s_strip.count(" -- ")
                if dash_count >= 2:
                    tells.append((
                        f"Lạm dụng dấu gạch ngang chèn mệnh đề phụ ({dash_count} lần trong 1 câu).",
                        "Low",
                        "Tách thành 2 câu độc lập hoặc dùng dấu phẩy/ngoặc đơn phù hợp với văn phong kỹ thuật chuẩn mực.",
                    ))

                # Check 7: Forced triads
                m_triad = FORCED_TRIAD_REGEX.search(s_strip)
                if m_triad:
                    w1, w2, w3 = m_triad.group(1), m_triad.group(2), m_triad.group(3)
                    if len(w1) > 4 and len(w2) > 4 and len(w3) > 4:
                        # Check if it's an abstract triad like accuracy, reliability, efficiency
                        abstract_terms = {"accuracy", "efficiency", "reliability", "robustness", "flexibility", "scalability", "precision", "stability"}
                        overlap = {w1.lower(), w2.lower(), w3.lower()}.intersection(abstract_terms)
                        if len(overlap) >= 2:
                            tells.append((
                                f"Bộ ba cưỡng ép sáo rỗng ('{w1}, {w2}, and {w3}').",
                                "Medium",
                                "Chỉ giữ lại những đặc tính kỹ thuật thực sự có phép đo hoặc số liệu kiểm chứng.",
                            ))

                # Register findings for this sentence
                for reason, conf, rec in tells:
                    snippet = s_strip[:120] + "..." if len(s_strip) > 120 else s_strip
                    findings.append({
                        "id": f"AI-{finding_id:03d}",
                        "section": sec_name,
                        "snippet": snippet,
                        "reason": reason,
                        "confidence": conf,
                        "recommendation": rec,
                    })
                    finding_id += 1

        return findings
