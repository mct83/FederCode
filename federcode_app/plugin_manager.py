# -*- coding: utf-8 -*-
"""
plugin_manager.py – Leichtgewichtiges Plug-in-System mit Fehlerfang (3.0.0).

Zweck:     Lädt optionale Python-Plug-ins aus dem Benutzer-Ordner plugins/
           (z. B. %APPDATA%\\FederCode\\plugins\\), kapselt Laden und Ausführen
           sauber in try/except und respektiert Schreibschutz + 1-Schritt-Undo.
Schnittstelle:
    plugins_dir() -> Path
    PluginEntry                     – (name, desc, path, func, error)
    discover_plugins(directory=None) -> list[PluginEntry]
    run_plugin_entry(app, entry) -> bool
    create_example_plugin(directory=None) -> Path
Benutzt von: v3_wiring.py, menus_v3.py, settings_tab_v3.py, command_palette.py.
"""

import importlib.util
from dataclasses import dataclass
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from . import APP_NAME
from .i18n import tr
from .platform_keys import config_dir

EXAMPLE_PLUGIN_CODE = r'''# -*- coding: utf-8 -*-
"""
Beispiel-Plug-in für FederCode 3.0.0: Dreht jedes Wort in der Auswahl (oder im Text) um.

Schnittstelle für eigene Plug-ins:
    PLUGIN_NAME = "Anzeigename im Menü Extras -> Plugins"
    PLUGIN_DESC = "Kurze Beschreibung (optional)"
    def run(text: str, selection: str, ctx: dict) -> str | None:
        # Gibt neuen Text zurück (ersetzt Auswahl bzw. Dokument) oder None.
"""

PLUGIN_NAME = "Wörter umdrehen (Beispiel)"
PLUGIN_DESC = "Dreht die Buchstaben jedes Wortes in der Auswahl oder im Dokument um."


def run(text: str, selection: str, ctx: dict) -> str | None:
    target = selection if selection else text
    lines = []
    for line in target.splitlines():
        lines.append(" ".join(word[::-1] for word in line.split(" ")))
    return "\n".join(lines)
'''


@dataclass
class PluginEntry:
    name: str
    desc: str
    path: Path
    func: object | None = None
    error: str = ""


def plugins_dir() -> Path:
    """Standard-Plug-in-Ordner im Benutzerprofil."""
    return config_dir() / APP_NAME / "plugins"


def _load_single_plugin(py_file: Path) -> PluginEntry:
    mod_name = f"federcode_user_plugin_{py_file.stem}_{abs(hash(str(py_file))) % 100000}"
    try:
        spec = importlib.util.spec_from_file_location(mod_name, str(py_file))
        if spec is None or spec.loader is None:
            return PluginEntry(py_file.stem, "", py_file, None, "Modul-Spec konnte nicht geladen werden.")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        run_fn = getattr(mod, "run", None)
        if not callable(run_fn):
            return PluginEntry(py_file.stem, "", py_file, None, "Funktion run(text, selection, ctx) fehlt.")
        name = str(getattr(mod, "PLUGIN_NAME", py_file.stem)).strip() or py_file.stem
        desc = str(getattr(mod, "PLUGIN_DESC", "")).strip()
        return PluginEntry(name, desc, py_file, run_fn, "")
    except Exception as exc:
        return PluginEntry(py_file.stem, "", py_file, None, f"{type(exc).__name__}: {exc}")


def discover_plugins(directory: Path | str | None = None) -> list[PluginEntry]:
    """Liest alle .py-Dateien (außer _*.py) aus dem Plug-in-Ordner mit Fehlerfang."""
    root = Path(directory) if directory is not None else plugins_dir()
    if not root.is_dir():
        return []
    entries = []
    for py_file in sorted(root.glob("*.py")):
        if py_file.name.startswith("_"):
            continue
        entries.append(_load_single_plugin(py_file))
    return entries


def create_example_plugin(directory: Path | str | None = None) -> Path:
    """Legt den Plug-in-Ordner und das Beispiel-Plug-in word_reverse.py an."""
    root = Path(directory) if directory is not None else plugins_dir()
    root.mkdir(parents=True, exist_ok=True)
    target = root / "word_reverse.py"
    if not target.exists():
        target.write_text(EXAMPLE_PLUGIN_CODE, encoding="utf-8")
    return target


def run_plugin_entry(app, entry: PluginEntry) -> bool:
    """Führt ein Plug-in gekapselt aus; wendet Text-Rückgabe als 1 Undo-Schritt an."""
    if not app.settings.get("plugins_enabled", True):
        app.statusbar.show_message(tr("Plug-ins sind in den Einstellungen deaktiviert."))
        return False
    if entry.error or not callable(entry.func):
        messagebox.showerror(
            tr("Plug-in-Fehler"),
            tr("Plug-in „{name}“ konnte nicht geladen werden:\n{err}",
               name=entry.name, err=entry.error or "unbekannt"),
            parent=app.root,
        )
        return False

    full_text = app.text.get("1.0", "end-1c")
    try:
        selection = app.text.get("sel.first", "sel.last")
    except tk.TclError:
        selection = ""
    ctx = {
        "path": app.path,
        "lang": app.lang,
        "read_only": app.read_only,
        "encoding": app.encoding,
    }
    try:
        result = entry.func(full_text, selection, ctx)
    except Exception as exc:
        msg = f"{type(exc).__name__}: {exc}"
        app.statusbar.show_message(tr("Plug-in-Fehler ({name}): {err}", name=entry.name, err=msg))
        messagebox.showerror(
            tr("Plug-in-Fehler"),
            tr("Plug-in „{name}“ hat einen Fehler ausgelöst:\n{err}", name=entry.name, err=msg),
            parent=app.root,
        )
        return False

    if result is None:
        app.statusbar.show_message(tr("Plug-in „{name}“ ausgeführt.", name=entry.name))
        return True
    if not isinstance(result, str):
        messagebox.showwarning(
            tr("Plug-in-Fehler"),
            tr("Plug-in „{name}“ muss Text (str) oder None zurückgeben.", name=entry.name),
            parent=app.root,
        )
        return False
    if app.read_only:
        app.statusbar.show_message(tr("Schreibgeschützt – Änderung durch Plug-in nicht möglich."))
        return False

    with app.editor.undo_block():
        if selection and app.text.tag_ranges("sel"):
            app.text.mark_set("insert", "sel.first")
            app.text.delete("sel.first", "sel.last")
            app.text.insert("insert", result)
        else:
            app.text.delete("1.0", "end")
            app.text.insert("1.0", result)
    app.statusbar.show_message(tr("Plug-in „{name}“ angewendet.", name=entry.name))
    return True
