"""Tests for Tier 1 DOI syntax validation and live/mocked DOI Handle resolution."""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from doi_checker import is_valid_doi_syntax, normalize_doi, resolve_doi_handle


class TestDOIChecker(unittest.TestCase):
    def test_normalize_and_syntax(self):
        self.assertEqual(normalize_doi("https://doi.org/10.1016/j.ecmx.2023.100349."), "10.1016/j.ecmx.2023.100349")
        self.assertTrue(is_valid_doi_syntax("10.1016/j.ecmx.2023.100349"))
        self.assertTrue(is_valid_doi_syntax("10.1038/s41586-020-2649-2"))
        self.assertFalse(is_valid_doi_syntax("doi:invalid_format"))
        self.assertFalse(is_valid_doi_syntax("not-a-doi"))

    def test_live_valid_doi_resolution(self):
        res = resolve_doi_handle("10.1016/j.ecmx.2023.100349")
        self.assertTrue(res["syntax_valid"])
        if res["resolves"] is not None:  # Skip assertion only if network completely down
            self.assertTrue(res["resolves"])
            self.assertIsNotNone(res["target_url"])

    def test_live_nonexistent_doi_404(self):
        res = resolve_doi_handle("10.9999/hallucheck.nonexistent.2026.99999")
        self.assertTrue(res["syntax_valid"])
        if res["resolves"] is not None:
            self.assertFalse(res["resolves"])

    def test_invalid_syntax_returns_false_without_network(self):
        res = resolve_doi_handle("1234/bad_prefix")
        self.assertFalse(res["syntax_valid"])
        self.assertFalse(res["resolves"])
        self.assertEqual(res["error"], "INVALID_DOI_SYNTAX")


if __name__ == "__main__":
    unittest.main()
