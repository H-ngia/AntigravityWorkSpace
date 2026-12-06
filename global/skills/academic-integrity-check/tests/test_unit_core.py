import pytest
from academic_integrity.ai_audit.detector_adapter import audit_paragraph
from academic_integrity.ingestion import ingest_document
from academic_integrity.profiles_loader import load_domain_profile
from academic_integrity.similarity.corpus_index import CorpusIndex
from academic_integrity.similarity.exact_match import find_exact_overlaps
from academic_integrity.similarity.overlap_classifier import classify_overlap


@pytest.mark.unit
def test_ingestion_preserves_equations_and_sections(tmp_path):
    p = tmp_path / "sample.md"
    p.write_text(
        "# Propeller Hydrodynamics\n\n## Methods\nThe thrust coefficient is $K_T = T / (\\rho n^2 D^4)$ [1].\n\n## References\n[1] Smith 2024. https://doi.org/10.1000/test\n",
        encoding="utf-8",
    )
    doc = ingest_document(str(p))
    assert doc.title == "Propeller Hydrodynamics"
    assert len(doc.equations) == 1
    assert len(doc.references_raw) == 1


@pytest.mark.unit
@pytest.mark.benchmark
def test_exact_matching_benchmark_f1():
    corpus = {
        "src_1": "Blade Element Momentum Theory divides the propeller blade into independent radial strips for hydrodynamic force integration.",
        "src_2": "Unrelated marine corrosion study using electrochemical impedance spectroscopy in seawater.",
    }
    positives = [
        "Blade Element Momentum Theory divides the propeller blade into independent radial strips for hydrodynamic force integration.",
    ]
    negatives = [
        "A completely original sentence describing novel CAD NURBS lofting procedures for marine rudders.",
    ]
    tp = sum(1 for q in positives if any(h["doc_id"] == "src_1" for h in find_exact_overlaps(q, corpus)))
    fp = sum(1 for q in negatives if find_exact_overlaps(q, corpus))
    fn = len(positives) - tp
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    assert f1 >= 0.98


@pytest.mark.unit
@pytest.mark.regression
def test_engineering_formula_not_flagged_as_copying():
    prof = load_domain_profile("engineering")
    passage = "The nondimensional thrust coefficient is defined by $K_T = T / (\\rho n^2 D^4)$ in BEMT."
    cls = classify_overlap(passage, {"score": 0.95, "scores": {"exact": 1.0}}, prof)
    assert cls == "FORMULA_OVERLAP"


@pytest.mark.unit
def test_ai_audit_language_calibration():
    en_res = audit_paragraph("This is a short English sentence. Another sentence follows. Yet another follows.", 0, "p_0000", language="en")
    vi_res = audit_paragraph("Đây là một đoạn văn tiếng Việt ngắn để kiểm tra.", 0, "p_0000", language="vi")
    assert en_res.language_status == "VALIDATED"
    assert vi_res.language_status == "NOT VALIDATED"
