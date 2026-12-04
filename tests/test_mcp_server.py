from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from researchpilot import mcp_server


class TestHandleRequest(unittest.TestCase):
    def test_initialize(self) -> None:
        resp = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
        )
        self.assertIsNotNone(resp)
        assert resp is not None
        self.assertEqual(resp["id"], 1)
        result = resp["result"]
        self.assertEqual(result["protocolVersion"], mcp_server.PROTOCOL_VERSION)
        self.assertIn("tools", result["capabilities"])
        self.assertEqual(result["serverInfo"]["name"], "researchpilot")

    def test_notifications_initialized_returns_none(self) -> None:
        resp = mcp_server.handle_request(
            {"jsonrpc": "2.0", "method": "notifications/initialized"}
        )
        self.assertIsNone(resp)

    def test_ping(self) -> None:
        resp = mcp_server.handle_request({"jsonrpc": "2.0", "id": "p1", "method": "ping"})
        self.assertEqual(resp, {"jsonrpc": "2.0", "id": "p1", "result": {}})

    def test_tools_list_returns_all_seven_tools(self) -> None:
        resp = mcp_server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertIsNotNone(resp)
        assert resp is not None
        tools = resp["result"]["tools"]
        self.assertEqual(len(tools), 7)
        expected_names = {
            "research_search",
            "research_validate",
            "research_expand",
            "research_open_access",
            "research_audit_draft",
            "thesis_memory_manage",
            "thesis_export",
        }
        self.assertEqual({t["name"] for t in tools}, expected_names)
        for tool in tools:
            self.assertIsInstance(tool["name"], str)
            self.assertTrue(tool["name"])
            self.assertIsInstance(tool["description"], str)
            self.assertTrue(tool["description"])
            self.assertIsInstance(tool["inputSchema"], dict)
            self.assertEqual(tool["inputSchema"].get("type"), "object")

    def test_unknown_method_returns_32601(self) -> None:
        resp = mcp_server.handle_request({"jsonrpc": "2.0", "id": 3, "method": "foo/bar"})
        self.assertIsNotNone(resp)
        assert resp is not None
        self.assertEqual(resp["error"]["code"], -32601)

    def test_invalid_tools_call_params_returns_32602(self) -> None:
        for bad_params in (
            None,
            "not-a-dict",
            {},
            {"name": ""},
            {"name": "ping", "arguments": "not-a-dict"},
        ):
            resp = mcp_server.handle_request(
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": bad_params}
            )
            self.assertIsNotNone(resp)
            assert resp is not None
            self.assertEqual(resp["error"]["code"], -32602)


class TestCallTool(unittest.TestCase):
    def test_thesis_memory_manage_all_actions(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            mem_path = str(Path(tmpdir) / "memory.json")

            res_init = mcp_server.call_tool(
                "thesis_memory_manage",
                {"action": "init", "path": mem_path, "topic": "Spaced Repetition"},
            )
            self.assertFalse(res_init["isError"])
            self.assertEqual(json.loads(res_init["content"][0]["text"])["topic"], "Spaced Repetition")

            res_add = mcp_server.call_tool(
                "thesis_memory_manage",
                {
                    "action": "add",
                    "path": mem_path,
                    "papers": [
                        {
                            "title": "Spacing Effect Review",
                            "authors": ["N. Cepeda"],
                            "year": 2006,
                            "doi": "10.1037/0033-2909.132.3.354",
                        }
                    ],
                },
            )
            self.assertFalse(res_add["isError"])
            self.assertEqual(json.loads(res_add["content"][0]["text"])["added"], 1)

            res_decide = mcp_server.call_tool(
                "thesis_memory_manage",
                {
                    "action": "decide",
                    "path": mem_path,
                    "identifier": "10.1037/0033-2909.132.3.354",
                    "decision": "keep",
                    "notes": "Foundational meta-analysis",
                },
            )
            self.assertFalse(res_decide["isError"])
            self.assertEqual(json.loads(res_decide["content"][0]["text"])["decision"], "keep")

            res_meta = mcp_server.call_tool(
                "thesis_memory_manage",
                {
                    "action": "meta",
                    "path": mem_path,
                    "keywords": ["spacing effect"],
                    "authors": ["N. Cepeda"],
                    "open_questions": ["Optimal inter-study interval?"],
                },
            )
            self.assertFalse(res_meta["isError"])
            meta_json = json.loads(res_meta["content"][0]["text"])
            self.assertEqual(meta_json["useful_keywords"], ["spacing effect"])

            res_status = mcp_server.call_tool(
                "thesis_memory_manage",
                {"action": "status", "path": mem_path},
            )
            self.assertFalse(res_status["isError"])
            status = json.loads(res_status["content"][0]["text"])
            self.assertEqual(status["accepted_count"], 1)
            self.assertEqual(status["maybe_count"], 0)

    def test_thesis_export_input_path_and_inline_data(self) -> None:
        sample_data = {
            "query": "retrieval practice",
            "papers": [
                {
                    "title": "Testing Effect",
                    "authors": ["H. Roediger"],
                    "year": 2006,
                    "doi": "10.1111/j.1467-9280.2006.01693.x",
                    "methods": ["Experiment"],
                    "claims": ["Testing boosts long-term recall"],
                    "limitations": ["Lab setting"],
                    "decision": "keep",
                }
            ],
        }
        res_inline = mcp_server.call_tool(
            "thesis_export",
            {"data": sample_data, "format": "ris", "only_accepted": True},
        )
        self.assertFalse(res_inline["isError"])
        ris_text = res_inline["content"][0]["text"]
        self.assertIn("TY  - JOUR", ris_text)
        self.assertIn("TI  - Testing Effect", ris_text)

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = Path(tmpdir) / "cards.json"
            json_path.write_text(json.dumps(sample_data), encoding="utf-8")
            res_file = mcp_server.call_tool(
                "thesis_export",
                {"input_path": str(json_path), "format": "matrix", "only_accepted": True},
            )
        self.assertFalse(res_file["isError"])
        matrix_text = res_file["content"][0]["text"]
        self.assertIn("# Evidence Matrix", matrix_text)
        self.assertIn("Roediger (2006)", matrix_text)

    def test_research_audit_draft_with_memory_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            mem_path = Path(tmpdir) / "memory.json"
            mcp_server.call_tool(
                "thesis_memory_manage",
                {"action": "init", "path": str(mem_path), "topic": "Testing"},
            )
            mcp_server.call_tool(
                "thesis_memory_manage",
                {
                    "action": "add",
                    "path": str(mem_path),
                    "papers": [
                        {
                            "title": "Rejected Paper",
                            "authors": ["Bad Author"],
                            "year": 2020,
                            "doi": "10.1000/bad",
                            "decision": "reject",
                        }
                    ],
                },
            )
            res = mcp_server.call_tool(
                "research_audit_draft",
                {
                    "text": "See 10.1000/bad and (Unknown, 2022).",
                    "memory_path": str(mem_path),
                    "verify_online": False,
                },
            )
        self.assertFalse(res["isError"])
        payload = json.loads(res["content"][0]["text"])
        flag_types = {f["type"] for f in payload["flags"]}
        self.assertIn("rejected_in_memory", flag_types)
        self.assertIn("untracked_in_memory", flag_types)

    def test_mocked_source_tools(self) -> None:
        with patch.object(
            mcp_server,
            "federated_search",
            return_value={"query": "llm", "total_results": 1, "papers": [{"title": "LLM"}], "gaps": []},
        ) as mock_search:
            res_s = mcp_server.call_tool("research_search", {"query": "llm", "per_page": 5})
        self.assertFalse(res_s["isError"])
        mock_search.assert_called_once()
        self.assertEqual(json.loads(res_s["content"][0]["text"])["total_results"], 1)

        with patch.object(
            mcp_server,
            "validate_doi",
            return_value={"platform": "CrossRef", "paper": {"doi": "10.1000/a"}},
        ) as mock_val:
            res_v1 = mcp_server.call_tool("research_validate", {"doi": "10.1000/a"})
            res_v2 = mcp_server.call_tool(
                "research_validate", {"dois": ["10.1000/a", "10.1000/b"]}
            )
        self.assertFalse(res_v1["isError"])
        self.assertFalse(res_v2["isError"])
        self.assertEqual(mock_val.call_count, 3)
        self.assertEqual(json.loads(res_v2["content"][0]["text"])["total_validated"], 2)

        with patch.object(
            mcp_server,
            "expand_dois",
            return_value={"platform": "OpenAlex", "seed_papers": [], "related_papers": []},
        ) as mock_exp:
            res_e = mcp_server.call_tool(
                "research_expand", {"dois": ["10.1000/a"], "direction": "forward"}
            )
        self.assertFalse(res_e["isError"])
        mock_exp.assert_called_once()

        with patch.object(
            mcp_server,
            "lookup_open_access",
            return_value={"platform": "Unpaywall", "doi": "10.1000/a", "is_oa": True},
        ) as mock_oa:
            res_oa = mcp_server.call_tool(
                "research_open_access", {"doi": "10.1000/a", "email": "u@example.edu"}
            )
        self.assertFalse(res_oa["isError"])
        mock_oa.assert_called_once()

    def test_unknown_tool_and_bad_args_return_is_error(self) -> None:
        unknown = mcp_server.call_tool("no_such_tool", {})
        self.assertTrue(unknown["isError"])

        not_dict = mcp_server.call_tool("research_search", "bad")  # type: ignore[arg-type]
        self.assertTrue(not_dict["isError"])

        missing_query = mcp_server.call_tool("research_search", {})
        self.assertTrue(missing_query["isError"])

        bad_export = mcp_server.call_tool("thesis_export", {"format": "invalid"})
        self.assertTrue(bad_export["isError"])


class TestServeStdio(unittest.TestCase):
    def test_serve_stdio_invalid_json_and_valid_requests(self) -> None:
        stdin_text = "\n".join(
            [
                "",
                "{not valid json",
                json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
                json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
            ]
        ) + "\n"
        in_stream = io.StringIO(stdin_text)
        out_stream = io.StringIO()

        # Suppress stderr parse error warning during test output
        with patch("sys.stderr", new=io.StringIO()):
            mcp_server.serve_stdio(stdin=in_stream, stdout=out_stream)

        lines = [json.loads(line) for line in out_stream.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0]["error"]["code"], -32700)
        self.assertEqual(lines[1]["id"], 1)
        self.assertEqual(lines[1]["result"]["protocolVersion"], mcp_server.PROTOCOL_VERSION)
        self.assertEqual(lines[2], {"jsonrpc": "2.0", "id": 2, "result": {}})

    def test_serve_stdio_encodes_unicode_safely_as_ascii_json(self) -> None:
        with patch.object(
            mcp_server,
            "federated_search",
            return_value={
                "query": "rag",
                "total_results": 1,
                "papers": [{"title": "Hallucination — α/β & 中文评测"}],
                "gaps": [],
            },
        ):
            stdin_text = (
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 9,
                        "method": "tools/call",
                        "params": {"name": "research_search", "arguments": {"query": "rag"}},
                    }
                )
                + "\n"
            )
            in_stream = io.StringIO(stdin_text)
            out_stream = io.StringIO()
            mcp_server.serve_stdio(stdin=in_stream, stdout=out_stream)

        raw_line = out_stream.getvalue().strip()
        # Wire frame is pure ASCII (safe on Windows cp1252 pipes) while preserving Unicode on decode
        self.assertTrue(raw_line.isascii())
        decoded = json.loads(raw_line)
        self.assertEqual(decoded["id"], 9)
        payload = json.loads(decoded["result"]["content"][0]["text"])
        self.assertEqual(payload["papers"][0]["title"], "Hallucination — α/β & 中文评测")


if __name__ == "__main__":
    unittest.main()
