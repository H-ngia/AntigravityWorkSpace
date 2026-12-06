"""Unit tests for `numerical_audit.py`, `equation_audit.py`, `audit_database.py`,
`orchestrator.py` (QUICK/FULL/DEEP modes), and PART XIII 6-Metric Ground-Truth Benchmark.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_database import compare_audits, list_audits, load_audit
from citation_context import verify_citation_context_v2
from claim_extractor import extract_claims, extract_claims_from_text
from document_parser import parse_document
from equation_audit import audit_cfd_13_point_integrity, audit_equations_four_axes
from evidence_retriever import retrieve_evidence_for_pair
from numerical_audit import audit_numerical_integrity
from orchestrator import run_audit
from reference_parser import parse_references
from reference_verifier import verify_single_reference


class TestNumericalEquationDbAndBenchmark(unittest.TestCase):
    def test_numerical_recomputation_eta0_advance_ratio_and_percentage(self):
        doc = """# Results
Operating at V = 1.08 m/s, D = 600 mm, n = 3.0 rps, the propeller ran at J = 0.60.
The measured points are K_T = 0.200, K_Q = 0.030, eta_0 = 0.637.
Compared to baseline drag, thrust loss reduced from 200 to 150 (45.0%).

| J | K_T | K_Q | eta_0 |
| :---: | :---: | :---: | :---: |
| 0.50 | 0.250 | 0.040 | 0.497 |
"""
        parsed = parse_document(doc, is_raw_text=True)
        claims = extract_claims(parsed)
        res = audit_numerical_integrity(claims, parsed)
        self.assertGreaterEqual(len(res["recomputations"]), 4)
        # Percentage claim (200 -> 150 is 25%, claimed 45%) must FAIL
        pct_fails = [r for r in res["recomputations"] if "%" in r["units"] and r["assessment"] == "FAIL"]
        self.assertEqual(len(pct_fails), 1)
        # Clean J, eta_0 and table row must PASS
        passes = [r for r in res["recomputations"] if r["assessment"] == "PASS"]
        self.assertGreaterEqual(len(passes), 3)

    def test_four_axis_equation_and_cfd_13_point_audit(self):
        doc = """# 2. Methodology
Where T is thrust, Q is torque, rho is seawater density, n is rotational speed, and D is diameter.
K_T = T / (rho * n^2 * D^4).
CFD simulations used ANSYS Fluent with poly-hexcore mesh and k-omega SST model; residuals converged below 10^-6 which confirms experimental agreement.
"""
        parsed = parse_document(doc, is_raw_text=True)
        claims = extract_claims(parsed)
        eq4 = audit_equations_four_axes(claims, parsed)
        self.assertEqual(len(eq4["equation_audits"]), 1)
        self.assertEqual(eq4["equation_audits"][0]["mathematical_correctness"], "VERIFIED")

        cfd = audit_cfd_13_point_integrity(claims, parsed)
        self.assertTrue(cfd["applicable"])
        self.assertEqual(cfd["checklist"]["experimental_validation"], "MISSING")
        self.assertTrue(any(f["error_type"] == "unsupported_validation_claim" for f in cfd["findings"]))

    def test_orchestrator_quick_full_deep_modes_and_audit_database_diff(self):
        sample_v2 = FIXTURES_DIR / "sample_manuscript_v2.md"

        def mock_res(ref):
            doi = (ref["claimed_metadata"].get("doi") or "").lower()
            if "10.1016/j.ecmx.2023.100349" in doi:
                return {
                    "doi_resolves": True,
                    "tier_reached": 5,
                    "resolved_metadata": {
                        "source": "Crossref+OpenAlex",
                        "doi": doi,
                        "title": "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
                        "authors": ["Lovibond, Oliver", "Elbarghthi, Anas F. A.", "Dvorak, Vaclav", "Wen, Chuang"],
                        "year": "2023",
                        "journal": "Energy Conversion and Management: X",
                        "abstract": "Blade Element Momentum Theory and CFD evaluate rotating propeller loads and open-water performance.",
                        "url": f"https://doi.org/{doi}",
                    },
                }
            if "10.9999" in doi:
                return {"doi_resolves": False, "tier_reached": 1, "resolved_metadata": None}
            return None

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            db_dir = tmp_dir / "audit_db"

            # Run QUICK mode
            q_out = run_audit(sample_v2, mode="QUICK", online=False, custom_resolver=mock_res)
            self.assertTrue(q_out["schema_valid"])
            self.assertEqual(q_out["report"]["scope"]["audit_mode"], "QUICK")

            # Run DEEP mode run 1
            d1_out = run_audit(
                sample_v2,
                mode="DEEP",
                online=False,
                custom_resolver=mock_res,
                json_out=tmp_dir / "deep1.json",
                md_out=tmp_dir / "deep1.md",
                matrix_md_out=tmp_dir / "matrix1.md",
                html_out=tmp_dir / "deep1.html",
                db_dir=db_dir,
            )
            self.assertTrue(d1_out["schema_valid"])
            self.assertEqual(d1_out["db_record"]["file_version"], 1)
            self.assertIn("Section A", d1_out["markdown"])
            self.assertIn("Section D", d1_out["markdown"])
            self.assertIn("Section I", d1_out["markdown"])
            self.assertTrue((tmp_dir / "matrix1.md").exists())
            self.assertNotIn("the manuscript contains no hallucinations", d1_out["markdown"].lower())

            # Run DEEP mode run 2 on modified text (verify DB preserves v1 and tracks v2 diff)
            modified_text = sample_v2.read_text(encoding="utf-8").replace(
                "The method is universally optimal for all marine propellers.",
                "The method applies to the evaluated open-water propeller geometry.",
            )
            mod_file = tmp_dir / "sample_v2_rev2.md"
            mod_file.write_text(modified_text, encoding="utf-8")

            d2_out = run_audit(mod_file, mode="DEEP", online=False, custom_resolver=mock_res, db_dir=db_dir)
            history = list_audits(db_dir=db_dir)
            self.assertEqual(len(history), 2)
            self.assertIsNotNone(load_audit(d1_out["report"]["audit_id"], db_dir=db_dir))
            diff = compare_audits(d1_out["report"]["audit_id"], d2_out["report"]["audit_id"], db_dir=db_dir)
            self.assertTrue(diff["hash_changed"])
            self.assertGreaterEqual(len(diff["added_claims"]), 1)

    def test_ground_truth_6_metric_benchmark(self):
        """Evaluate all 6 PART XIII benchmark metrics on fixtures/ground_truth_benchmark.json."""
        gt = json.loads((FIXTURES_DIR / "ground_truth_benchmark.json").read_text(encoding="utf-8"))

        # 1. Reference Verification Accuracy & FP/FN
        ref_correct = 0
        tp = fp = fn = tn = 0
        for rc in gt["reference_cases"]:
            refs = parse_references(rc["raw_text"])
            verify_single_reference(refs[0], online=False, custom_resolver=lambda _r, m=rc["mock_resolved"]: m)
            got_status = refs[0]["reference_status"]
            if got_status == rc["expected_v2_status"]:
                ref_correct += 1
            detected_fault = got_status in ("FABRICATED_REFERENCE", "DOI_MISMATCH", "METADATA_MISMATCH", "VERIFIED_PARTIAL_MATCH", "DOI_NOT_FOUND", "REFERENCE_NOT_FOUND")
            if rc["expected_faulty"] and detected_fault:
                tp += 1
            elif not rc["expected_faulty"] and detected_fault:
                fp += 1
            elif rc["expected_faulty"] and not detected_fault:
                fn += 1
            else:
                tn += 1

        # 2. Claim Classification Accuracy & Text Fault Detection
        claim_correct = 0
        claim_total = len(gt["citation_cases"]) + len(gt["text_audit_cases"])
        for tc in gt["text_audit_cases"]:
            clms = extract_claims_from_text(tc["text"])
            if clms and clms[0]["claim_type"] == tc["expected_claim_type"]:
                claim_correct += 1
            out = run_audit(tc["text"], is_raw_text=True, mode="FULL", online=False)
            detected = any(f["severity"] in ("CRITICAL", "HIGH", "MEDIUM") for f in out["report"]["findings"])
            if tc["expected_faulty"] and detected:
                tp += 1
            elif not tc["expected_faulty"] and detected:
                fp += 1
            elif tc["expected_faulty"] and not detected:
                fn += 1
            else:
                tn += 1

        # 3. Citation Support Classification Accuracy & Evidence Extraction Completeness
        cit_correct = 0
        ev_complete = 0
        ev_expected = 0
        citation_source_map = {
            "GT-CIT-01": {
                "ref_status": "VERIFIED",
                "resolved": {"source": "OpenAlex", "title": "CFD Electric Boat Propellers", "abstract": "CFD analysis models open-water thrust and torque for electric boat propellers accurately."},
            },
            "GT-CIT-02": {
                "ref_status": "VERIFIED",
                "resolved": {"source": "Crossref", "title": "Reinforcement learning sorting", "abstract": "Neural network sorting algorithms reduce memory swap operations in graph databases."},
            },
            "GT-CIT-03": {
                "ref_status": "VERIFIED",
                "resolved": {"source": "OpenAlex", "title": "Cavitation noise of skewed propellers", "abstract": "Experiments show increasing blade skew decreases cavitation tip vortex noise consistently."},
            },
            "GT-CIT-04": {
                "ref_status": "VERIFIED",
                "resolved": {"source": "OpenAlex", "title": "CFD wake cavitation hypothesis", "abstract": "Numerical CFD simulations may suggest that wake cavitation could decrease."},
            },
            "GT-CIT-05": {
                "ref_status": "UNVERIFIABLE",
                "resolved": {},
            },
        }
        for cc in gt["citation_cases"]:
            clms = extract_claims_from_text(cc["claim_text"])
            if clms and clms[0]["claim_type"] == cc["claim_type"]:
                claim_correct += 1
            src = citation_source_map[cc["id"]]
            ref = {
                "ref_id": "REF-001",
                "claimed_metadata": {"marker": "1", "title": src["resolved"].get("title", "Tank Test")},
                "existence_verification": {
                    "status": src["ref_status"],
                    "tier_reached": 5 if src["resolved"] else 1,
                    "sources_checked": ["Crossref"],
                    "resolved_metadata": src["resolved"],
                },
            }
            ev = retrieve_evidence_for_pair(clms[0], ref, 1)
            ca = verify_citation_context_v2(clms[0], "[1]", ref, ev, 1)
            if ca["support_classification"] == cc["expected_support"]:
                cit_correct += 1
            if cc["has_evidence"]:
                ev_expected += 1
                if ev["evidence_text"] and ev["page_or_section"] != "Unavailable":
                    ev_complete += 1

        ref_acc = ref_correct / len(gt["reference_cases"])
        fpr = fp / (fp + tn) if (fp + tn) else 0.0
        fnr = fn / (tp + fn) if (tp + fn) else 0.0
        claim_acc = claim_correct / claim_total
        cit_acc = cit_correct / len(gt["citation_cases"])
        ev_comp = ev_complete / ev_expected if ev_expected else 0.0

        print(
            f"\n[Ground-Truth 6-Metric Benchmark v2] "
            f"RefAcc={ref_acc:.2f} | FPR={fpr:.2f} | FNR={fnr:.2f} | "
            f"ClaimAcc={claim_acc:.2f} | CitAcc={cit_acc:.2f} | EvComp={ev_comp:.2f} "
            f"(TP={tp}, FP={fp}, FN={fn}, TN={tn})"
        )
        self.assertGreaterEqual(ref_acc, 0.90)
        self.assertLessEqual(fpr, 0.10)
        self.assertLessEqual(fnr, 0.10)
        self.assertGreaterEqual(claim_acc, 0.90)
        self.assertGreaterEqual(cit_acc, 0.90)
        self.assertGreaterEqual(ev_comp, 0.90)


if __name__ == "__main__":
    unittest.main()
