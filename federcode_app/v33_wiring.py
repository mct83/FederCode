# -*- coding: utf-8 -*-
"""
v33_wiring.py – Mixin V33Actions für FederCode 3.3.0 (alle 9 neuen Funktionen).

Zweck:     Bindet CSV-/Tabellen-Helfer, Vorlagen-Generator, Diff-Erweiterung
           (Tabs & Zwischenablage), Passwort-/UUID-/Hash-Generator, Regex-Tester,
           Datenschutz-Anonymisierer, Webhook-/Home-Assistant-Brücke, Code-Folding
           und Externe Werkzeuge sauber an FederCodeApp an, ohne app.py wachsen zu lassen.
Schnittstelle:
    Mixin V33Actions mit _init_v33(), _start_v33_services(), _apply_v33_theme(),
    _apply_v33_settings(), _shutdown_v33(), on_document_saved_v33(),
    maybe_apply_template_v33() sowie allen Aktionsmethoden.
Benutzt von: v3_wiring.py, menus_v33.py, file_actions.py, tab_actions.py.
"""

from . import (
    anonymizer, csv_dialog, diff_extra, external_tools, external_tools_dialog,
    generators, menus_v33, regex_tester, templates, webhook_bridge, webhook_dialog,
)
from .anonymizer import PrivacyAnonymizer
from .code_folding import CodeFoldingManager
from .i18n import tr
from .v34_wiring import V34Actions
from .webhook_bridge import WebhookCommandServer


class V33Actions(V34Actions):
    """Mixin für alle neuen 3.3.0-Funktionen (über V3Actions in FederCodeApp eingebunden)."""

    def _init_v33(self):
        self.anonymizer = PrivacyAnonymizer()
        self.code_folding = CodeFoldingManager(self)
        self.webhook_server: WebhookCommandServer | None = None
        self.editor.gutter.bind("<Double-Button-1>", self.code_folding.on_gutter_double_click, add="+")
        self._init_v34()

    def _start_v33_services(self):
        self.sync_webhook_listener()

    def _apply_v33_theme(self):
        if hasattr(self, "code_folding"):
            self.code_folding.sync_with_settings()
        self._apply_v34_theme()

    def _apply_v33_settings(self):
        if hasattr(self, "code_folding"):
            self.code_folding.sync_with_settings()
        self.sync_webhook_listener()
        self.refresh_external_tools()
        self._apply_v34_settings()

    def _shutdown_v33(self):
        if getattr(self, "webhook_server", None) is not None:
            self.webhook_server.stop()
            self.webhook_server = None

    # ------------------------------------------------- 1. CSV-/Tabellen-Helfer
    def open_csv_helper(self):
        return csv_dialog.open_csv_helper(self)

    # ------------------------------------------------- 2. Vorlagen-Generator
    def open_template_dialog(self):
        return templates.open_template_dialog(self)

    def maybe_apply_template_v33(self):
        return templates.maybe_apply_auto_template(self)

    # ------------------------------------------------- 3. Diff-Erweiterung
    def compare_open_tabs(self, left_idx=None, right_idx=None):
        return diff_extra.compare_tabs(self, left_idx=left_idx, right_idx=right_idx)

    def compare_with_clipboard(self, clipboard_text=None):
        return diff_extra.compare_with_clipboard(self, clipboard_text=clipboard_text)

    # ------------------------------------------------- 4. Generatoren
    def open_generators_dialog(self):
        return generators.open_generators_dialog(self)

    # ------------------------------------------------- 5. Regex-Tester
    def open_regex_tester(self):
        return regex_tester.open_regex_tester(self)

    # ------------------------------------------------- 6. Datenschutz-Anonymisierer
    def open_anonymizer_dialog(self):
        return anonymizer.open_anonymizer_dialog(self)

    # ------------------------------------------------- 7. Webhook & Home Assistant
    def open_webhook_dialog(self):
        return webhook_dialog.open_webhook_dialog(self)

    def sync_webhook_listener(self):
        want = bool(self.settings.get("webhook_listener_enabled", False))
        port = int(self.settings.get("webhook_listener_port", 18765))
        token = self.settings.get("webhook_listener_token", "")
        srv = getattr(self, "webhook_server", None)
        if not want:
            if srv is not None:
                srv.stop()
                self.webhook_server = None
            return
        if srv is not None and srv.is_running and srv.port == port and srv.token == token:
            return
        if srv is not None:
            srv.stop()
        srv = WebhookCommandServer(self, port=port, token=token)
        ok, msg = srv.start()
        if ok:
            self.webhook_server = srv
        else:
            self.webhook_server = None
            if hasattr(self, "statusbar"):
                self.statusbar.show_message(tr("Webhook-Listener konnte nicht starten: {err}", err=msg))

    def send_webhook_now(self, event: str = "manual"):
        url = (self.settings.get("webhook_url", "") or "").strip()
        if not url:
            if hasattr(self, "statusbar"):
                self.statusbar.show_message(tr("Keine Webhook-URL konfiguriert"))
            return None
        payload = webhook_bridge.build_save_payload(self, event=event)
        token = self.settings.get("webhook_token", "")

        def _done(ok: bool, msg: str):
            def _notify():
                if hasattr(self, "statusbar"):
                    if ok:
                        self.statusbar.show_message(tr("Webhook gesendet ({msg})", msg=msg))
                    else:
                        self.statusbar.show_message(tr("Webhook-Fehler: {msg}", msg=msg))
            try:
                self.root.after(0, _notify)
            except Exception:
                pass

        return webhook_bridge.send_webhook_async(url, payload, token=token, callback=_done)

    def on_document_saved_v33(self):
        if self.settings.get("webhook_on_save", False) and (self.settings.get("webhook_url", "") or "").strip():
            self.send_webhook_now(event="document_saved")

    # ------------------------------------------------- 8. Code-Folding
    def toggle_code_fold(self):
        if hasattr(self, "code_folding"):
            return self.code_folding.toggle_fold()
        return False

    def unfold_all_code(self):
        if hasattr(self, "code_folding"):
            n = self.code_folding.unfold_all()
            self.statusbar.show_message(tr("{n} gefaltete Blöcke entfaltet", n=n))
            return n
        return 0

    # ------------------------------------------------- 9. Externe Werkzeuge
    def open_external_tools_dialog(self):
        return external_tools_dialog.open_external_tools_dialog(self)

    def run_configured_external_tool(self, tool: dict):
        return external_tools.execute_external_tool(self, tool)

    def refresh_external_tools(self):
        menus_v33.rebuild_external_tools_menu(self)
        menus_v33.bind_external_tool_shortcuts(self)
