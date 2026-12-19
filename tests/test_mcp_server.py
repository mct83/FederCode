# -*- coding: utf-8 -*-
"""
test_mcp_server.py – Tests für den eigenständigen MCP-Server federcode_mcp.py (3.0.0).

Zweck:     Prüft JSON-RPC-2.0-Protokoll (initialize, ping, tools/list, tools/call),
           alle 5 Tools, Pfad-Sandboxing gegen Ausbruch aus dem Arbeitsordner und stdio-Loop.
Schnittstelle: unittest.TestCase
"""

import io
import json
import os
import tempfile
import unittest

from federcode_mcp import MCPServer, serve_stdio


class TestMCPServer(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = self._tmp.name
        os.makedirs(os.path.join(self.ws, "sub"), exist_ok=True)
        with open(os.path.join(self.ws, "hello.txt"), "w", encoding="utf-8") as f:
            f.write("Zeile 1\nHallo FederCode\nZeile 3\n")
        with open(os.path.join(self.ws, "sub", "code.py"), "w", encoding="utf-8") as f:
            f.write("print('FederCode')\n")
        self.srv = MCPServer(self.ws)

    def tearDown(self):
        self._tmp.cleanup()

    def _call(self, name: str, args: dict):
        resp = self.srv.handle_message({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": name, "arguments": args},
        })
        return resp["result"]

    def test_initialize_and_list_tools(self):
        init = self.srv.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], "FederCode-mcp")
        listed = self.srv.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in listed["result"]["tools"]}
        self.assertEqual(names, {"get_app_info", "list_workspace_files", "read_file", "search_text", "propose_edit"})

    def test_list_read_search_and_propose_edit(self):
        res_list = self._call("list_workspace_files", {"pattern": "*.py"})
        self.assertFalse(res_list["isError"])
        self.assertEqual(json.loads(res_list["content"][0]["text"])["files"], ["sub/code.py"])

        res_read = self._call("read_file", {"path": "hello.txt", "start_line": 2, "end_line": 2})
        self.assertEqual(json.loads(res_read["content"][0]["text"])["content"], "Hallo FederCode")

        res_search = self._call("search_text", {"query": "federcode"})
        hits = json.loads(res_search["content"][0]["text"])["hits"]
        self.assertEqual(len(hits), 2)

        res_prop = self._call("propose_edit", {
            "path": "hello.txt", "new_content": "Zeile 1\nNeu\n", "save_proposal": True,
        })
        payload = json.loads(res_prop["content"][0]["text"])
        self.assertIn("-Hallo FederCode", payload["diff"])
        self.assertEqual(payload["saved_proposal"], "hello.txt.federcode-proposal")
        # Original bleibt unberührt!
        with open(os.path.join(self.ws, "hello.txt"), encoding="utf-8") as f:
            self.assertIn("Hallo FederCode", f.read())

    def test_path_traversal_blocked(self):
        res = self._call("read_file", {"path": "../../etc/passwd"})
        self.assertTrue(res["isError"])
        self.assertIn("außerhalb", res["content"][0]["text"])

    def test_stdio_roundtrip(self):
        inp = io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 9, "method": "ping"}) + "\n")
        out = io.StringIO()
        serve_stdio(self.ws, stdin=inp, stdout=out)
        reply = json.loads(out.getvalue().strip())
        self.assertEqual(reply["id"], 9)
        self.assertEqual(reply["result"], {})


if __name__ == "__main__":
    unittest.main()
