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

from researchpilot import audit, cli, exporters, memory, search
from researchpilot.sources import arxiv, unpaywall


SAMPLE_ARXIV_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/api/errors#incorrect_id_format_for_123</id>
    <title>Error</title>
    <summary>Malformed id</summary>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2301.01234v1</id>
    <published>2023-01-04T12:00:00Z</published>
    <title>  Cognitive Load   in
      Adaptive Learning </title>
    <summary>  An empirical   evaluation of scaffolding.  </summary>
    <author><name>Ada Lovelace</name></author>
    <author><name>Alan Turing</name></author>
    <arxiv:doi>https://doi.org/10.1000/arxiv.2023.1</arxiv:doi>
    <link href="http://arxiv.org/abs/2301.01234v1" rel="alternate" type="text/html"/>
    <link href="http://arxiv.org/pdf/2301.01234v1" title="pdf" type="application/pdf"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/1905.00001v1</id>
    <published>2019-05-01T00:00:00Z</published>
    <title>Older Preprint</title>
    <summary>Older abstract.</summary>
    <author><name>Grace Hopper</name></author>
  </entry>
</feed>
"""


class TestArxivSource(unittest.TestCase):
    def test_build_arxiv_url_valid_and_clamping(self) -> None:
        url = arxiv.build_arxiv_url("cognitive load", max_results=500, sort_by="submittedDate")
        self.assertIn("search_query=all%3Acognitive+load", url)
        self.assertIn("max_results=100", url)
        self.assertIn("sortBy=submittedDate", url)

        url_min = arxiv.build_arxiv_url("test", max_results=0, sort_by="relevance")
        self.assertIn("max_results=1", url_min)

    def test_build_arxiv_url_invalid_sort_raises(self) -> None:
        with self.assertRaises(ValueError):
            arxiv.build_arxiv_url("test", sort_by="citations")

    def test_parse_arxiv_atom_fields_filter_and_errors(self) -> None:
        papers = arxiv.parse_arxiv_atom(SAMPLE_ARXIV_ATOM, year_from=2020)
        self.assertEqual(len(papers), 1)
        paper = papers[0]
        self.assertEqual(paper["title"], "Cognitive Load in Adaptive Learning")
        self.assertEqual(paper["authors"], ["Ada Lovelace", "Alan Turing"])
        self.assertEqual(paper["year"], 2023)
        self.assertEqual(paper["doi"], "10.1000/arxiv.2023.1")
        self.assertEqual(paper["abstract"], "An empirical evaluation of scaffolding.")
        self.assertEqual(paper["open_access_url"], "http://arxiv.org/pdf/2301.01234v1")
        self.assertEqual(paper["arxiv_id"], "2301.01234v1")
        self.assertEqual(paper["source"], "arXiv")
        self.assertEqual(paper["decision"], "maybe")

        # Without year_from filter, the 2019 entry is included with fallback PDF URL
        all_papers = arxiv.parse_arxiv_atom(SAMPLE_ARXIV_ATOM, year_from=None)
        self.assertEqual(len(all_papers), 2)
        self.assertEqual(all_papers[1]["open_access_url"], "https://arxiv.org/pdf/1905.00001v1.pdf")
        self.assertEqual(arxiv.parse_arxiv_atom("   "), [])

    def test_search_arxiv_mocked(self) -> None:
        with patch.object(arxiv, "fetch_text", return_value=SAMPLE_ARXIV_ATOM) as mock_fetch:
            res = arxiv.search_arxiv("cognitive load", year_from=2020, max_results=5, use_cache=False)
        mock_fetch.assert_called_once()
        self.assertEqual(res["platform"], "arXiv")
        self.assertEqual(res["query"], "cognitive load")
        self.assertEqual(res["total_results"], 1)
        self.assertEqual(len(res["papers"]), 1)
        self.assertEqual(res["gaps"], [])


class TestUnpaywallSource(unittest.TestCase):
    def test_lookup_open_access_requires_email(self) -> None:
        with patch.dict(os.environ, {"RESEARCHPILOT_EMAIL": ""}, clear=False):
            with self.assertRaises(ValueError):
                unpaywall.lookup_open_access("10.1000/test", email=None)

    def test_lookup_open_access_parses_response(self) -> None:
        fake_json = {
            "is_oa": True,
            "oa_status": "gold",
            "journal_name": "Journal of Testing",
            "title": "Open Paper",
            "best_oa_location": {
                "url_for_pdf": "https://repo.example.org/paper.pdf",
                "url_for_landing_page": "https://repo.example.org/paper",
                "license": "cc-by",
            },
        }
        with patch.object(unpaywall, "fetch_json", return_value=fake_json):
            res = unpaywall.lookup_open_access(
                "https://doi.org/10.1000/Open",
                email="researcher@example.edu",
                use_cache=False,
            )
        self.assertEqual(res["platform"], "Unpaywall")
        self.assertEqual(res["doi"], "10.1000/Open")
        self.assertTrue(res["is_oa"])
        self.assertEqual(res["oa_status"], "gold")
        self.assertEqual(res["best_pdf_url"], "https://repo.example.org/paper.pdf")
        self.assertEqual(res["license"], "cc-by")

    def test_enrich_open_access_skips_existing_and_enriches_missing(self) -> None:
        payload = {
            "papers": [
                {
                    "title": "Already OA",
                    "doi": "10.1000/already",
                    "open_access_url": "https://existing.org/a.pdf",
                },
                {
                    "title": "Needs OA",
                    "doi": "10.1000/needs",
                    "open_access_url": None,
                },
                {
                    "title": "No DOI",
                    "doi": None,
                },
            ]
        }
        fake_oa = {
            "is_oa": True,
            "oa_status": "green",
            "best_oa_location": {
                "url_for_pdf": "https://green.org/needs.pdf",
                "url_for_landing_page": "https://green.org/needs",
            },
        }
        with patch.object(unpaywall, "fetch_json", return_value=fake_oa) as mock_fetch:
            enriched = unpaywall.enrich_open_access(payload, email="u@example.edu", use_cache=False)

        self.assertEqual(mock_fetch.call_count, 1)
        self.assertEqual(enriched["papers"][0]["open_access_url"], "https://existing.org/a.pdf")
        self.assertEqual(enriched["papers"][1]["open_access_url"], "https://green.org/needs.pdf")
        self.assertEqual(enriched["papers"][1]["oa_status"], "green")
        self.assertNotIn("open_access_url", enriched["papers"][2])


class TestSearch(unittest.TestCase):
    def test_dedupe_papers_preserves_zero_and_merges_missing(self) -> None:
        papers = [
            {
                "title": "Untitled",
                "doi": "https://doi.org/10.1000/ABC",
                "cited_by_count": 0,
                "abstract": None,
                "citation_status": {
                    "counts_available": False,
                    "supporting": None,
                    "contrasting": None,
                    "mentioning": None,
                },
            },
            {
                "title": "Full Paper Title",
                "doi": "10.1000/abc",
                "cited_by_count": 42,
                "abstract": "Detailed abstract.",
                "open_access_url": "https://arxiv.org/pdf/2301.1.pdf",
                "citation_status": {
                    "counts_available": True,
                    "supporting": None,
                    "contrasting": None,
                    "mentioning": 0,
                },
            },
        ]
        deduped = search.dedupe_papers(papers)
        self.assertEqual(len(deduped), 1)
        merged = deduped[0]
        self.assertEqual(merged["title"], "Full Paper Title")
        self.assertEqual(merged["cited_by_count"], 0)
        self.assertEqual(merged["abstract"], "Detailed abstract.")
        self.assertEqual(merged["open_access_url"], "https://arxiv.org/pdf/2301.1.pdf")
        self.assertTrue(merged["citation_status"]["counts_available"])
        self.assertEqual(merged["citation_status"]["mentioning"], 0)

    def test_federated_search_merges_and_captures_source_failure(self) -> None:
        oa_res = {
            "papers": [
                {
                    "title": "Shared Paper",
                    "doi": "10.1000/shared",
                    "cited_by_count": 10,
                    "abstract": None,
                    "source": "OpenAlex",
                },
                {
                    "title": "OpenAlex Only",
                    "doi": "10.1000/oa",
                    "cited_by_count": 5,
                    "source": "OpenAlex",
                },
            ],
            "gaps": [],
        }
        ax_res = {
            "papers": [
                {
                    "title": "Shared Paper",
                    "doi": "10.1000/shared",
                    "abstract": "Recovered from arXiv",
                    "arxiv_id": "2401.0001",
                    "source": "arXiv",
                }
            ],
            "gaps": [],
        }
        with patch.object(search, "search_openalex", return_value=oa_res), patch.object(
            search, "search_arxiv", return_value=ax_res
        ):
            res = search.federated_search("testing", sources=["openalex", "arxiv"])

        self.assertEqual(res["platform"], "openalex+arxiv")
        self.assertEqual(res["total_results"], 2)
        self.assertEqual(res["papers"][0]["abstract"], "Recovered from arXiv")
        self.assertEqual(res["papers"][0]["cited_by_count"], 10)
        self.assertEqual(res["gaps"], [])

        # Source failure should be captured into gaps without crashing
        with patch.object(search, "search_openalex", side_effect=RuntimeError("timeout")), patch.object(
            search, "search_arxiv", return_value=ax_res
        ):
            partial = search.federated_search("testing", sources=["openalex", "arxiv", "unknown_db"])

        self.assertEqual(partial["sources_succeeded"], ["arxiv"])
        self.assertEqual(partial["total_results"], 1)
        self.assertTrue(any("openalex search failed" in g for g in partial["gaps"]))
        self.assertTrue(any("Unsupported source: unknown_db" in g for g in partial["gaps"]))


class TestMemory(unittest.TestCase):
    def test_memory_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            mem_path = Path(tmpdir) / "thesis-memory.json"

            with self.assertRaises(ValueError):
                memory.init_memory(mem_path, topic="   ")

            init_data = memory.init_memory(mem_path, topic="Cognitive Load Theory")
            self.assertEqual(init_data["topic"], "Cognitive Load Theory")

            with self.assertRaises(FileExistsError):
                memory.init_memory(mem_path, topic="Other", overwrite=False)

            papers = [
                {"title": "Paper Alpha", "authors": ["J. Sweller"], "year": 2020, "doi": "10.1000/alpha"},
                {"title": "Paper Beta", "authors": ["P. Ayres"], "year": 2021, "doi": "10.1000/beta", "decision": "keep"},
                {"title": "Paper Alpha Dup", "authors": ["J. Sweller"], "year": 2020, "doi": "https://doi.org/10.1000/alpha"},
            ]
            add_res = memory.add_papers(mem_path, papers)
            self.assertEqual(add_res["added"], 2)
            self.assertEqual(add_res["skipped_duplicates"], 1)
            self.assertEqual(add_res["summary"]["identified"], 3)
            self.assertEqual(add_res["summary"]["total_unique"], 2)

            # Move Paper Alpha from maybe -> keep by DOI
            updated = memory.set_decision(mem_path, "10.1000/alpha", "keep", notes="Strong RCT")
            self.assertEqual(updated["decision"], "keep")
            self.assertEqual(updated["notes"], "Strong RCT")

            # Move Paper Beta from keep -> reject by title
            rejected = memory.set_decision(mem_path, "Paper Beta", "reject", notes="Out of scope")
            self.assertEqual(rejected["decision"], "reject")

            with self.assertRaises(KeyError):
                memory.set_decision(mem_path, "nonexistent-id", "keep")

            # Add metadata
            meta_mem = memory.add_metadata(
                mem_path,
                keywords=["scaffolding", "Scaffolding", "worked examples"],
                authors=["John Sweller"],
                open_questions=["How does expertise reversal affect spacing?"],
            )
            self.assertEqual(meta_mem["useful_keywords"], ["scaffolding", "worked examples"])
            self.assertEqual(meta_mem["authors_to_watch"], ["John Sweller"])
            self.assertEqual(len(meta_mem["open_questions"]), 1)

            summary = memory.get_summary(memory.load_memory(mem_path))
            self.assertEqual(summary["accepted_count"], 1)
            self.assertEqual(summary["maybe_count"], 0)
            self.assertEqual(summary["rejected_count"], 1)
            self.assertEqual(summary["useful_keywords_count"], 2)


class TestAudit(unittest.TestCase):
    def test_extract_dois(self) -> None:
        text = (
            "See https://doi.org/10.1037/0033-2909.86.2.420, and also "
            "10.1000/xyz. Repeat 10.1037/0033-2909.86.2.420."
        )
        self.assertEqual(
            audit.extract_dois(text),
            ["10.1037/0033-2909.86.2.420", "10.1000/xyz"],
        )

    def test_extract_author_year_citations(self) -> None:
        text = (
            "Prior work (Sweller, 1988) and multi-author (Sweller & Chandler, 1994) "
            "as well as (Paas et al., 2003). Combined (see Smith, 2019; Doe & Roe, 2021). "
            "Ignore (Section 2, 2020) and (n=2020)."
        )
        cites = audit.extract_author_year_citations(text)
        extracted = [(c["author"], c["year"]) for c in cites]
        self.assertEqual(
            extracted,
            [
                ("Sweller", 1988),
                ("Sweller & Chandler", 1994),
                ("Paas", 2003),
                ("Smith", 2019),
                ("Doe & Roe", 2021),
            ],
        )

    def test_audit_draft_against_memory_and_online_retraction(self) -> None:
        mem = {
            "accepted_papers": [
                {"title": "Accepted Study", "authors": ["John Sweller"], "year": 2020, "doi": "10.1000/ok"}
            ],
            "maybe_papers": [],
            "rejected_papers": [
                {"title": "Rejected Study", "authors": ["Bad Author"], "year": 2019, "doi": "10.1000/bad"}
            ],
        }
        draft = (
            "We rely on (Sweller, 2020) [10.1000/ok], avoid 10.1000/bad, "
            "and mention (Unknown, 2022) and 10.1000/untracked."
        )
        fake_validate = {
            "10.1000/ok": {
                "crossref_metadata": {"retracted": False, "influential_citations": 12},
                "citation_context": {"risk_level": "low"},
                "paper": {"citation_status": {"counts_available": True, "mentioning": 40}},
            },
            "10.1000/bad": {
                "crossref_metadata": {"retracted": True, "influential_citations": None},
                "citation_context": {"risk_level": "high"},
                "paper": {"citation_status": {"counts_available": True, "mentioning": 5}},
            },
            "10.1000/untracked": {
                "crossref_metadata": {"retracted": False, "influential_citations": None},
                "citation_context": {"risk_level": "moderate"},
                "paper": {"citation_status": {"counts_available": True, "mentioning": 7}},
            },
        }

        with patch(
            "researchpilot.sources.crossref.validate_doi",
            side_effect=lambda doi, **kw: fake_validate[doi],
        ):
            report = audit.audit_draft(draft, memory=mem, verify_online=True)

        flag_types = {(f["type"], f["target"]) for f in report["flags"]}
        self.assertIn(("rejected_in_memory", "10.1000/bad"), flag_types)
        self.assertIn(("retracted_doi", "10.1000/bad"), flag_types)
        self.assertIn(("high_risk_doi", "10.1000/bad"), flag_types)
        self.assertIn(("untracked_in_memory", "10.1000/untracked"), flag_types)
        self.assertIn(("untracked_in_memory", "Unknown, 2022"), flag_types)
        self.assertEqual(report["summary"]["retracted_count"], 1)
        self.assertEqual(report["summary"]["high_risk_count"], 1)
        self.assertEqual(report["summary"]["untracked_count"], 2)


class TestExporters(unittest.TestCase):
    def setUp(self) -> None:
        self.evidence_card = {
            "query": "cognitive load",
            "summary": "Overview of studies.",
            "papers": [
                {
                    "title": "Accepted & Tested",
                    "authors": ["Jane Doe", "John Smith"],
                    "year": 2023,
                    "doi": "10.1000/acc",
                    "url": "https://example.org/acc",
                    "abstract": "Abstract one.",
                    "methods": ["RCT | Crossover"],
                    "claims": ["Improves retention"],
                    "limitations": ["Small sample"],
                    "decision": "keep",
                },
                {
                    "title": "Rejected Study",
                    "authors": ["Bob Lee"],
                    "year": 2021,
                    "doi": "10.1000/rej",
                    "decision": "reject",
                },
            ],
        }
        self.memory_data = {
            "topic": "Cognitive Load",
            "accepted_papers": [self.evidence_card["papers"][0]],
            "maybe_papers": [],
            "rejected_papers": [self.evidence_card["papers"][1]],
            "screening_stats": {"identified": 4, "deduplicated": 2},
        }

    def test_export_bibtex(self) -> None:
        bib = exporters.export_bibtex(self.evidence_card, only_accepted=True)
        self.assertIn("@article{doe2023accepted,", bib)
        self.assertIn("Accepted \\& Tested", bib)
        self.assertNotIn("Rejected Study", bib)

    def test_export_markdown(self) -> None:
        md = exporters.export_markdown(self.memory_data, only_accepted=False)
        self.assertIn("Topic: Cognitive Load", md)
        self.assertIn("## Accepted & Tested", md)
        self.assertIn("## Rejected Study", md)

    def test_export_ris(self) -> None:
        ris = exporters.export_ris(self.evidence_card, only_accepted=True)
        self.assertIn("TY  - JOUR", ris)
        self.assertIn("TI  - Accepted & Tested", ris)
        self.assertIn("AU  - Jane Doe", ris)
        self.assertIn("PY  - 2023", ris)
        self.assertIn("DO  - 10.1000/acc", ris)
        self.assertIn("AB  - Abstract one.", ris)
        self.assertIn("ER  - ", ris)
        self.assertNotIn("Rejected Study", ris)

    def test_export_evidence_matrix_both_inputs(self) -> None:
        card_matrix = exporters.export_evidence_matrix(self.evidence_card, only_accepted=True)
        self.assertIn("# Evidence Matrix", card_matrix)
        self.assertIn("- Identified: 2", card_matrix)
        self.assertIn("- Accepted: 1", card_matrix)
        self.assertIn("Doe et al. (2023)", card_matrix)
        self.assertIn("RCT \\| Crossover", card_matrix)
        self.assertNotIn("Rejected Study", card_matrix)

        mem_matrix = exporters.export_evidence_matrix(self.memory_data, only_accepted=True)
        self.assertIn("- Identified: 4", mem_matrix)
        self.assertIn("- Unique: 2", mem_matrix)
        self.assertIn("- Rejected: 1", mem_matrix)
        self.assertIn("Accepted & Tested", mem_matrix)
        self.assertNotIn("Rejected Study", mem_matrix)


class TestCLI(unittest.TestCase):
    def _run_cli(self, argv: list[str]) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(argv)
        return code, buf.getvalue()

    def test_end_to_end_memory_export_and_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            mem_path = tmp / "memory.json"
            cards_path = tmp / "cards.json"
            draft_path = tmp / "draft.md"

            cards_path.write_text(
                json.dumps(
                    {
                        "query": "test",
                        "papers": [
                            {
                                "title": "Study One",
                                "authors": ["Alice Cooper"],
                                "year": 2022,
                                "doi": "10.1000/one",
                                "claims": ["Claim 1"],
                                "methods": ["Survey"],
                                "limitations": ["Cross-sectional"],
                                "decision": "maybe",
                            },
                            {
                                "title": "Study Two",
                                "authors": ["Bob Dylan"],
                                "year": 2021,
                                "doi": "10.1000/two",
                                "decision": "maybe",
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )
            draft_path.write_text(
                "As shown by (Cooper, 2022), 10.1000/one supports this, unlike 10.1000/two and 10.1000/missing.",
                encoding="utf-8",
            )

            code, out = self._run_cli(["memory", "init", str(mem_path), "--topic", "EdTech"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["topic"], "EdTech")

            code, out = self._run_cli(["memory", "add", str(mem_path), str(cards_path)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["added"], 2)

            code, out = self._run_cli(
                ["memory", "decide", str(mem_path), "10.1000/one", "--decision", "keep", "--notes", "Core"]
            )
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["decision"], "keep")

            code, _ = self._run_cli(
                ["memory", "decide", str(mem_path), "10.1000/two", "--decision", "reject"]
            )
            self.assertEqual(code, 0)

            code, out = self._run_cli(["memory", "status", str(mem_path)])
            self.assertEqual(code, 0)
            status = json.loads(out)
            self.assertEqual(status["accepted_count"], 1)
            self.assertEqual(status["rejected_count"], 1)

            code, matrix_out = self._run_cli(
                ["export", str(mem_path), "--format", "matrix", "--only-accepted"]
            )
            self.assertEqual(code, 0)
            self.assertIn("Study One", matrix_out)
            self.assertNotIn("Study Two", matrix_out)

            code, ris_out = self._run_cli(["export", str(mem_path), "--format", "ris"])
            self.assertEqual(code, 0)
            self.assertIn("TI  - Study One", ris_out)
            self.assertIn("TI  - Study Two", ris_out)

            code, audit_out = self._run_cli(
                ["audit", str(draft_path), "--memory", str(mem_path)]
            )
            self.assertEqual(code, 0)
            audit_json = json.loads(audit_out)
            flag_targets = {(f["type"], f["target"]) for f in audit_json["flags"]}
            self.assertIn(("rejected_in_memory", "10.1000/two"), flag_targets)
            self.assertIn(("untracked_in_memory", "10.1000/missing"), flag_targets)


class TestIntegrations(unittest.TestCase):
    def test_all_ides_dry_run_and_apply_preserve_existing_servers(self) -> None:
        from researchpilot import integrations

        with tempfile.TemporaryDirectory() as tmpdir:
            home = Path(tmpdir)
            # Pre-populate Antigravity config with another MCP server to verify non-destructive merge
            ag_cfg = home / ".gemini" / "antigravity" / "mcp_config.json"
            ag_cfg.parent.mkdir(parents=True, exist_ok=True)
            ag_cfg.write_text(json.dumps({"mcpServers": {"other": {"command": "node"}}}), encoding="utf-8")

            # Pre-populate Codex config.toml with existing content
            codex_cfg = home / ".codex" / "config.toml"
            codex_cfg.parent.mkdir(parents=True, exist_ok=True)
            codex_cfg.write_text('model = "o3"\n', encoding="utf-8")

            # Dry-run across all 7 IDEs
            dry_results = integrations.install_all_integrations(["all"], apply=False, home=home)
            self.assertEqual(len(dry_results), len(integrations.SUPPORTED_IDES))
            self.assertTrue(all(not r["applied"] for r in dry_results))

            # Apply for Antigravity + skills and Codex + VS Code
            ag_res = integrations.install_ide_integration(
                "antigravity", apply=True, install_skills=True, email="a@b.edu", home=home
            )
            self.assertTrue(ag_res["applied"])
            self.assertIsNotNone(ag_res["backup_path"])
            self.assertEqual(len(ag_res["skills_installed"]), 9)
            ag_loaded = json.loads(ag_cfg.read_text(encoding="utf-8"))
            self.assertIn("other", ag_loaded["mcpServers"])
            self.assertIn("researchpilot", ag_loaded["mcpServers"])
            self.assertEqual(ag_loaded["mcpServers"]["researchpilot"]["env"]["RESEARCHPILOT_EMAIL"], "a@b.edu")
            self.assertTrue((home / ".gemini" / "antigravity" / "skills" / "claim-verifier" / "SKILL.md").exists())

            codex_res = integrations.install_ide_integration("codex", apply=True, home=home)
            self.assertTrue(codex_res["applied"])
            codex_text = codex_cfg.read_text(encoding="utf-8")
            self.assertIn('model = "o3"', codex_text)
            self.assertIn("[mcp_servers.researchpilot]", codex_text)

            ws = home / "my_thesis"
            vscode_res = integrations.install_ide_integration("vscode", apply=True, workspace=ws, home=home)
            vscode_loaded = json.loads((ws / ".vscode" / "mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(vscode_loaded["servers"]["researchpilot"]["type"], "stdio")
            self.assertTrue(vscode_res["applied"])

    def test_cli_install_ide_dry_run(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["install-ide", "--target", "antigravity", "--target", "vscode"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual([t["ide"] for t in payload["targets"]], ["antigravity", "vscode"])
        self.assertFalse(payload["targets"][0]["applied"])


if __name__ == "__main__":
    unittest.main()
