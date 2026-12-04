from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import dedupe_by_doi, export_bibtex
from scripts.api import _common, crossref_validate, openalex_expand, openalex_search


class TestCommon(unittest.TestCase):
    def test_clean_doi_variants(self) -> None:
        self.assertEqual(_common.clean_doi("10.1037/0033-2909.86.2.420"), "10.1037/0033-2909.86.2.420")
        self.assertEqual(_common.clean_doi("https://doi.org/10.1037/0033-2909.86.2.420"), "10.1037/0033-2909.86.2.420")
        self.assertEqual(_common.clean_doi("http://dx.doi.org/10.1037/0033-2909.86.2.420"), "10.1037/0033-2909.86.2.420")
        self.assertEqual(_common.clean_doi("  DOI:10.1037/abc  "), "10.1037/abc")
        self.assertIsNone(_common.clean_doi(""))
        self.assertIsNone(_common.clean_doi(None))

    def test_default_email_prefers_cli_over_env(self) -> None:
        with patch.dict(os.environ, {"RESEARCHPILOT_EMAIL": "env@example.com"}):
            self.assertEqual(_common.default_email(None), "env@example.com")
            self.assertEqual(_common.default_email("cli@example.com"), "cli@example.com")

    def test_disk_cache_read_write_and_opt_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch.dict(os.environ, {"RESEARCHPILOT_CACHE_DIR": tmpdir}, clear=False):
                os.environ.pop("RESEARCHPILOT_NO_CACHE", None)
                url = "https://api.openalex.org/works?search=test"
                _common._write_cache(url, {"ok": True})
                self.assertEqual(_common._read_cache(url, ttl=60), {"ok": True})
                with patch.dict(os.environ, {"RESEARCHPILOT_NO_CACHE": "1"}):
                    self.assertIsNone(_common._read_cache(url, ttl=60))


class TestOpenAlexSearch(unittest.TestCase):
    def test_reconstruct_abstract(self) -> None:
        inv = {"Cognitive": [0], "load": [1], "theory": [2]}
        self.assertEqual(openalex_search.reconstruct_abstract(inv), "Cognitive load theory")
        self.assertIsNone(openalex_search.reconstruct_abstract(None))

    def test_build_url_inclusive_year_and_clamp(self) -> None:
        url = openalex_search.build_url("spaced repetition", year_from=2000, per_page=500, sort="cited_by_count", open_access=True, email="a@b.com")
        self.assertIn("publication_year%3A%3E1999", url)
        self.assertIn("is_oa%3Atrue", url)
        self.assertIn("per-page=200", url)
        self.assertIn("mailto=a%40b.com", url)

    def test_normalize_paper_has_citation_status(self) -> None:
        item = {
            "id": "https://openalex.org/W123",
            "doi": "https://doi.org/10.1000/xyz",
            "title": "Test Paper",
            "authorships": [{"author": {"display_name": "J. Doe"}}],
            "publication_year": 2022,
            "abstract_inverted_index": {"Hello": [0], "world": [1]},
            "cited_by_count": 15,
            "open_access": {"oa_url": "https://example.org/oa.pdf"},
        }
        paper = openalex_search.normalize_paper(item)
        self.assertEqual(paper["doi"], "10.1000/xyz")
        self.assertEqual(paper["abstract"], "Hello world")
        self.assertEqual(paper["citation_status"]["mentioning"], 15)
        self.assertTrue(paper["citation_status"]["counts_available"])
        self.assertEqual(paper["decision"], "maybe")

    def test_main_mocked(self) -> None:
        fake_response = {"meta": {"count": 1}, "results": [{"id": "https://openalex.org/W1", "title": "Paper A", "cited_by_count": 3}]}
        with patch.object(openalex_search, "fetch_json", return_value=fake_response):
            with patch.object(sys, "argv", ["openalex_search.py", "cognitive load"]):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    openalex_search.main()
        out = json.loads(buf.getvalue())
        self.assertEqual(out["platform"], "OpenAlex")
        self.assertIsNotNone(out["searched_at"])
        self.assertEqual(len(out["papers"]), 1)


class TestCrossRefValidate(unittest.TestCase):
    def test_assign_risk(self) -> None:
        self.assertEqual(crossref_validate.assign_risk(100, True, 10, 2020), "high")
        self.assertEqual(crossref_validate.assign_risk(None, False, None, 2020), "unknown")
        self.assertEqual(crossref_validate.assign_risk(0, False, None, 2015), "high")
        self.assertEqual(crossref_validate.assign_risk(25, False, None, 2020), "low")
        self.assertEqual(crossref_validate.assign_risk(8, False, 6, 2020), "low")
        self.assertEqual(crossref_validate.assign_risk(7, False, 1, 2020), "moderate")

    def test_enrich_papers_json_batch(self) -> None:
        fake_cr = {
            "message": {
                "title": ["Retracted Study"],
                "author": [{"given": "A.", "family": "Author"}],
                "issued": {"date-parts": [[2020]]},
                "is-referenced-by-count": 50,
                "update-to": [{"update-type": "retraction"}],
                "container-title": ["Journal X"],
                "publisher": "Pub Y",
            }
        }
        payload = {"query": "test", "platform": "OpenAlex", "papers": [{"title": "Retracted Study", "doi": "10.1000/ret", "decision": "maybe"}]}
        with patch.object(crossref_validate, "fetch_json", return_value=fake_cr):
            enriched = crossref_validate.enrich_papers_json(payload, use_cache=False)
        paper = enriched["papers"][0]
        self.assertEqual(paper["decision"], "reject")
        self.assertEqual(paper["citation_context"]["risk_level"], "high")
        self.assertEqual(paper["citation_status"]["mentioning"], 50)


class TestOpenAlexExpand(unittest.TestCase):
    def test_fetch_related_forward_and_backward(self) -> None:
        calls: list[str] = []

        def fake_fetch(url: str, **kwargs: object) -> dict:
            calls.append(url)
            return {"results": [{"id": "https://openalex.org/W99", "title": "Related", "authorships": [], "concepts": []}]}

        with patch.object(openalex_expand, "fetch_json", side_effect=fake_fetch):
            res = openalex_expand.fetch_related(
                "https://openalex.org/W10",
                direction="both",
                per_page=10,
                year_from=2020,
                email=None,
                referenced_works=["https://openalex.org/W2", "https://openalex.org/W3"],
            )
        self.assertEqual(len(calls), 2)
        self.assertIn("cites%3AW10", calls[0])
        self.assertIn("publication_year%3A%3E2019", calls[0])
        self.assertIn("openalex%3AW2%7CW3", calls[1])
        self.assertEqual(len(res), 2)

    def test_extract_concept_clusters(self) -> None:
        items = [
            {"concepts": [{"display_name": "Psychology"}, {"display_name": "Cognitive load"}]},
            {"concepts": [{"display_name": "Cognitive load"}, {"display_name": "Education"}]},
        ]
        self.assertEqual(openalex_expand.extract_concept_clusters(items), ["Cognitive load"])


class TestUtilities(unittest.TestCase):
    def test_dedupe_normalizes_doi(self) -> None:
        papers = [
            {"title": "A", "doi": "https://doi.org/10.1000/XYZ"},
            {"title": "A dup", "doi": "10.1000/xyz"},
            {"title": "B", "doi": None},
        ]
        deduped = dedupe_by_doi.dedupe_papers(papers)
        self.assertEqual(len(deduped), 2)

    def test_bibtex_handles_empty_title_collisions_and_escaping(self) -> None:
        papers = [
            {"title": "", "authors": ["J. Sweller"], "year": 1994},
            {"title": "Paper & More", "authors": ["J. Sweller"], "year": 1994},
            {"title": "Paper Two", "authors": ["J. Sweller"], "year": 1994},
        ]
        bib = export_bibtex.format_bibtex(papers)
        self.assertIn("@article{sweller1994paper,", bib)
        self.assertIn("@article{sweller1994paper_2,", bib)
        self.assertIn("@article{sweller1994paper_3,", bib)
        self.assertIn("Paper \\& More", bib)


if __name__ == "__main__":
    unittest.main()
