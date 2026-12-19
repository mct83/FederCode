# -*- coding: utf-8 -*-
"""
preview_actions.py – „Vorschau im Browser“ (Strg+Umschalt+P oder F12).

Öffnet die aktuelle Datei im Standard-Browser über preview_server.py
(http://127.0.0.1:<Port>/…). Nach jedem Speichern lädt der Browser die Seite
von selbst neu. Optional („Vorschau: auch ungespeicherte Änderungen“, Standard
AUS) wird nach einer kurzen Tipp-Pause der Editor-Inhalt gezeigt, ohne zu speichern.
Beim Schließen des Editors wird der Server sauber beendet.

Mixin-Klasse für app.FederCodeApp. Erwartet in self:
    root, text, settings, path, dirty, encoding, newline, statusbar, vars,
    save_file(), save_file_as(), _debounce()
Schnittstelle:
    preview_in_browser(event=None)   – Menü/Tastenkürzel
    toggle_preview_live()            – Häkchen im Menü (Einstellung preview_live_unsaved)
    preview_after_save()             – von file_actions._write_to nach Erfolg
    preview_text_changed()           – von view_updates._on_text_change
    stop_preview()                   – beim Beenden (app.on_close)
    preview                          – laufender PreviewServer oder None
"""

import shutil
import tempfile
import webbrowser
from pathlib import Path
from tkinter import messagebox

from . import file_io
from .i18n import tr
from .preview_server import MD_SUFFIXES, PreviewServer, charset_for
from .settings import save_settings
from .themes import is_dark_theme

LIVE_DELAY_MS = 800        # Tipp-Pause, bevor ungespeicherte Änderungen gezeigt werden
UNSAVED_NAME = "unbenannt.html"
UNSAVED_MD_NAME = "unbenannt.md"


class PreviewActions:
    preview = None
    _preview_target = None       # Path der gezeigten Datei
    _preview_from_buffer = False  # einmalig ungespeicherten Inhalt zeigen (bis Speichern)
    _preview_tmp = None          # Ordner für noch nie gespeicherte Texte

    def _is_markdown_doc(self) -> bool:
        if getattr(self, "lang", "") == "markdown":
            return True
        return bool(self.path and Path(self.path).suffix.lower() in MD_SUFFIXES)

    def preview_in_browser(self, event=None):
        is_md = self._is_markdown_doc()
        if is_md and not self.settings.get("markdown_preview_enabled", True):
            messagebox.showinfo(
                tr("Vorschau im Browser"),
                tr("Die Markdown-Vorschau ist ausgeschaltet.\n"
                   "Aktiviere sie unter Extras → Markdown-Vorschau aktivieren."),
                parent=self.root)
            return "break"
        if not self._preview_ask_save():
            return "break"
        if self.path:
            target = Path(self.path)
        else:
            if not self._preview_tmp:
                self._preview_tmp = tempfile.mkdtemp(prefix="federcode_vorschau_")
            target = Path(self._preview_tmp) / (UNSAVED_MD_NAME if is_md else UNSAVED_NAME)
        folder = target.parent.resolve()
        if self.preview is None or self.preview.root != folder:
            self.stop_preview(keep_tmp=True)
            self.preview = PreviewServer(folder)
            try:
                self.preview.start()
            except OSError as e:
                self.preview = None
                messagebox.showerror(tr("Vorschau"),
                                     tr("Der Vorschau-Server ließ sich nicht starten:\n{err}", err=e))
                return "break"
        self.preview.set_markdown_mode(
            bool(self.settings.get("markdown_preview_enabled", True)),
            dark=(is_dark_theme(self.settings["theme"])))
        self._preview_target = target
        self._preview_sync()
        url = self.preview.url_for(target)
        webbrowser.open(url)
        self.statusbar.set_format(tr("Vorschau: {url}  (lädt nach dem Speichern neu)", url=url))
        return "break"

    def _preview_ask_save(self) -> bool:
        """Ungespeichert? Fragen: speichern oder Vorschau direkt aus dem Editor."""
        if self.path is None:
            answer = messagebox.askyesnocancel(
                tr("Vorschau im Browser"),
                tr("Der Text wurde noch nicht gespeichert.\n\n"
                   "Ja = jetzt speichern (dann funktionieren auch relative Pfade zu CSS, "
                   "JavaScript und Bildern)\nNein = Vorschau direkt aus dem Editor"))
            if answer is None:
                return False
            return self.save_file_as() if answer else True
        if self.dirty:
            answer = messagebox.askyesnocancel(
                tr("Vorschau im Browser"),
                tr("„{name}“ hat ungespeicherte Änderungen.\n\n"
                   "Ja = speichern und Vorschau zeigen\n"
                   "Nein = Vorschau mit dem ungespeicherten Inhalt aus dem Editor",
                   name=Path(self.path).name))
            if answer is None:
                return False
            if answer:
                return self.save_file()
            self._preview_from_buffer = True
        return True

    def _preview_uses_buffer(self) -> bool:
        return (self.path is None or self._preview_from_buffer
                or bool(self.settings["preview_live_unsaved"]))

    def _preview_sync(self):
        """Ungespeicherten Inhalt an den Server übergeben (im Tk-Hauptthread!)."""
        srv, target = self.preview, self._preview_target
        if not srv or not target:
            return
        if not self._preview_uses_buffer() or self._preview_shows_other_file():
            srv.clear_override()
            return
        content = self.text.get("1.0", "end-1c")
        try:
            data = file_io.encode_text(content, self.encoding, self.newline)
            charset = charset_for(self.encoding)
        except UnicodeEncodeError:
            data, charset = content.encode("utf-8"), "utf-8"
        srv.set_override(target, data, charset)

    def _preview_shows_other_file(self) -> bool:
        """Zeigt der Browser gerade eine andere Datei als die im Editor?"""
        if self.path is None:
            return (self._preview_target.name not in (UNSAVED_NAME, UNSAVED_MD_NAME)
                    or not self._preview_tmp)
        return Path(self.path).resolve() != self._preview_target.resolve()

    def preview_text_changed(self):
        if self.preview and self.settings["preview_live_unsaved"]:
            self._debounce("preview", LIVE_DELAY_MS, self._preview_refresh)

    def _preview_refresh(self):
        if self.preview and not self._preview_shows_other_file():
            self._preview_sync()
            self.preview.bump()

    def preview_after_save(self):
        self._preview_from_buffer = False
        if self.preview and self._preview_target and not self._preview_shows_other_file():
            self._preview_sync()
            self.preview.bump()

    def toggle_preview_live(self):
        self.settings["preview_live_unsaved"] = bool(self.vars["preview_live"].get())
        save_settings(self.settings)
        if self.preview:
            self._preview_refresh()

    def toggle_markdown_preview(self):
        on = bool(self.vars["markdown_preview"].get())
        self.settings["markdown_preview_enabled"] = on
        save_settings(self.settings)
        if self.preview:
            if not on and self._preview_target and self._preview_target.suffix.lower() in MD_SUFFIXES:
                self.stop_preview()
            else:
                self.preview.set_markdown_mode(on, dark=(is_dark_theme(self.settings["theme"])))
                self._preview_refresh()

    def preview_theme_changed(self):
        if self.preview:
            self.preview.set_markdown_mode(
                bool(self.settings.get("markdown_preview_enabled", True)),
                dark=(is_dark_theme(self.settings["theme"])))
            if self._preview_target and self._preview_target.suffix.lower() in MD_SUFFIXES:
                self.preview.bump()

    def stop_preview(self, keep_tmp=False):
        if self.preview:
            self.preview.stop()
            self.preview = None
            self.statusbar.set_format(tr("Vorschau beendet"))
        if self._preview_tmp and not keep_tmp:
            shutil.rmtree(self._preview_tmp, ignore_errors=True)
            self._preview_tmp = None
