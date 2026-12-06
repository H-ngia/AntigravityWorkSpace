"""Unit tests for `evidence_retriever.py` and `evidence_matcher.py` (Evidence Matrix)."""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from citation_context import verify_citation_context_v2
from evidence_matcher import (
    build_evidence_matrix,
    render_evidence_matrix_html,
    render_evidence_matrix_markdown,
)
from evidence_retriever import retrieve_evidence_for_pair
from schema_validator import validate_against_schema


class TestEvidenceMatchingAndMatrix(unittest.TestCase):
    def test_full_text_and_abstract_evidence_grounding_and_matrix_render(self):
        clm1 = {
            "claim_id": "CLM-001",
            "location": "2. Results",
            "claim_text": "At J = 0.60, wind tunnel measurements recorded thrust K_T = 0.215 in Table 2 [1].",
            "raw_text": "At J = 0.60, wind tunnel measurements recorded thrust K_T = 0.215 in Table 2 [1].",
            "citations": ["[1]"],
            "verification_status": "UNVERIFIABLE",
        }
        ref1 = {
            "ref_id": "REF-001",
            "claimed_metadata": {"marker": "1", "doi": "10.1016/test.1", "title": "Wind tunnel tests"},
            "existence_verification": {
                "status": "VERIFIED",
                "tier_reached": 5,
                "sources_checked": ["LocalPDF"],
                "resolved_metadata": {
                    "source": "LocalFile:paper1.pdf",
                    "title": "Wind tunnel tests of propellers",
                    "authors": ["Smith, J."],
                    "year": "2024",
                    "doi": "10.1016/test.1",
                    "full_text": "<!-- Page 4 -->\nTable 2 reports wind tunnel measurements at J = 0.60 yielding thrust K_T = 0.215.",
                },
            },
        }
        ev1 = retrieve_evidence_for_pair(clm1, ref1, 1)
        ca1 = verify_citation_context_v2(clm1, "[1]", ref1, ev1, 1)
        clm1["verification_status"] = "VERIFIED"

        self.assertEqual(ev1["evidence_level"], "full_text")
        self.assertEqual(ev1["page_or_section"], "Page 4")
        self.assertIn("Table 2", ev1["element_location"])
        valid, errs = validate_against_schema(ev1, "evidence.schema.json")
        self.assertTrue(valid, f"Evidence schema errors: {errs}")

        matrix = build_evidence_matrix([clm1], [ref1], [ca1], [ev1])
        self.assertEqual(len(matrix["rows"]), 1)
        self.assertEqual(matrix["rows"][0]["support"], "Direct")
        self.assertEqual(matrix["rows"][0]["status"], "Verified")

        md_str = render_evidence_matrix_markdown(matrix, audit_id="HCHK-20261115-TEST01")
        html_str = render_evidence_matrix_html(matrix)
        self.assertIn("CLM-001", md_str)
        self.assertIn("Evidence snippet", md_str)
        self.assertIn("<table>", html_str)


if __name__ == "__main__":
    unittest.main()
