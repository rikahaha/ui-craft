import asyncio
import base64
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from import_library import github, figma, validate, ContextError
from library_mcp import build_server


class ProviderTests(unittest.TestCase):
    def test_remote(self):
        sha = "a" * 40

        def fetch(endpoint):
            self.assertTrue(endpoint.startswith("repos/example/ui/contents/"))
            self.assertTrue(endpoint.endswith("?ref=" + sha))
            path = endpoint.split("?")[0].split("/")[-1]
            raw = (ROOT / "examples/warm" / path).read_bytes()
            return dict(type="file", encoding="base64", content=base64.b64encode(raw).decode())

        assets = github("example/ui", sha, fetch)
        self.assertEqual(set(assets), {"library.json", "reader.md", "tokens.json"})
        self.assertRaises(ContextError, github, "example/ui", "main", fetch)

    def test_figma(self):
        data = {"meta": {"variables": {"x": {"name": "radius", "valuesByMode": {"1:0": 8}}}}}
        assets = figma(data, "1:0")
        self.assertEqual(validate(json.loads(assets["library.json"]))[0]["kind"], "style")
        self.assertEqual(json.loads(assets["tokens.json"]), {"radius": 8})
        self.assertRaises(ContextError, figma, data, "unknown")

    def test_mcp(self):
        try:
            import mcp.server.fastmcp
        except ImportError:
            self.skipTest("Optional MCP SDK")
        server = build_server(ROOT, "warm", "web")
        with patch("library_mcp.resolve", return_value={"selected": [{"relativePath": "hidden.md"}]}) as lookup:
            response = asyncio.run(server.call_tool("select_ui", {"tags": "Reading"}))
            lookup.assert_called_once_with(ROOT, "web", {"reading"}, None, "warm")
            self.assertNotIn("hidden.md", str(response))
