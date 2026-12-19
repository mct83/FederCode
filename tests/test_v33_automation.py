# -*- coding: utf-8 -*-
"""Deterministische Tests für FederCode 3.3.0 (Features 7–9: Webhook/HA, Code-Folding, Externe Werkzeuge)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from federcode_app.code_folding import find_foldable_blocks
from federcode_app.command_palette import collect_commands
from federcode_app.external_tools import (
    execute_external_tool, expand_placeholders, run_external_tool,
)
from federcode_app.settings import DEFAULT_SETTINGS, export_settings, import_settings
from federcode_app.webhook_bridge import WebhookCommandServer, send_webhook_sync
from tests.gui_base import GuiTestCase


class TestCodeFoldingLogic(unittest.TestCase):
    def test_python_blocks(self):
        code = (
            "def greet(name):\n"
            "    if name:\n"
            "        print(name)\n"
            "    return True\n"
            "\n"
            "class Demo:\n"
            "    x = 1\n"
        )
        blocks = find_foldable_blocks(code, "python")
        self.assertEqual(blocks[1], 4)
        self.assertEqual(blocks[2], 3)
        self.assertEqual(blocks[6], 7)

    def test_json_blocks(self):
        code = '{\n  "a": [\n    1,\n    2\n  ],\n  "b": 3\n}\n'
        blocks = find_foldable_blocks(code, "json")
        self.assertEqual(blocks[1], 7)
        self.assertEqual(blocks[2], 5)


class TestExternalToolsLogic(unittest.TestCase):
    def test_expand_placeholders(self):
        ctx = {
            "file": "/tmp/demo.py",
            "dir": "/tmp",
            "filename": "demo.py",
            "stem": "demo",
            "line": "12",
            "selection": "hello",
        }
        out = expand_placeholders("{file}|{dir}|{filename}|{stem}|{line}|{selection}|{unknown}", ctx)
        self.assertEqual(out, "/tmp/demo.py|/tmp|demo.py|demo|12|hello|{unknown}")

    def test_run_external_tool_python(self):
        tool = {
            "name": "Echo",
            "command": sys.executable,
            "args": '-c "print(40 + 2)"',
            "cwd": "",
            "output_mode": "window",
        }
        res = run_external_tool(tool, {})
        self.assertEqual(res.returncode, 0)
        self.assertEqual(res.stdout.strip(), "42")
        self.assertEqual(res.error, "")


class TestWebhookAndSettingsSecrets(unittest.TestCase):
    def test_outgoing_webhook_local_server(self):
        received = {}

        class _H(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                return

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                received["auth"] = self.headers.get("Authorization", "")
                received["body"] = json.loads(self.rfile.read(length).decode("utf-8"))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"ok":true}')

        srv = ThreadingHTTPServer(("127.0.0.1", 0), _H)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            ok, msg = send_webhook_sync(
                f"http://127.0.0.1:{port}/api/webhook/test",
                {"event": "document_saved", "filename": "a.txt"},
                token="secret-ha-token",
            )
            self.assertTrue(ok, msg)
            self.assertEqual(received["auth"], "Bearer secret-ha-token")
            self.assertEqual(received["body"]["filename"], "a.txt")
        finally:
            srv.shutdown()
            srv.server_close()

    def test_webhook_tokens_never_exported_and_preserved_on_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "settings.json")
            src = {
                **DEFAULT_SETTINGS,
                "webhook_url": "http://127.0.0.1:8123/api/webhook/fc",
                "webhook_token": "TOP_SECRET_1",
                "webhook_listener_token": "TOP_SECRET_2",
            }
            export_settings(src, path)
            with open(path, encoding="utf-8") as f:
                exported = json.load(f)
            self.assertEqual(exported["webhook_token"], "")
            self.assertEqual(exported["webhook_listener_token"], "")
            reimported = import_settings(path, base=src)
            self.assertEqual(reimported["webhook_token"], "TOP_SECRET_1")
            self.assertEqual(reimported["webhook_listener_token"], "TOP_SECRET_2")


class TestV33GuiAutomation(GuiTestCase):
    def test_code_folding_preserves_document_content(self):
        code = "def f():\n    a = 1\n    return a\n\nprint(f())\n"
        self.app.manual_lang = "python"
        self.app.update_language()
        self.app.text.insert("1.0", code)
        self.pump(40)
        self.assertTrue(self.app.code_folding.fold_line(1))
        self.assertIn(1, self.app.code_folding.folded_lines())
        # Dokumentinhalt bleibt 100 % unverändert!
        self.assertEqual(self.content(), code)
        self.assertTrue(self.app.code_folding.unfold_line(1))
        self.assertEqual(self.app.code_folding.folded_lines(), set())

    def test_incoming_webhook_listener_commands_and_token(self):
        # Echter root.after()-Dispatch: HTTP-Client im Worker-Thread, Main-Thread pumpt Tk
        srv = WebhookCommandServer(self.app, port=0, token="my-secret")
        ok, _ = srv.start()
        self.assertTrue(ok)
        try:
            url = f"http://127.0.0.1:{srv.actual_port}/command"

            def _call_in_thread(fn):
                box = {}
                done = threading.Event()
                def _run():
                    try:
                        box["val"] = fn()
                    except Exception as exc:
                        box["err"] = exc
                    finally:
                        done.set()
                threading.Thread(target=_run, daemon=True).start()
                while not done.wait(0.01):
                    self.root.update()
                self.root.update()
                if "err" in box:
                    raise box["err"]
                return box["val"]

            # Falscher Token -> 403
            def _bad():
                req = urllib.request.Request(
                    url, data=b'{"command":"status"}',
                    headers={"Content-Type": "application/json", "X-FederCode-Token": "wrong"},
                    method="POST",
                )
                return urllib.request.urlopen(req, timeout=3)

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                _call_in_thread(_bad)
            self.assertEqual(ctx.exception.code, 403)

            # Gültiger Token -> insert_text & status
            def _post(obj):
                def _do():
                    req = urllib.request.Request(
                        url, data=json.dumps(obj).encode("utf-8"),
                        headers={"Content-Type": "application/json", "X-FederCode-Token": "my-secret"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=3) as r:
                        return json.loads(r.read().decode("utf-8"))
                return _call_in_thread(_do)

            res_ins = _post({"command": "insert_text", "text": "Hallo HA"})
            self.assertTrue(res_ins["ok"])
            self.assertIn("Hallo HA", self.content())

            res_st = _post({"command": "status"})
            self.assertTrue(res_st["ok"])
            self.assertGreaterEqual(res_st["chars"], 8)
        finally:
            srv.stop()

    def test_external_tool_modes_and_command_palette(self):
        tool = {
            "name": "UpperEcho",
            "command": sys.executable,
            "args": '-c "print(\'OK_EXT\')"',
            "cwd": "",
            "shortcut": "",
            "output_mode": "insert",
        }
        self.app.settings["external_tools"] = [tool]
        self.app.refresh_external_tools()
        res = execute_external_tool(self.app, tool)
        self.assertEqual(res.returncode, 0)
        self.assertIn("OK_EXT", self.content())

        # Alle 3.3.0-Befehle + konfiguriertes Werkzeug in Befehlspalette
        names = [c[1] for c in collect_commands(self.app)]
        self.assertIn("UpperEcho", names)
        self.assertIn("CSV-/Tabellen-Helfer …", names)
        self.assertIn("Vorlage einfügen …", names)
        self.assertIn("Regex-Tester & Live-Matcher …", names)


if __name__ == "__main__":
    unittest.main()
