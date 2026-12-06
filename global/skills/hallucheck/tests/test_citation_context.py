"""Unit tests for `citation_context.py` — 8 PART IV support statuses & 10 misuse detectors."""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from citation_context import verify_citation_context_v2
from evidence_retriever import retrieve_evidence_for_pair


class TestCitationContextV2(unittest.TestCase):
    def _make_pair(self, claim_text, resolved_meta, ref_status="VERIFIED"):
        clm = {
            "claim_id": "CLM-001",
            "location": "1. Intro",
            "claim_text": claim_text,
            "raw_text": claim_text,
            "citations": ["[1]"],
            "verification_status": "UNVERIFIABLE",
        }
        ref = {
            "ref_id": "REF-001",
            "claimed_metadata": {"marker": "1", "title": resolved_meta.get("title", "Paper")},
            "existence_verification": {
                "status": ref_status,
                "tier_reached": 5 if resolved_meta.get("abstract") else 2,
                "sources_checked": ["Crossref"],
                "resolved_metadata": resolved_meta,
            },
        }
        ev = retrieve_evidence_for_pair(clm, ref, 1)
        ca = verify_citation_context_v2(clm, "[1]", ref, ev, 1)
        return ca, ev

    def test_hypothesis_as_fact_misrepresented(self):
        ca, _ = self._make_pair(
            "Skewed blades conclusively establishes as a proven fact that cavitation vanishes [1].",
            {
                "source": "OpenAlex",
                "title": "Cavitation behavior of skewed propeller blades",
                "abstract": "We hypothesize and may suggest that skewed propeller blades reduce cavitation inception.",
            },
        )
        self.assertEqual(ca["support_classification"], "MISREPRESENTED")
        self.assertIn("hypothesis_presented_as_fact", ca["misuse_patterns"])

    def test_operating_condition_mismatch(self):
        ca, _ = self._make_pair(
            "At J = 0.90, propeller skewed geometry exhibits cavitation thrust breakdown [1].",
            {
                "source": "OpenAlex",
                "title": "Propeller skewed geometry cavitation breakdown tests",
                "abstract": "Propeller skewed geometry cavitation thrust breakdown was measured at J = 0.25 under heavy loading.",
            },
        )
        self.assertEqual(ca["support_classification"], "CONTEXT_MISMATCH")
        self.assertIn("operating_condition_mismatch", ca["misuse_patterns"])

    def test_correlation_as_causation_misrepresented(self):
        ca, _ = self._make_pair(
            "Higher wake non-uniformity directly causes cavitation erosion intensity [1].",
            {
                "source": "OpenAlex",
                "title": "Wake non-uniformity and cavitation erosion analysis",
                "abstract": "Field records show wake non-uniformity is correlated with higher cavitation erosion.",
            },
        )
        self.assertEqual(ca["support_classification"], "MISREPRESENTED")
        self.assertIn("correlation_as_causation", ca["misuse_patterns"])

    def test_abstract_indirect_support(self):
        ca, ev = self._make_pair(
            "Propeller CFD simulations evaluate thrust [1].",
            {
                "source": "OpenAlex",
                "title": "Marine Propeller CFD Analysis",
                "abstract": "CFD simulations are widely performed for rotating propeller thrust studies.",
            },
        )
        self.assertEqual(ev["evidence_level"], "abstract_only")
        self.assertIn(ca["support_classification"], ("DIRECT_SUPPORT", "INDIRECT_SUPPORT"))


if __name__ == "__main__":
    unittest.main()
