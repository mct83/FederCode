# -*- coding: utf-8 -*-
"""
webhook_bridge.py – Webhook- & Home-Assistant-Brücke (ausgehend & eingehend, 3.3.0).

Zweck:     Sendet JSON-Webhooks (z. B. an Home Assistant) beim Speichern oder manuell
           nicht-blockierend im Hintergrundthread via urllib.request (optional mit
           Bearer-Token). Optionaler lokaler HTTP-Listener (ThreadingHTTPServer auf
           127.0.0.1) nimmt JSON-POST-Befehle (status, insert_text, new_tab, open_file,
           notify) entgegen, prüft optional X-FederCode-Token und führt sie sicher über
           root.after(...) im Hauptthread aus.
Schnittstelle:
    build_save_payload(app, event="document_saved") -> dict
    send_webhook_sync(url, payload, token="", timeout=5.0) -> tuple[bool, str]
    send_webhook_async(url, payload, token="", callback=None) -> threading.Thread
    WebhookCommandServer(app, port=18765, token="", dispatcher=None):
        .start(), .stop(), .is_running, .actual_port
Benutzt von: v33_wiring.py, webhook_dialog.py, tests/test_v33_features.py.
"""

from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import queue
import threading
import urllib.error
import urllib.request

from . import VERSION
from .i18n import tr


def build_save_payload(app, event: str = "document_saved") -> dict:
    """Erstellt ein kompaktes JSON-Payload für ausgehende Webhooks."""
    content = app.text.get("1.0", "end-1c")
    path = app.path or ""
    filename = Path(path).name if path else "untitled"
    return {
        "event": event,
        "filename": filename,
        "path": path,
        "chars": len(content),
        "lines": content.count("\n") + (1 if content else 0),
        "excerpt": content[:400],
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def send_webhook_sync(
    url: str,
    payload: dict,
    token: str = "",
    timeout: float = 5.0,
) -> tuple[bool, str]:
    """Sendet einen JSON-POST-Webhook synchron (für Hintergrundthread & Tests)."""
    target = (url or "").strip()
    if not target.startswith(("http://", "https://")):
        return False, tr("Ungültige Webhook-URL (http:// oder https:// erwartet).")
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json; charset=utf-8", "User-Agent": f"FederCode/{VERSION}"}
    if token:
        headers["Authorization"] = f"Bearer {token.strip()}"
    req = urllib.request.Request(target, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return True, f"HTTP {resp.status}"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code}: {exc.reason}"
    except Exception as exc:
        return False, str(exc)


def send_webhook_async(
    url: str,
    payload: dict,
    token: str = "",
    callback=None,
) -> threading.Thread:
    """Sendet einen Webhook nicht-blockierend im Daemon-Thread."""
    def _worker():
        ok, msg = send_webhook_sync(url, payload, token=token)
        if callback is not None:
            callback(ok, msg)

    t = threading.Thread(target=_worker, daemon=True, name="federcode-webhook")
    t.start()
    return t


def execute_incoming_command(app, data: dict) -> dict:
    """Führt einen eingehenden JSON-Befehl im Hauptthread der App aus."""
    cmd = str(data.get("command", "")).strip().lower()
    if cmd == "status":
        content = app.text.get("1.0", "end-1c")
        return {
            "ok": True,
            "path": app.path or "",
            "tabs": len(getattr(app, "tabs", [])),
            "chars": len(content),
            "dirty": bool(getattr(app, "dirty", False)),
        }
    if cmd == "insert_text":
        txt = str(data.get("text", ""))
        if not app.read_only and txt:
            app.text.edit_separator()
            app.text.insert("insert", txt)
            app.text.edit_separator()
        return {"ok": True, "inserted": len(txt)}
    if cmd == "new_tab":
        app.new_tab()
        txt = str(data.get("text", ""))
        if txt and not app.read_only:
            app.text.insert("1.0", txt)
        return {"ok": True, "tabs": len(app.tabs)}
    if cmd == "open_file":
        path = str(data.get("path", "")).strip()
        if not path or not Path(path).is_file():
            return {"ok": False, "error": "file_not_found"}
        opened = bool(app.open_path(path, ask=False))
        return {"ok": opened, "path": path}
    if cmd == "notify":
        msg = str(data.get("message", "")).strip()
        if msg:
            app.statusbar.show_message(msg)
        return {"ok": True, "message": msg}
    return {"ok": False, "error": f"unknown_command: {cmd}"}


class WebhookCommandServer:
    """Lokaler HTTP-Befehls-Listener auf 127.0.0.1 für Home Assistant & Skripte."""

    def __init__(self, app, port: int = 18765, token: str = "", dispatcher=None):
        self.app = app
        self.port = int(port)
        self.token = token or ""
        self._dispatcher = dispatcher
        self._queue: queue.Queue = queue.Queue()
        self._poll_job = None
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def is_running(self) -> bool:
        return self._httpd is not None

    @property
    def actual_port(self) -> int:
        if self._httpd is None:
            return 0
        return int(self._httpd.server_address[1])

    def _poll_queue(self):
        self._poll_job = None
        while True:
            try:
                fn, done, holder = self._queue.get_nowait()
            except queue.Empty:
                break
            try:
                holder["res"] = fn()
            except Exception as exc:
                holder["err"] = str(exc)
            finally:
                done.set()
        if self._httpd is not None:
            try:
                self._poll_job = self.app.root.after(20, self._poll_queue)
            except Exception:
                self._poll_job = None

    def _run_on_main(self, fn):
        if self._dispatcher is not None:
            return self._dispatcher(fn)
        done = threading.Event()
        holder = {}
        self._queue.put((fn, done, holder))
        if not done.wait(timeout=5.0):
            return {"ok": False, "error": "timeout"}
        if "err" in holder:
            return {"ok": False, "error": holder["err"]}
        return holder.get("res", {"ok": True})

    def start(self) -> tuple[bool, str]:
        if self._httpd is not None:
            return True, f"127.0.0.1:{self.actual_port}"
        bridge = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                return

            def _send_json(self, code: int, obj: dict):
                raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_POST(self):
                if bridge.token:
                    got = self.headers.get("X-FederCode-Token", "")
                    if got != bridge.token:
                        self._send_json(403, {"ok": False, "error": "forbidden"})
                        return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    length = 0
                raw = self.rfile.read(min(length, 1024 * 1024))
                try:
                    data = json.loads(raw.decode("utf-8") or "{}")
                except (UnicodeDecodeError, json.JSONDecodeError):
                    self._send_json(400, {"ok": False, "error": "invalid_json"})
                    return
                if not isinstance(data, dict):
                    self._send_json(400, {"ok": False, "error": "object_required"})
                    return
                res = bridge._run_on_main(lambda: execute_incoming_command(bridge.app, data))
                self._send_json(200 if res.get("ok") else 400, res)

        try:
            self._httpd = ThreadingHTTPServer(("127.0.0.1", self.port), _Handler)
        except OSError as exc:
            self._httpd = None
            return False, str(exc)
        self._thread = threading.Thread(
            target=self._httpd.serve_forever, daemon=True, name="federcode-webhook-listener"
        )
        self._thread.start()
        if self._dispatcher is None:
            self._poll_job = self.app.root.after(20, self._poll_queue)
        return True, f"127.0.0.1:{self.actual_port}"

    def stop(self):
        if self._poll_job is not None:
            try:
                self.app.root.after_cancel(self._poll_job)
            except Exception:
                pass
            self._poll_job = None
        if self._httpd is not None:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:
                pass
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
