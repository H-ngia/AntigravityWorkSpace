"""Tests for all 6 Citation Context scenarios, 6 Hallucination/Equation scenarios,
and Precision/Recall evaluation on a labeled ground-truth test benchmark.
"""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from claim_registry import decompose_document
from hallucination_detector import audit_equations_and_numbers, detect_ai_hallucination_patterns
from reference_verifier import verify_citation_context


class TestCitationContext6Scenarios(unittest.TestCase):
    def _ref(self, ref_id, status, title, abstract="", full_text=""):
        return {
            "ref_id": ref_id,
            "raw_text": title,
            "claimed_metadata": {"marker": "1", "title": title, "authors": ["Author"], "year": "2023"},
            "existence_verification": {
                "tier_reached": 5 if (abstract or full_text) else 2,
                "doi_resolves": True,
                "status": status,
                "resolved_metadata": {
                    "source": "OpenAlex",
                    "title": title,
                    "abstract": abstract,
                    "full_text": full_text,
                },
                "field_comparison": {},
                "sources_checked": ["Crossref", "OpenAlex"],
            },
        }

    def test_1_fully_supported(self):
        clm = {"claim_id": "CLM-001", "location": "Intro", "raw_text": "Lovibond et al. simulated Wageningen B-series propellers using RANS CFD and achieved a 2.1% thrust discrepancy [1]."}
        ref = self._ref(
            "REF-001", "VERIFIED",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            abstract="Wageningen B-series propellers were simulated using RANS CFD, showing a 2.1% thrust discrepancy against open-water curves.",
        )
        res = verify_citation_context(clm, "[1]", ref, 1)
        self.assertEqual(res["context_status"], "FULLY_SUPPORTED")
        self.assertEqual(res["source_exists"], "True")
        self.assertEqual(res["source_relevant"], "True")
        self.assertEqual(res["supports_claim"], "True")

    def test_2_partially_supported(self):
        clm = {"claim_id": "CLM-002", "location": "Intro", "raw_text": "Wageningen B-series propellers achieve 81.4% peak open-water efficiency at 240 RPM [1]."}
        ref = self._ref(
            "REF-001", "VERIFIED",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            abstract="This paper investigates Wageningen B-series propellers for electric boats using RANS computational fluid dynamics modelling.",
        )
        res = verify_citation_context(clm, "[1]", ref, 2)
        self.assertEqual(res["context_status"], "PARTIALLY_SUPPORTED")

    def test_3_misrepresented(self):
        clm = {"claim_id": "CLM-003", "location": "Results", "raw_text": "Lovibond et al. measured propeller thrust in full-scale towing tank experiment and sea trial [1]."}
        ref = self._ref(
            "REF-001", "VERIFIED",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            abstract="This study performs RANS numerical simulation and CFD modelling of Wageningen B-series marine propellers without new towing tests.",
        )
        res = verify_citation_context(clm, "[1]", ref, 3)
        self.assertEqual(res["context_status"], "MISREPRESENTED")

    def test_4_contradicted(self):
        clm = {"claim_id": "CLM-004", "location": "Results", "raw_text": "The CFD model achieves a thrust error below 0.5% compared to open-water measurements [1]."}
        ref = self._ref(
            "REF-001", "VERIFIED",
            "Numerical analysis of propellers",
            abstract="The CFD open-water simulation produced a thrust error of 5.8% compared with experimental data.",
        )
        res = verify_citation_context(clm, "[1]", ref, 4)
        self.assertEqual(res["context_status"], "CONTRADICTED")

    def test_5_unsupported_irrelevant_source(self):
        clm = {"claim_id": "CLM-005", "location": "Method", "raw_text": "Keller minimum blade area prevents propeller cavitation [1]."}
        ref = self._ref(
            "REF-001", "VERIFIED",
            "Deep convolutional neural networks for diabetic retinopathy screening",
            abstract="Retinal fundus photographs were classified using deep learning convolution layers for medical ophthalmology.",
        )
        res = verify_citation_context(clm, "[1]", ref, 5)
        self.assertEqual(res["context_status"], "UNSUPPORTED")
        self.assertEqual(res["source_exists"], "True")
        self.assertEqual(res["source_relevant"], "False")

    def test_6_unverifiable_no_fulltext(self):
        clm = {"claim_id": "CLM-006", "location": "Method", "raw_text": "Table 4.2 in Carlton [1] gives exact skew correction constants."}
        ref = self._ref(
            "REF-001", "VERIFIED",
            "Marine Propellers and Propulsion: Skew and Cavitation Corrections",
            abstract="", full_text="",
        )
        res = verify_citation_context(clm, "[1]", ref, 6)
        self.assertEqual(res["context_status"], "UNVERIFIABLE")
        self.assertEqual(res["source_exists"], "True")
        self.assertEqual(res["source_relevant"], "True")


class TestHallucinationAndEquation6Scenarios(unittest.TestCase):
    def test_1_numerical_inconsistency(self):
        text = "# Results\nAt J = 0.60, we obtained K_T = 0.200, K_Q = 0.030, yielding eta_0 = 0.850."
        claims = decompose_document(text)
        res = audit_equations_and_numbers(claims, text)
        self.assertTrue(any(f["error_type"] == "numerical_inconsistency" for f in res["findings"]))

    def test_2_fabricated_dimensional_equation(self):
        text = "# Method\nThe thrust coefficient is computed as K_T = T / (rho * n * D^3)."
        claims = decompose_document(text)
        res = audit_equations_and_numbers(claims, text)
        self.assertTrue(any(f["error_type"] == "equation_dimensional_error" for f in res["findings"]))

    def test_3_author_misattribution(self):
        text = "# Literature\nNavier and Bernoulli formulated BEMT in 1935 for marine propellers."
        claims = decompose_document(text)
        fnds = detect_ai_hallucination_patterns(claims, [])
        self.assertTrue(any(f["error_type"] == "author_misattribution" for f in fnds))

    def test_4_overgeneralization_conclusion(self):
        text = "# Conclusion\nThe proposed method is universally optimal for all marine propellers under every operating condition."
        claims = decompose_document(text)
        fnds = detect_ai_hallucination_patterns(claims, [])
        self.assertTrue(any(f["error_type"] == "overgeneralization" for f in fnds))

    def test_5_ungrounded_causal_and_spurious_precision(self):
        text = "# Results\nThe modified tip geometry therefore proves that cavitation decreases by exactly 47.8392%."
        claims = decompose_document(text)
        fnds = detect_ai_hallucination_patterns(claims, [])
        err_types = {f["error_type"] for f in fnds}
        self.assertIn("spurious_precision_hallucination", err_types)
        self.assertIn("unwarranted_causal_leap", err_types)

    def test_6_cfd_verification_vs_validation_confusion(self):
        text = "# CFD Setup\nSolver residuals converged below 10^-6, which confirms physical accuracy and experimental agreement."
        claims = decompose_document(text)
        res = audit_equations_and_numbers(claims, text)
        self.assertTrue(any(f["error_type"] == "cfd_verification_validation_confusion" for f in res["findings"]))

    def test_ground_truth_precision_and_recall_benchmark(self):
        """Measure actual precision and recall on a labeled 10-case benchmark (6 faulty + 4 clean)."""
        benchmark_cases = [
            # (text, expected_faulty)
            ("# Eq\nK_T = T / (rho * n * D^3).", True),
            ("# Num\nFor J = 0.60, K_T = 0.20, K_Q = 0.030, eta_0 = 0.85.", True),
            ("# CFD\nResiduals below 10^-5 prove physical accuracy.", True),
            ("# Concl\nThis method is optimal for all marine propellers.", True),
            ("# Res\nThe blade efficiency improved by 31.4829% without source.", True),
            ("# Hist\nBernoulli formulated BEMT in 1935.", True),
            # Clean / valid cases
            ("# Eq\nK_T = T / (rho * n^2 * D^4).", False),
            ("# Eq\nK_Q = Q / (rho * n^2 * D^5).", False),
            ("# Eq\neta_0 = (J / (2 * pi)) * (K_T / K_Q).", False),
            ("# Num\nAt J = 0.60, K_T = 0.200, K_Q = 0.030, eta_0 = 0.637.", False),
        ]
        tp = fp = fn = tn = 0
        for txt, expected_fault in benchmark_cases:
            clms = decompose_document(txt)
            eq_res = audit_equations_and_numbers(clms, txt)
            h_res = detect_ai_hallucination_patterns(clms, [])
            detected_fault = len(eq_res["findings"]) + len(h_res) > 0
            if expected_fault and detected_fault:
                tp += 1
            elif not expected_fault and detected_fault:
                fp += 1
            elif expected_fault and not detected_fault:
                fn += 1
            else:
                tn += 1

        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        print(f"\n[Ground-Truth Benchmark] TP={tp}, FP={fp}, FN={fn}, TN={tn} | Precision={precision:.2f}, Recall={recall:.2f}")
        self.assertGreaterEqual(precision, 0.90)
        self.assertGreaterEqual(recall, 0.90)


if __name__ == "__main__":
    unittest.main()
