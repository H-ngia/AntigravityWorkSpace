"""Unit tests for `document_parser.py`, `claim_extractor.py`, `reference_parser.py`, and JSON schemas."""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from claim_extractor import extract_claims, extract_claims_from_text
from document_parser import parse_document
from reference_parser import fold_unicode, normalize_author_name, normalize_journal_name, parse_references
from schema_validator import validate_against_schema


class TestClaimExtractionAndParsing(unittest.TestCase):
    def test_structured_document_parsing_tables_figures_equations(self):
        doc_text = """# 1. Introduction
Propeller thrust depends on rotational speed and diameter [1].

| J | K_T | K_Q | eta_0 |
| :---: | :---: | :---: | :---: |
| 0.60 | 0.200 | 0.030 | 0.637 |

Figure 1: Open-water propeller efficiency curve across J.

# 2. Methodology
The thrust coefficient is defined as K_T = T / (rho * n^2 * D^4).
"""
        parsed = parse_document(doc_text, is_raw_text=True)
        self.assertEqual(len(parsed["tables"]), 1)
        self.assertEqual(parsed["tables"][0]["table_id"], "TBL-001")
        self.assertEqual(len(parsed["figures"]), 1)
        self.assertGreaterEqual(len(parsed["equations"]), 1)

        claims = extract_claims(parsed)
        self.assertGreaterEqual(len(claims), 3)
        for c in claims:
            valid, errs = validate_against_schema(c, "claim.schema.json")
            self.assertTrue(valid, f"Claim schema error on {c['claim_id']}: {errs}")

    def test_claim_types_preserved_without_oversplitting(self):
        sample = """# 1. Definitions
Thrust coefficient is defined as the non-dimensional ratio of propeller thrust to fluid momentum flux.

# 2. Discussion
Decreased tip vortex loading therefore proves that cavitation noise drops by 18% relative to the baseline geometry.

# 3. Conclusion
Future work should couple fluid-structure interaction into the solver pipeline.
"""
        claims = extract_claims_from_text(sample)
        types = [c["claim_type"] for c in claims]
        self.assertIn("definition", types)
        self.assertIn("causal_claim", types)
        self.assertIn("engineering_recommendation", types)

    def test_reference_parser_unicode_journal_and_author_normalization(self):
        self.assertEqual(fold_unicode("Stéfan J. van der Walt"), "stefan j van der walt")
        self.assertEqual(normalize_journal_name("Energy Convers. Manag. X"), "energy conversion and management x")
        a1 = normalize_author_name("Lovibond, Oliver")
        a2 = normalize_author_name("Oliver Lovibond")
        self.assertEqual(a1["canonical"], a2["canonical"])

        bib_text = Path(__file__).resolve().parent / "fixtures" / "sample_refs.bib"
        refs = parse_references(bib_text.read_text(encoding="utf-8"), doc_type="bibtex")
        self.assertEqual(len(refs), 2)
        self.assertEqual(refs[0]["claimed_metadata"]["publisher"], "Elsevier")
        self.assertEqual(refs[0]["claimed_metadata"]["volume"], "17")
        for r in refs:
            valid, errs = validate_against_schema(r, "reference.schema.json")
            self.assertTrue(valid, f"Reference schema error: {errs}")


if __name__ == "__main__":
    unittest.main()
