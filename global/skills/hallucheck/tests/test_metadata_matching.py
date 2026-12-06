"""Tests for all 9 Reference & Metadata Matching scenarios required in Stage VI."""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from citation_parser import cross_reference_citations, extract_bibliography
from reference_verifier import verify_single_reference


# Deterministic mock resolver for exact reproducible coverage of all 9 reference cases
MOCK_DB = {
    "10.1016/j.ecmx.2023.100349": {
        "doi_resolves": True,
        "tier_reached": 5,
        "resolved_metadata": {
            "source": "Crossref+OpenAlex",
            "doi": "10.1016/j.ecmx.2023.100349",
            "title": "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            "authors": ["Lovibond, Oliver", "Elbarghthi, Anas F.A.", "Dvorak, Vaclav", "Wen, Chuang"],
            "year": "2023",
            "journal": "Energy Conversion and Management: X",
        },
    },
    "10.1038/s41586-020-2649-2": {
        "doi_resolves": True,
        "tier_reached": 2,
        "resolved_metadata": {
            "source": "Crossref",
            "doi": "10.1038/s41586-020-2649-2",
            "title": "Array programming with NumPy",
            "authors": ["Harris, Charles R.", "Millman, K. Jarrod"],
            "year": "2020",
            "journal": "Nature",
        },
    },
    "10.9999/fake.doi.2026.0001": {
        "doi_resolves": False,
        "tier_reached": 1,
        "resolved_metadata": None,
    },
}


def _mock_resolver(ref):
    cm = ref["claimed_metadata"]
    doi = cm.get("doi")
    if doi and doi in MOCK_DB:
        return MOCK_DB[doi]
    title = (cm.get("title") or "").lower()
    if "design of optimum propellers" in title:
        return {
            "doi_resolves": True,
            "tier_reached": 4,
            "resolved_metadata": {
                "source": "OpenAlex Search",
                "doi": "10.2514/3.23779",
                "title": "Design of optimum propellers",
                "authors": ["Adkins, Charles N.", "Liebeck, Robert H."],
                "year": "1994",
                "journal": "Journal of Propulsion and Power",
            },
        }
    return None


class TestMetadataMatching9Scenarios(unittest.TestCase):
    def _make_ref(self, marker, title, authors, journal, year, doi=None):
        return {
            "ref_id": f"REF-{marker.zfill(3)}",
            "raw_text": f"{', '.join(authors)} ({year}). \"{title}.\" *{journal}* {doi or ''}",
            "claimed_metadata": {
                "marker": marker,
                "doi": doi,
                "url": None,
                "title": title,
                "authors": authors,
                "journal": journal,
                "year": year,
                "volume": None,
                "issue": None,
                "pages": None,
            },
            "existence_verification": {},
            "is_cited_in_text": True,
            "is_duplicate": False,
        }

    def test_1_valid_doi_and_matching_metadata(self):
        ref = self._make_ref(
            "1",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            ["Lovibond, O.", "Wen, C."],
            "Energy Conversion and Management: X",
            "2023",
            "10.1016/j.ecmx.2023.100349",
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "VERIFIED")

    def test_2_nonexistent_doi(self):
        ref = self._make_ref(
            "2", "Fake Paper", ["FakeAuthor, A."], "Ocean Engineering", "2026", "10.9999/fake.doi.2026.0001"
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "FABRICATED")

    def test_3_doi_points_to_different_paper(self):
        ref = self._make_ref(
            "3",
            "Cavitation Suppression on Marine Propellers",
            ["Smith, J."],
            "Ocean Engineering",
            "2020",
            "10.1038/s41586-020-2649-2",  # Actually NumPy Nature paper!
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "CONTRADICTED")
        self.assertIn("TITLE_MISMATCH", res["existence_verification"]["field_comparison"]["mismatches"])

    def test_4_title_ok_but_author_wrong(self):
        ref = self._make_ref(
            "4",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            ["Newton, Isaac", "Euler, Leonhard"],
            "Energy Conversion and Management: X",
            "2023",
            "10.1016/j.ecmx.2023.100349",
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "CONTRADICTED")
        self.assertIn("AUTHOR_MISMATCH", res["existence_verification"]["field_comparison"]["mismatches"])

    def test_5_wrong_journal(self):
        ref = self._make_ref(
            "5",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            ["Lovibond, O."],
            "Lancet Respiratory Medicine",
            "2023",
            "10.1016/j.ecmx.2023.100349",
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "PARTIALLY_VERIFIED")
        self.assertIn("JOURNAL_MISMATCH", res["existence_verification"]["field_comparison"]["mismatches"])

    def test_6_wrong_year(self):
        ref = self._make_ref(
            "6",
            "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling",
            ["Lovibond, O."],
            "Energy Conversion and Management: X",
            "2014",
            "10.1016/j.ecmx.2023.100349",
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "PARTIALLY_VERIFIED")
        self.assertIn("YEAR_MISMATCH", res["existence_verification"]["field_comparison"]["mismatches"])

    def test_7_no_doi_existing_reference_found_via_tier4(self):
        ref = self._make_ref(
            "7", "Design of optimum propellers", ["Adkins, C. N.", "Liebeck, R. H."], "Journal of Propulsion and Power", "1994", doi=None
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "VERIFIED")
        self.assertGreaterEqual(res["existence_verification"]["tier_reached"], 4)

    def test_8_completely_fabricated_reference(self):
        ref = self._make_ref(
            "8",
            "Quantum Warp Propulsion Optimization",
            ["Imaginary, X."],
            "Journal of Imaginary Marine Science",
            "2026",
            doi=None,
        )
        res = verify_single_reference(ref, online=False, custom_resolver=_mock_resolver)
        self.assertEqual(res["existence_verification"]["status"], "FABRICATED")

    def test_9_incomplete_metadata(self):
        bib_text = "# References\n[9] Smith, J."
        refs = extract_bibliography(bib_text)
        xref = cross_reference_citations([], refs)
        self.assertEqual(len(xref["incomplete_references"]), 1)
        self.assertIn("year", xref["incomplete_references"][0]["missing_fields"])


if __name__ == "__main__":
    unittest.main()
