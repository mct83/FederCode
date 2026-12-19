# -*- coding: utf-8 -*-
"""Tests für preview_server.py (Vorschau-Server, ohne Browser und ohne GUI)."""
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
import urllib.error
import urllib.request

from federcode_app.preview_server import (VERSION_PATH, PreviewServer, charset_for,
                                          inject_reload)


def get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.headers.get("Content-Type"), r.headers.get("Cache-Control"), r.read()


class TestInject(unittest.TestCase):
    def test_before_body(self):
        out = inject_reload(b"<html><BODY><p>x</p></BODY></html>", 7)
        self.assertIn(b"var v=7", out)
        self.assertLess(out.index(b"<script>"), out.index(b"</BODY>"))
        self.assertIn(VERSION_PATH.encode(), out)

    def test_without_body_appends(self):
        out = inject_reload(b"<p>kurz</p>", 1)
        self.assertTrue(out.startswith(b"<p>kurz</p><script>"))

    def test_utf16_untouched(self):
        data = "\ufeff<html></html>".encode("utf-16-le")
        self.assertEqual(inject_reload(data, 1), data)

    def test_charset_names(self):
        self.assertEqual(charset_for("cp1252"), "windows-1252")
        self.assertEqual(charset_for("utf-8-sig"), "utf-8")


class TestServer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.tmp.name
        os.makedirs(os.path.join(d, "css"))
        self.page = os.path.join(d, "seite.html")
        with open(self.page, "w", encoding="utf-8") as f:
            f.write('<html><head><link rel="stylesheet" href="css/stil.css"></head>'
                    "<body><h1>Grüße</h1></body></html>")
        with open(os.path.join(d, "css", "stil.css"), "w") as f:
            f.write("h1 { color: red; }")
        with open(os.path.join(d, "bild.png"), "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\nxxxx")
        self.srv = PreviewServer(d)
        self.srv.start()
        self.base = f"http://127.0.0.1:{self.srv.port}"

    def tearDown(self):
        self.srv.stop()
        self.tmp.cleanup()

    def test_binds_localhost_random_port(self):
        self.assertTrue(self.srv.running)
        self.assertEqual(self.srv._httpd.server_address[0], "127.0.0.1")
        self.assertGreater(self.srv.port, 1023)

    def test_html_with_reload_script(self):
        url = self.srv.url_for(self.page)
        self.assertEqual(url, self.base + "/seite.html")
        status, ctype, cache, body = get(url)
        self.assertEqual(status, 200)
        self.assertTrue(ctype.startswith("text/html"))
        self.assertEqual(cache, "no-store")
        self.assertIn("Grüße".encode("utf-8"), body)
        self.assertIn(b"FederCode Live-Vorschau", body)

    def test_relative_assets(self):
        _s, ctype, _c, body = get(self.base + "/css/stil.css")
        self.assertEqual(ctype, "text/css")
        self.assertEqual(body, b"h1 { color: red; }")   # ohne Skript
        _s, ctype, _c, body = get(self.base + "/bild.png")
        self.assertEqual(ctype, "image/png")

    def test_index_for_folder(self):
        with open(os.path.join(self.tmp.name, "index.html"), "w") as f:
            f.write("<body>Start</body>")
        self.assertIn(b"Start", get(self.base + "/")[3])

    def test_version_and_bump(self):
        self.assertEqual(get(self.base + VERSION_PATH)[3], b"1")
        self.assertEqual(self.srv.bump(), 2)
        self.assertEqual(get(self.base + VERSION_PATH)[3], b"2")
        self.assertIn(b"var v=2", get(self.srv.url_for(self.page))[3])

    def test_override_serves_buffer(self):
        self.srv.set_override(self.page, "<body>ungespeichert ä</body>".encode("cp1252"),
                              "windows-1252")
        _s, ctype, _c, body = get(self.srv.url_for(self.page))
        self.assertIn("ungespeichert ä".encode("cp1252"), body)
        self.assertIn("charset=windows-1252", ctype)
        self.srv.clear_override()
        self.assertIn("Grüße".encode("utf-8"), get(self.srv.url_for(self.page))[3])

    def test_no_access_outside_folder(self):
        for path in ("/../geheim.txt", "/%2e%2e/geheim.txt", "/css/../../geheim.txt",
                     "/nicht-da.html"):
            with self.assertRaises(urllib.error.HTTPError) as cm:
                get(self.base + path)
            self.assertEqual(cm.exception.code, 404, path)

    def test_url_quoting(self):
        page = os.path.join(self.tmp.name, "mit leer zeichen.html")
        with open(page, "w") as f:
            f.write("<body>ok</body>")
        url = self.srv.url_for(page)
        self.assertIn("mit%20leer%20zeichen.html", url)
        self.assertIn(b"ok", get(url)[3])

    def test_stop_frees_port(self):
        port = self.srv.port
        self.srv.stop()
        self.assertFalse(self.srv.running)
        with socket.socket() as s:
            s.bind(("127.0.0.1", port))   # Port ist wieder frei
        with self.assertRaises(OSError):
            get(f"http://127.0.0.1:{port}{VERSION_PATH}")


NODE_HARNESS = r"""
const vm = require("vm");
const [base, script] = process.argv.slice(-2);
const ctx = {
  fetch: (u, o) => fetch(base + u, o), setTimeout,
  location: {pathname: "/seite.html", reload() { console.log("RELOAD"); process.exit(0); }},
  sessionStorage: {getItem() { return null; }, setItem() {}, removeItem() {}},
  scrollY: 0, scrollTo() {}, addEventListener() {},
};
vm.runInNewContext(script, ctx);
setTimeout(() => { console.log("TIMEOUT"); process.exit(1); }, 8000);
"""


@unittest.skipUnless(shutil.which("node"), "Node.js nicht installiert (nur für diesen Test nötig)")
class TestReloadScriptInNode(unittest.TestCase):
    """Führt das eingefügte Browser-Skript in Node.js aus (wie im Browser, ohne Fenster)."""

    def test_reloads_only_after_bump(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "seite.html")
            with open(page, "w") as f:
                f.write("<body>x</body>")
            srv = PreviewServer(d)
            srv.start()
            try:
                html = get(srv.url_for(page))[3].decode()
                script = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
                proc = subprocess.Popen(["node", "-e", NODE_HARNESS, "--",
                                         f"http://127.0.0.1:{srv.port}", script],
                                        stdout=subprocess.PIPE, text=True)
                time.sleep(1.6)                      # zwei Abfragen ohne Änderung
                self.assertIsNone(proc.poll(), "Seite wurde ohne Änderung neu geladen")
                srv.bump()                           # = Datei gespeichert
                out, _ = proc.communicate(timeout=10)
                self.assertIn("RELOAD", out)
            finally:
                srv.stop()


if __name__ == "__main__":
    unittest.main()
