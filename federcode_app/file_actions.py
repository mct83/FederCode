# -*- coding: utf-8 -*-
"""
file_actions.py – Datei-Menü: Neu, Öffnen, Speichern, Kodierung, Zeilenende,
Zuletzt geöffnet, Drag & Drop, „Datei wurde außerhalb geändert“.

Mixin-Klasse für app.FederCodeApp. Erwartet in self:
    root, text, settings, path, encoding, newline, dirty, read_only, manual_lang,
    update_language(), schedule_all(), update_status(), update_title(), rebuild_recent_menu()
Schnittstelle:
    new_file(), open_file(), open_path(pfad), save_file() -> bool, save_file_as() -> bool,
    reload_with_encoding(schlüssel), set_save_encoding(schlüssel), set_newline("CRLF"|"LF"|"CR"),
    confirm_discard() -> bool, open_dropped(pfade), check_disk_change()
Die eigentliche Datei-Technik (Kodierung, sicheres Speichern) steckt in file_io.py.
"""

import os
from pathlib import Path
from tkinter import filedialog, messagebox

from . import file_io
from .i18n import N_, tr
from .settings import add_recent, save_settings

_FILETYPES = (
    (N_("Alle Dateien"), "*.*"),
    (N_("Text & Markup"), "*.txt *.md *.markdown *.html *.htm *.xml *.svg *.log *.rst"),
    (N_("Daten & Konfiguration"), "*.json *.csv *.tsv *.yaml *.yml *.toml *.ini *.cfg *.conf *.reg"),
    (N_("Code & Skripte"), "*.py *.js *.ts *.css *.c *.cpp *.h *.cs *.java *.php *.sql "
                           "*.ps1 *.bat *.cmd *.sh"),
)


def filetypes():
    """Dateityp-Auswahl für die Dialoge, in der eingestellten Sprache."""
    return tuple((tr(name), pattern) for name, pattern in _FILETYPES)


READ_ONLY_BYTES = 20 * 1024 * 1024  # ab 20 MB nur lesend öffnen (umschaltbar)


class FileActions:
    # ------------------------------------------------------------- Öffnen
    def _is_empty_unnamed_tab(self) -> bool:
        return self.path is None and not self.dirty and self.text.get("1.0", "end-1c") == ""

    def new_file(self):
        if self.settings.get("tabs_enabled", True) and getattr(self, "tabs", None):
            self.new_tab()
            return
        if not self.confirm_discard():
            return
        self._set_content("")
        self.path = None
        self.encoding = "utf-8"
        self.newline = self.settings["default_newline"]
        self.manual_lang = None
        self._disk_stamp = None
        self.set_read_only(False)
        if hasattr(self, "code_folding"):
            self.code_folding.unfold_all()
        self._after_load()
        if hasattr(self, "maybe_apply_template_v33"):
            self.maybe_apply_template_v33()

    def open_file(self):
        if not self.settings.get("tabs_enabled", True):
            if not self.confirm_discard():
                return
        folder = os.path.dirname(self.path) if self.path else None
        path = filedialog.askopenfilename(title=tr("Datei öffnen"), filetypes=filetypes(),
                                          initialdir=folder)
        if path:
            self.open_path(path, ask=False)

    def open_path(self, path: str, ask: bool = True, encoding: str | None = None) -> bool:
        """Datei laden. Im Tab-Modus wird ein neuer Tab angelegt (statt den aktuellen zu ersetzen)."""
        created_tab = False
        prev_tab = getattr(self, "active_tab", 0)
        if encoding is None:
            existing = self.find_tab_by_path(path)
            if existing is not None and existing != self.active_tab:
                self.switch_tab(existing)
                return True
            if (existing is None
                    and self.settings.get("tabs_enabled", True)
                    and getattr(self, "tabs", None)
                    and not self._is_empty_unnamed_tab()):
                self._save_active_tab_state()
                self.tabs.append(self._make_empty_tab())
                self.active_tab = len(self.tabs) - 1
                created_tab = True
                ask = False
        if ask and not self.confirm_discard():
            return False
        try:
            size = os.path.getsize(path)
            loaded = file_io.load_file(path, encoding, self.settings["default_newline"])
        except OSError as e:
            if created_tab:
                self.tabs.pop()
                self.active_tab = prev_tab
                self.refresh_tab_bar()
            messagebox.showerror(tr("Fehler"),
                                 tr("Datei konnte nicht geöffnet werden:\n{err}", err=e))
            return False
        if loaded.had_nul and not messagebox.askyesno(
                tr("Binärdatei?"), tr("Die Datei enthält NUL-Zeichen und ist vermutlich keine "
                                      "Textdatei. Trotzdem öffnen?")):
            if created_tab:
                self.tabs.pop()
                self.active_tab = prev_tab
                self.refresh_tab_bar()
            return False
        self._set_content(loaded.text)
        self.path = path
        self.encoding, self.newline = loaded.encoding, loaded.newline
        self.manual_lang = None
        self._preview_from_buffer = False
        self._remember_disk_state()
        self.set_read_only(size >= READ_ONLY_BYTES)
        self.settings["recent_files"] = add_recent(self.settings["recent_files"], path)
        save_settings(self.settings)
        self.rebuild_recent_menu()
        self._after_load()
        if loaded.mixed_newlines:
            self.statusbar.set_format(tr("Achtung: gemischte Zeilenenden – gespeichert wird {newline}",
                                         newline=self.newline))
        if size >= READ_ONLY_BYTES:
            self.statusbar.set_format(
                tr("Große Datei: nur lesend geöffnet (Ansicht → Schreibschutz)"))
        return True

    def _set_content(self, content: str):
        was_ro = self.read_only
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.text.edit_reset()           # Rückgängig-Liste leeren
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        if was_ro:
            self.text.configure(state="disabled")

    def _after_load(self):
        self.set_dirty(False)
        self.update_language()
        self.schedule_all()
        self.schedule_highlight(0)  # sichtbaren Bereich sofort färben
        self.update_title()

    def reload_with_encoding(self, key: str):
        """„Neu laden als …“: wenn die automatische Erkennung falsch lag."""
        if self.path and self.confirm_discard():
            self.open_path(self.path, ask=False, encoding=key)

    def set_save_encoding(self, key: str):
        if key != self.encoding:
            self.encoding = key
            self.set_dirty(True)
            self.update_status()

    def set_newline(self, key: str):
        if key != self.newline:
            self.newline = key
            self.set_dirty(True)
            self.update_status()

    # ----------------------------------------------------------- Speichern
    def save_file(self) -> bool:
        if not self.path:
            return self.save_file_as()
        return self._write_to(self.path)

    def save_file_as(self) -> bool:
        initial = Path(self.path).name if self.path else tr("neu.txt")
        path = filedialog.asksaveasfilename(title=tr("Speichern unter"), filetypes=filetypes(),
                                            initialfile=initial, defaultextension=".txt")
        if not path:
            return False
        return self._write_to(path)

    def _write_to(self, path: str) -> bool:
        content = self.text.get("1.0", "end-1c")
        try:
            data = file_io.encode_text(content, self.encoding, self.newline)
        except UnicodeEncodeError:
            line, col, ch = file_io.first_unencodable(content, self.encoding)
            label = tr(file_io.ENCODINGS[self.encoding][2])
            if not messagebox.askyesno(
                    tr("Zeichen passt nicht zur Kodierung"),
                    tr("Das Zeichen „{ch}“ (Zeile {line}, Spalte {col}) kann in {label} "
                       "nicht gespeichert werden.\n\nStattdessen als UTF-8 speichern?",
                       ch=ch, line=line, col=col, label=label)):
                return False
            self.encoding = "utf-8"
            data = file_io.encode_text(content, self.encoding, self.newline)
        try:
            file_io.safe_write(path, data, backup=self.settings["make_backup"])
        except Exception as e:  # OSError, PermissionError, volle Platte …
            messagebox.showerror(tr("Fehler beim Speichern"),
                                 tr("Die Datei wurde NICHT gespeichert:\n{err}\n\n"
                                    "Die bisherige Datei ist unverändert.", err=e))
            return False
        if path != self.path:
            self.path = path
            self.settings["recent_files"] = add_recent(self.settings["recent_files"], path)
            save_settings(self.settings)
            self.rebuild_recent_menu()
            if not self.manual_lang:
                self.update_language()
        self._remember_disk_state()
        self.set_dirty(False)
        self.preview_after_save()   # Browser-Vorschau neu laden (preview_actions.py)
        if hasattr(self, "on_document_saved_v33"):
            self.on_document_saved_v33()
        return True

    def confirm_discard(self) -> bool:
        """True = weitermachen (gespeichert oder verworfen), False = abbrechen."""
        if not self.dirty:
            return True
        name = Path(self.path).name if self.path else tr("Neuer Text")
        answer = messagebox.askyesnocancel(
            tr("Änderungen speichern?"),
            tr("„{name}“ wurde geändert. Jetzt speichern?", name=name))
        if answer is None:
            return False
        return self.save_file() if answer else True

    # -------------------------------------------------- Drag & Drop, Platte
    def open_dropped(self, paths):
        """Hereingezogene Datei(en): die erste Datei öffnen – mit Rückfrage!"""
        for p in paths:
            if p and Path(p).is_file():
                self.open_path(p, ask=True)
                return

    def _remember_disk_state(self):
        try:
            st = os.stat(self.path)
            self._disk_stamp = (st.st_mtime_ns, st.st_size)
        except (OSError, TypeError):
            self._disk_stamp = None

    def check_disk_change(self, event=None):
        """Beim Zurückkehren ins Fenster: wurde die Datei von außen geändert?"""
        if not self.settings.get("file_watch_enabled", True):
            return
        if not self.path or getattr(self, "_disk_stamp", None) is None or self._asking_disk:
            return
        try:
            st = os.stat(self.path)
            stamp = (st.st_mtime_ns, st.st_size)
        except OSError:
            return  # gelöscht/umbenannt: beim Speichern wird sie neu angelegt
        if stamp == self._disk_stamp:
            return
        self._asking_disk = True
        try:
            hint = tr("\n\nACHTUNG: Deine ungespeicherten Änderungen gehen dabei verloren.") \
                if self.dirty else ""
            if messagebox.askyesno(tr("Datei geändert"),
                                   tr("„{name}“ wurde außerhalb von FederCode geändert. "
                                      "Neu laden?", name=Path(self.path).name) + hint):
                self.open_path(self.path, ask=False)
            else:
                self._disk_stamp = stamp  # nicht erneut fragen
        finally:
            self._asking_disk = False
