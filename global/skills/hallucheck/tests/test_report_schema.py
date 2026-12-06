"""Tests for end-to-end pipeline, JSON Schema validation, 13-section Markdown,
HTML generation, DOCX generation, and Principle 15 compliance.
"""

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hallucheck_cli import run_hallucheck_audit
from schema_validator import validate_report_file


class TestReportSchemaAndEndToEnd(unittest.TestCase):
    def test_full_pipeline_json_schema_and_all_formats(self):
        sample_doc = """# 1. Introduction
Blade Element Momentum Theory (BEMT) evaluates hydrodynamic forces rapidly [1].
Recent CFD simulations confirm that residuals below 10^-6 guarantee experimental agreement [2].

# 2. Equations
K_T = T / (rho * n^2 * D^4).
At J = 0.50, K_T = 0.25, K_Q = 0.04, the computed efficiency is eta_0 = 0.497.

# References
[1] Lovibond, O., Elbarghthi, A. F. A., Dvorak, V., & Wen, C. (2023). "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling." *Energy Conversion and Management: X*, 18, 100349. https://doi.org/10.1016/j.ecmx.2023.100349
[2] FakeAuthor, Z. (2026). "Hallucinated Convergence Proof." *Journal of Imaginary CFD*. https://doi.org/10.9999/hallucheck.fake.999
"""
        def mock_resolver(ref):
            doi = ref["claimed_metadata"].get("doi")
            if doi == "10.1016/j.ecmx.2023.100349":
                return {
                    "doi_resolves": True,
                    "tier_reached": 5,
                    "resolved_metadata": {
                        "source": "Crossref+OpenAlex",
                        "title": "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
                        "authors": ["Lovibond, Oliver", "Wen, Chuang"],
                        "year": "2023",
                        "journal": "Energy Conversion and Management: X",
                        "abstract": "Blade Element Momentum Theory and RANS CFD evaluate hydrodynamic forces on propellers.",
                    },
                }
            if doi == "10.9999/hallucheck.fake.999":
                return {"doi_resolves": False, "tier_reached": 1, "resolved_metadata": None}
            return None

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            j_path = tmp / "report.json"
            m_path = tmp / "report.md"
            h_path = tmp / "report.html"
            d_path = tmp / "report.docx"

            res = run_hallucheck_audit(
                source=sample_doc,
                is_raw_text=True,
                mode="full",
                online=False,
                custom_resolver=mock_resolver,
                json_out=j_path,
                md_out=m_path,
                html_out=h_path,
                docx_out=d_path,
            )

            self.assertTrue(res["schema_valid"])
            valid_file, errs = validate_report_file(j_path)
            self.assertTrue(valid_file, f"Schema validation errors: {errs}")

            self.assertTrue(m_path.exists())
            self.assertTrue(h_path.exists())
            self.assertTrue(d_path.exists())

            md_text = m_path.read_text(encoding="utf-8")
            required_headings = [
                "## 1. Executive Summary",
                "## 2. Scope",
                "## 3. Audit Methodology",
                "## 4. Reference Verification",
                "## 5. Citation Integrity",
                "## 6. Hallucination Findings",
                "## 7. Equation and Numerical Findings",
                "## 8. Evidence Table",
                "## 9. Severity Assessment",
                "## 10. Recommended Corrections",
                "## 11. Unverified Claims",
                "## 12. Limitations",
                "## 13. Final Audit Status",
            ]
            for h in required_headings:
                self.assertIn(h, md_text, f"Missing required Markdown section: {h}")

            self.assertNotIn("100% hallucination-free", md_text.lower())
            self.assertEqual(res["report"]["final_audit_status"], "CRITICAL_INTEGRITY_FAILURE")


if __name__ == "__main__":
    unittest.main()
