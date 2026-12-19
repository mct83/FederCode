# -*- coding: utf-8 -*-
"""
app.py – Hauptfenster: setzt alle Teile zusammen.

Aufbau des Fensters (von oben nach unten):
    Menüleiste (menus.py) | Suchleiste (findbar.py, nur bei Strg+F)
    Editor (editor_widget.py: Text + Zeilennummern + Scrollbalken)
    Statusleiste (statusbar.py)
Die Funktionen sind auf Mixin-Klassen verteilt (jede in eigener Datei):
    File/Edit/View/Preview/Language/Clipboard/Spell/Speech/Completion/V3Actions
Systeme: Drag & Drop aus dem Explorer nur Windows (dragdrop_win.py); Mac-Menü,
⌘-Kürzel und „Öffnen mit“ über mac_integration.py / platform_keys.py.
Schnittstelle:
    FederCodeApp(root, start_file=None)
    Wichtige Zustände: path, encoding (Schlüssel aus file_io.ENCODINGS),
    newline ("CRLF"/"LF"/"CR"), dirty, read_only, lang, manual_lang, version
"""

import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont

from . import APP_NAME, AUTHOR, VERSION, dialogs, mac_integration, menus, text_stats
from .bookmarks import BOOKMARK_TAG, BookmarkActions
from .dragdrop_win import enable_file_drop
from .edit_actions import EditActions
from .completion_actions import CompletionActions
from .clipboard_actions import ClipboardActions
from .editor_widget import CodeEditor
from .file_actions import FileActions
from .findbar import FindBar
from .format_actions import FormatActions
from .highlight import Highlighter
from .i18n import set_language, tr
from .language_actions import LanguageActions
from .line_frame import LineFrame
from .platform_keys import IS_WIN, pick_font
from .preview_actions import PreviewActions
from .settings import load_settings, save_settings
from .speech_actions import SpeechActions
from .spell_actions import SpellActions
from .statusbar import StatusBar
from .tab_actions import TabActions
from .text_tool_actions import TextToolActions
from .themes import SYN_TAGS, THEMES, get_theme, is_dark_theme
from .v3_wiring import V3Actions
from .view_updates import ViewUpdates


class FederCodeApp(V3Actions, TabActions, FormatActions, BookmarkActions,
                   TextToolActions, FileActions, EditActions, ViewUpdates,
                   PreviewActions, LanguageActions, ClipboardActions,
                   SpellActions, SpeechActions, CompletionActions):
    def __init__(self, root: tk.Tk, start_file: str | None = None):
        self.root = root
        self.settings = load_settings()
        self._ui_lang = set_language(self.settings["language"])
        self._aux_windows = []   # offene Hilfe-/Änderungsfenster (help_window.py)
        self.c = get_theme(self.settings["theme"])
        self.path = None
        self.encoding = "utf-8"
        self.newline = self.settings["default_newline"]
        self.dirty = False
        self.read_only = False
        self.lang = "plain"
        self.manual_lang = None
        self.version = 0
        self._disk_stamp = None
        self._asking_disk = False

        root.minsize(520, 360)
        try:
            root.geometry(self.settings["window_geometry"])
            if self.settings["window_zoomed"]:
                root.state("zoomed")
        except tk.TclError:
            root.geometry("1000x650")
        self._set_icon()

        self.editor = CodeEditor(root, on_change=self._on_text_change,
                                 on_view=self._on_view_change, on_zoom=self.zoom)
        self.text = self.editor.text
        self._init_bookmarks()    # Lesezeichen-Verwaltung (bookmarks.py)
        self._init_completion()   # Vorschlags-Fenster + Bindungen (completion_actions.py)
        self.highlighter = Highlighter(self.text, self.editor.astral_units)
        self.line_frame = LineFrame(self.text)
        self._init_tabs()         # Tab-Leiste + Dokument-Zustände (tab_actions.py)
        self._init_v3()
        self.statusbar = StatusBar(root, self)
        self.findbar = FindBar(root, self)
        self.statusbar.pack(side="bottom", fill="x")
        self.editor.pack(side="top", fill="both", expand=True)
        self.apply_tab_bar_visibility()
        menus.build_menus(self)
        menus.bind_shortcuts(self)
        self.bind_clipboard()
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<<Selection>>", lambda e: self._debounce("status", 80, self.update_status))

        self.apply_all_settings(save=False)
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        root.bind("<FocusIn>", lambda e: e.widget is root and root.after(50, self.check_disk_change))
        if IS_WIN:
            enable_file_drop(root, self.open_dropped)
        else:
            mac_integration.install_handlers(self)   # Mac: Dock/Finder „Öffnen mit“
        self.update_title()
        if start_file and Path(start_file).is_file():
            self.open_path(start_file, ask=False)
        elif not self.restore_session_tabs():
            self.set_dirty(False)   # leerer Start = nichts zu speichern
            self.update_language()
        self.schedule_all()
        self._start_v3_services()
        self.text.focus_set()

    def _set_icon(self):
        """icon.ico neben dem Programm (bzw. in der EXE) als Fenstersymbol."""
        import sys
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        ico = base / "icon.ico"
        try:
            if ico.is_file() and sys.platform == "win32":
                self.root.iconbitmap(default=str(ico))
        except tk.TclError:
            pass

    # ---------------------------------------------------------- Zustand
    def _on_modified(self, event=None):
        # NICHT edit_modified(False) aufrufen! (Fehler in 1.4.1: dadurch wurde der
        # Geändert-Zustand sofort wieder gelöscht und nie nachgefragt.)
        self.dirty = bool(self.text.edit_modified())
        self.update_title()
        self._debounce("status", 80, self.update_status)

    def set_dirty(self, dirty: bool):
        self.text.edit_modified(dirty)
        self.dirty = dirty
        self.update_title()
        self.update_status()
        self.refresh_tab_bar()

    def update_title(self):
        name = Path(self.path).name if self.path else tr("Neu")
        self.root.title(f"{'*' if self.dirty else ''}{name} - {APP_NAME} {VERSION} by {AUTHOR}")
        self.vars["encoding"].set(self.encoding)
        self.vars["newline"].set(self.newline)
        self.refresh_tab_bar()

    def set_read_only(self, on: bool):
        self.read_only = bool(on)
        self.vars["read_only"].set(self.read_only)
        self.text.configure(state="disabled" if self.read_only else "normal")
        self.update_status()

    # ------------------------------------------------------ Einstellungen
    def apply_font(self):
        s = self.settings
        # Schrift fehlt (z. B. Consolas auf dem Mac)? -> passende des Systems
        # (Mac: SF Mono/Menlo), sonst Tk-Standard-Festbreitenschrift
        family = pick_font(s["font_family"], tkfont.families(self.root))
        if family is None:
            family = tkfont.nametofont("TkFixedFont", root=self.root).actual("family")
        self.editor_font = tkfont.Font(family=family, size=int(s["font_size"]))
        self.editor.set_font(self.editor_font)
        self.comp_popup.set_font(self.editor_font)
        self.editor.set_tab_width(s["tab_width"])
        save_settings(s)

    def apply_theme(self):
        c = self.c = get_theme(self.settings["theme"])
        self.root.configure(bg=c["bg"])
        self.editor.apply_theme(c)
        self.comp_popup.apply_theme(c, self.editor_font)
        for tag in SYN_TAGS:
            self.text.tag_configure(tag, foreground=c[tag])
        self.text.tag_configure("syn_link", underline=True)
        self.text.tag_configure("found", background=c["found_bg"])
        self.text.tag_configure("trailing_ws", background=c["trailing_ws"])
        self.text.tag_configure("match", background=c["match_bg"], foreground=c["match_fg"])
        self.text.tag_configure("bad_bracket", background=c["bad_bracket_bg"],
                                foreground=c["bad_bracket_fg"])
        self.text.tag_configure(BOOKMARK_TAG, background=c["bookmark_bg"])
        self.apply_active_line_style()
        self.text.tag_raise(BOOKMARK_TAG, "active_line")
        for tag in ("found", "match", "bad_bracket", "sel"):
            self.text.tag_raise(tag)
        self.findbar.apply_theme(c)
        self.statusbar.apply_theme(c)
        self.tab_bar.apply_theme(c)
        self._apply_v3_theme()
        self.preview_theme_changed()

    def apply_all_settings(self, save=True):
        s = self.settings
        for key in ("wrap", "line_numbers", "highlight_active_line", "syntax_highlight",
                    "show_trailing_ws"):
            self.vars[key].set(s[key])
        self.vars["theme"].set(s["theme"])
        self.vars["dark"].set(is_dark_theme(s["theme"]))
        self.vars["preview_live"].set(s["preview_live_unsaved"])
        self.vars["show_tabs"].set(s["show_tabs"])
        self.vars["markdown_preview"].set(s["markdown_preview_enabled"])
        self.statusbar.var_border.set(s["active_line_border"])
        self.statusbar.var_completions.set(s["completions"])
        self.apply_tab_bar_visibility()
        if self.language_changed():
            self.apply_language()
        self.apply_font()
        self.apply_theme()
        self.editor.set_wrap(s["wrap"])
        self.editor.show_line_numbers(s["line_numbers"])
        self.update_active_line()
        self.highlighter.invalidate()
        self.schedule_highlight(0)
        self.apply_spell_settings()
        self._apply_v3_settings()
        if save:
            save_settings(s)

    def toggle_setting(self, key):
        self.settings[key] = bool(self.vars[key].get())
        self.apply_all_settings()

    def toggle_dark_mode(self):
        self.settings["theme"] = "dark" if self.vars["dark"].get() else "light"
        self.apply_all_settings()

    def set_theme(self, name: str):
        if name in THEMES or name == "system":
            self.settings["theme"] = name
            self.apply_all_settings()

    def show_text_stats(self):
        return text_stats.show_text_stats(self)

    def toggle_active_border(self):
        self.settings["active_line_border"] = bool(self.statusbar.var_border.get())
        self.apply_active_line_style()
        save_settings(self.settings)

    def on_language_choice(self, key):
        """Dropdown in der Statusleiste: None = automatisch."""
        self.manual_lang = key
        self.update_language()

    def popup_encoding_menu(self, event):
        self.encoding_menu.tk_popup(event.x_root, event.y_root)

    def popup_spell_menu(self, event):
        self.spell_menu.tk_popup(event.x_root, event.y_root)

    def popup_newline_menu(self, event):
        self.newline_menu.tk_popup(event.x_root, event.y_root)

    def clear_recent(self):
        self.settings["recent_files"] = []
        save_settings(self.settings)
        self.rebuild_recent_menu()

    def rebuild_recent_menu(self):
        menus.rebuild_recent(self)

    def open_settings(self, initial_tab: int = 0):
        return dialogs.open_settings(self, initial_tab=initial_tab)

    def show_shortcuts(self):
        dialogs.show_shortcuts(self)

    def show_about(self):
        dialogs.show_about(self)

    def on_close(self):
        if not self.confirm_discard_all():
            return
        self.save_session_tabs()
        zoomed = self.root.state() == "zoomed"
        self.settings["window_zoomed"] = zoomed
        if not zoomed:
            self.settings["window_geometry"] = self.root.geometry()
        save_settings(self.settings)
        self._shutdown_v3()
        self.stop_preview()   # Vorschau-Server sauber beenden
        self.stop_dictation()
        self.disable_spell(save=False)
        self.cancel_pending()
        self.root.destroy()

    def cancel_pending(self):
        """Noch geplante after()-Aufrufe abbrechen (sauberes Beenden)."""
        for job in self.root.tk.splitlist(self.root.tk.call("after", "info")):
            self.root.tk.call("after", "cancel", job)
