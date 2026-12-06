"""Unit tests for `contradiction_detector.py` — context-aware cross-section/table/source conflict detection."""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from claim_extractor import extract_claims
from contradiction_detector import detect_contradictions
from document_parser import parse_document


class TestContradictionDetection(unittest.TestCase):
    def test_operating_condition_difference_not_false_contradiction(self):
        doc_text = """# Results
At J = 0.40, efficiency eta_0 = 0.510 was observed.
At J = 0.80, efficiency eta_0 = 0.720 was observed.
"""
        parsed = parse_document(doc_text, is_raw_text=True)
        claims = extract_claims(parsed)
        res = detect_contradictions(claims, parsed)
        high_or_crit = [f for f in res["findings"] if f["severity"] in ("CRITICAL", "HIGH")]
        self.assertEqual(len(high_or_crit), 0)
        self.assertTrue(any(c["contradiction_type"] == "apparent_contradiction_requiring_context" for c in res["contradictions"]))

    def test_same_condition_prose_vs_table_contradiction_flagged(self):
        doc_text = """# Abstract
At J = 0.60, the propeller achieved eta_0 = 0.637.

# Results
At J = 0.60, eta_0 = 0.785 in steady testing.

| J | K_T | K_Q | eta_0 |
| :---: | :---: | :---: | :---: |
| 0.60 | 0.200 | 0.030 | 0.637 |
"""
        parsed = parse_document(doc_text, is_raw_text=True)
        claims = extract_claims(parsed)
        res = detect_contradictions(claims, parsed)
        self.assertTrue(any(c["contradiction_type"] == "numerical_inconsistency" for c in res["contradictions"]))
        self.assertTrue(any(f["severity"] == "HIGH" for f in res["findings"]))

    def test_abstract_vs_conclusion_polarity_and_scope_conflict(self):
        doc_text = """# Abstract
The redesigned tip rake increases thrust relative to the baseline geometry.

# Methodology
Simulations were performed assuming laminar only steady inflow at a single advance ratio.

# Conclusion
The method decreases thrust slightly and is universally applicable across all operating regimes.
"""
        parsed = parse_document(doc_text, is_raw_text=True)
        claims = extract_claims(parsed)
        res = detect_contradictions(claims, parsed)
        ctypes = {c["contradiction_type"] for c in res["contradictions"]}
        self.assertIn("direct_contradiction", ctypes)
        self.assertIn("scope_inconsistency", ctypes)


if __name__ == "__main__":
    unittest.main()
