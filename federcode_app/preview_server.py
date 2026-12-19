# -*- coding: utf-8 -*-
"""
preview_server.py – kleiner lokaler Webserver für „Vorschau im Browser“ (ohne GUI).

Wie bei Brackets/Phoenix Code: Der Ordner der HTML-Datei wird unter
http://127.0.0.1:<zufälliger freier Port>/ bereitgestellt, damit relative
Pfade zu CSS, JavaScript und Bildern funktionieren. In jede ausgelieferte
HTML-Seite wird ein winziges Skript eingefügt, das alle 0,7 s
/__fc_version abfragt und die Seite neu lädt, sobald sich die Nummer ändert
(Scrollposition bleibt erhalten).

Sicherheit: nur 127.0.0.1 (von anderen Rechnern nicht erreichbar), nur Lesen
(GET/HEAD), keine Ordnerauflistung, nichts außerhalb des Ordners.
Thread-Hinweis: Der Server läuft in einem eigenen Thread und fasst Tk NIE an.
Ungespeicherte Inhalte legt der Editor vorher mit set_override() hier ab.

Schnittstelle:
    PreviewServer(ordner)
        .start() -> port          .stop()          .running, .port, .root
        .url_for(dateipfad) -> "http://127.0.0.1:port/unter/ordner/datei.html"
        .version                  – aktuelle Nummer;  .bump() -> neue Nummer
        .set_override(dateipfad, bytes, charset=None) / .clear_override()
              – diese Datei aus dem Editor statt von der Platte ausliefern
    inject_reload(html_bytes, version) -> bytes   – Skript vor </body> einfügen
    charset_for(kodierungs_schlüssel) -> "utf-8" | "windows-1252" | …
Benutzt von: preview_actions.py
"""

import http.server
import threading
import urllib.parse
from pathlib import Path

from .markdown_render import render_markdown_page

VERSION_PATH = "/__fc_version"
HTML_SUFFIXES = (".html", ".htm", ".xhtml")
MD_SUFFIXES = (".md", ".markdown")
POLL_MS = 700

RELOAD_SCRIPT = """<script>/* FederCode Live-Vorschau */(function(){
var v=%d,k="fc_scroll_"+location.pathname,f=0;
try{var y=sessionStorage.getItem(k);if(y!==null){sessionStorage.removeItem(k);
addEventListener("load",function(){scrollTo(0,+y);});}}catch(e){}
function t(){fetch("%s",{cache:"no-store"}).then(function(r){return r.text();})
.then(function(n){f=0;if(+n!==v){try{sessionStorage.setItem(k,scrollY);}catch(e){}
location.reload();}else{setTimeout(t,%d);}})
.catch(function(){if(++f<20){setTimeout(t,2000);}});}
setTimeout(t,%d);})();</script>"""

_CHARSETS = {"utf-8": "utf-8", "utf-8-sig": "utf-8", "cp1252": "windows-1252",
             "latin-1": "iso-8859-1", "utf-16-le": "utf-16le", "utf-16-be": "utf-16be"}


def charset_for(encoding_key: str):
    return _CHARSETS.get(encoding_key)


def inject_reload(data: bytes, version: int) -> bytes:
    """Live-Reload-Skript einfügen (vor dem letzten </body>, sonst ans Ende).
    UTF-16-Dateien bleiben unverändert (dort passt reines ASCII nicht hinein)."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data
    script = (RELOAD_SCRIPT % (version, VERSION_PATH, POLL_MS, POLL_MS)).encode("ascii")
    pos = data.lower().rfind(b"</body>")
    if pos < 0:
        return data + script
    return data[:pos] + script + data[pos:]


class PreviewServer:
    def __init__(self, folder):
        self.root = Path(folder).resolve()
        self.version = 1
        self.port = None
        self._httpd = None
        self._thread = None
        self._override = None   # (Pfad relativ zum Ordner als "a/b.html", bytes, charset)
        self._markdown_enabled = False
        self._markdown_dark = True

    def set_markdown_mode(self, enabled: bool, dark: bool = True):
        self._markdown_enabled = bool(enabled)
        self._markdown_dark = bool(dark)

    @property
    def running(self) -> bool:
        return self._httpd is not None

    def bump(self) -> int:
        self.version += 1
        return self.version

    def set_override(self, path, data: bytes, charset=None):
        self._override = (self._rel(path), bytes(data), charset)

    def clear_override(self):
        self._override = None

    def _rel(self, path) -> str:
        return Path(path).resolve().relative_to(self.root).as_posix()

    def url_for(self, path) -> str:
        rel = urllib.parse.quote(self._rel(path))
        return f"http://127.0.0.1:{self.port}/{rel}"

    def start(self) -> int:
        if self._httpd:
            return self.port
        server = self

        class Handler(_Handler):
            owner = server

        self._httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        httpd = self._httpd
        self._thread = threading.Thread(target=lambda: httpd.serve_forever(poll_interval=0.1),
                                        name="FederCode-Vorschau", daemon=True)
        self._thread.start()
        return self.port

    def stop(self):
        httpd, self._httpd = self._httpd, None
        if httpd:
            httpd.shutdown()
            httpd.server_close()
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None


class _Handler(http.server.BaseHTTPRequestHandler):
    owner: PreviewServer = None

    def log_message(self, *args):   # keine Ausgabe in die Konsole
        pass

    def do_HEAD(self):
        self.do_GET(head=True)

    def do_GET(self, head=False):
        srv = self.owner
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path == VERSION_PATH:
            return self._send(str(srv.version).encode(), "text/plain; charset=utf-8", head)
        rel = path.lstrip("/")
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        ov = srv._override
        if ov and ov[0] == rel:
            data, charset = ov[1], ov[2]
        else:
            file = (srv.root / rel).resolve()
            if not file.is_relative_to(srv.root) or not file.is_file():
                return self._send(b"Nicht gefunden", "text/plain; charset=utf-8", head, 404)
            try:
                data = file.read_bytes()
            except OSError:
                return self._send(b"Nicht lesbar", "text/plain; charset=utf-8", head, 403)
            charset = None
        ctype = self.guess_type(rel)
        if srv._markdown_enabled and rel.lower().endswith(MD_SUFFIXES):
            md_text = None
            for enc in (charset or "utf-8", "utf-8", "cp1252", "latin-1"):
                try:
                    md_text = data.decode(enc)
                    break
                except (UnicodeDecodeError, LookupError):
                    continue
            html_str = render_markdown_page(md_text or "", title=Path(rel).name,
                                            dark=srv._markdown_dark)
            data = inject_reload(html_str.encode("utf-8"), srv.version)
            return self._send(data, "text/html; charset=utf-8", head)
        if rel.lower().endswith(HTML_SUFFIXES):
            data = inject_reload(data, srv.version)
            ctype = "text/html"
        if charset and (ctype.startswith("text/") or ctype.endswith(("javascript", "json"))):
            ctype += f"; charset={charset}"
        self._send(data, ctype, head)

    @staticmethod
    def guess_type(rel: str) -> str:
        import mimetypes
        ctype, _ = mimetypes.guess_type(rel)
        return ctype or "application/octet-stream"

    def _send(self, data: bytes, ctype: str, head=False, status=200):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")   # immer frisch laden
        self.end_headers()
        if not head:
            self.wfile.write(data)
