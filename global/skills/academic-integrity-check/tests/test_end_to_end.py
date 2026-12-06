import json
import os
import pytest
from academic_integrity.orchestrator import run_audit


@pytest.mark.integration
@pytest.mark.benchmark
def test_end_to_end_quick_and_detailed_audit(tmp_path):
    manuscript = tmp_path / "manuscript.md"
    manuscript.write_text(
        "# Marine Propeller CFD\n\n## Introduction\nThis is a novel breakthrough method never before seen.\n\n"
        "## Results\nBlade Element Momentum Theory divides the propeller blade into independent radial strips for hydrodynamic force integration.\n",
        encoding="utf-8",
    )
    corpus = [
        {
            "doc_id": "ref_bemt",
            "title": "Marine Hydrodynamics",
            "author": "Carlton",
            "year": 2018,
            "doi_or_url": "10.1016/B978-0-08-100366-4",
            "text": "Blade Element Momentum Theory divides the propeller blade into independent radial strips for hydrodynamic force integration.",
        }
    ]
    rep_dir = tmp_path / "reports"
    res = run_audit(
        str(manuscript),
        domain="engineering",
        mode="DETAILED_AUDIT",
        corpus_docs=corpus,
        reports_dir=str(rep_dir),
    )
    assert res["domain_profile"] == "engineering"
    assert len(res["similarity_findings"]) >= 1
    assert all(f["document_location"] and f["matching_method"] for f in res["similarity_findings"])
    for fmt in ("json", "markdown", "html"):
        assert os.path.exists(res["exported_reports"][fmt])
    with open(res["exported_reports"]["json"], "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["schema_version"] == "1.0.0"
