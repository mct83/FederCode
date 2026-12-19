# -*- coding: utf-8 -*-
"""
tool_help_dialogs.py – Ausführliche Hilfe-Fenster für Plug-ins & Externe Werkzeuge (3.4.0).

Zweck:     Zeigt direkt aus „Einstellungen → Web & Plugins“ und dem Dialog
           „Externe Werkzeuge verwalten“ gut lesbare, scrollbare Anleitungen mit
           vollständigen Beispielen (DE & EN).
Schnittstelle:
    plugin_help_text(lang) -> str
    external_tools_help_text(lang) -> str
    open_plugin_help(parent, c, app=None) -> tk.Toplevel
    open_external_tools_help(parent, c, app=None) -> tk.Toplevel
Benutzt von: settings_tab_v3.py, external_tools_dialog.py.
"""

import tkinter as tk

from .i18n import get_language, tr
from .plugin_manager import plugins_dir
from .settings_tabs import style_btn
from .window_utils import style_toplevel


def plugin_help_text(lang: str | None = None) -> str:
    """Vollständige Anleitung für eigene Python-Plug-ins (DE/EN)."""
    code = lang or get_language()
    pdir = str(plugins_dir())
    if code == "en":
        return f"""PLUG-INS IN FEDERCODE – QUICK GUIDE
====================================

1. Plug-ins folder:
   {pdir}
   Every .py file in this folder (not starting with '_') is loaded automatically
   when plug-ins are enabled.

2. Minimal plug-in structure:
   Each plug-in defines a register(api) function:

   def register(api):
       def shout():
           txt = api.get_selection() or api.get_text()
           api.replace_selection_or_all(txt.upper())
           api.show_message('Converted to UPPERCASE!')

       api.add_command('Shout (UPPERCASE)', shout)

3. Available API methods:
   - api.add_command(label, callback)      -> adds entry under Tools -> Plug-ins & Ctrl+K
   - api.get_text() / api.set_text(text)   -> read or replace whole document (with Undo)
   - api.get_selection()                   -> currently selected text (or '')
   - api.insert_text(text)                 -> insert at cursor
   - api.replace_selection_or_all(text)    -> replace selection, or whole document
   - api.get_path()                        -> current file path (or None)
   - api.show_message(text)                -> show status bar notification

4. Managing plug-ins:
   - Click 'Create example plug-in' to generate a working template.
   - Click 'Reload plug-ins' after editing a .py file (no restart needed).
   - To disable a single plug-in, rename it to start with '_' (e.g. _mytool.py)
     or uncheck 'Enable plug-ins' in Settings -> Web & Plug-ins.
"""
    return f"""PLUG-INS IN FEDERCODE – KURZANLEITUNG
=====================================

1. Speicherort der Plug-ins:
   {pdir}
   Jede .py-Datei in diesem Ordner (deren Name nicht mit '_' beginnt) wird beim Start
   oder über „Plug-ins neu laden“ automatisch geladen.

2. Aufbau eines Minimal-Plug-ins:
   Jedes Plug-in enthält eine Funktion register(api):

   def register(api):
       def gross_machen():
           txt = api.get_selection() or api.get_text()
           api.replace_selection_or_all(txt.upper())
           api.show_message('In GROSSBUCHSTABEN umgewandelt!')

       api.add_command('Alles GROSS schreiben', gross_machen)

3. Wichtige API-Methoden:
   - api.add_command(name, funktion)       -> Menüeintrag unter Extras -> Plug-ins & Strg+K
   - api.get_text() / api.set_text(text)   -> Dokument lesen / komplett ersetzen (mit Strg+Z)
   - api.get_selection()                   -> aktuell markierter Text (oder '')
   - api.insert_text(text)                 -> Text am Cursor einfügen
   - api.replace_selection_or_all(text)    -> Markierung oder ganzes Dokument ersetzen
   - api.get_path()                        -> aktueller Dateipfad (oder None)
   - api.show_message(text)                -> kurze Meldung in der Statusleiste

4. Tipps zum Verwalten:
   - Mit „Beispiel-Plug-in anlegen“ erhältst du sofort eine lauffähige Vorlage.
   - Nach Änderungen einfach „Plug-ins neu laden“ klicken (kein Neustart nötig).
   - Einzelnes Plug-in deaktivieren: Datei mit '_' beginnen (z. B. _mein_tool.py)
     oder oben „Plug-ins aktivieren“ abwählen.
"""


def external_tools_help_text(lang: str | None = None) -> str:
    """Vollständige Anleitung für Externe Werkzeuge mit Beispielen (DE/EN)."""
    code = lang or get_language()
    if code == "en":
        return """EXTERNAL TOOLS – GUIDE & EXAMPLES
=================================

External tools run any local program or script directly from FederCode
(safely via subprocess without shell=True, with 30 s timeout).

1. Placeholders (usable in Command, Arguments and Working Directory):
   {file}       Full path of the current file
   {dir}        Folder of the current file (or current working directory)
   {filename}   File name with extension (e.g. notes.md)
   {stem}       File name without extension (e.g. notes)
   {line}       Current cursor line number (1-based)
   {selection}  Currently selected text

2. Output modes:
   - Output window:              Shows stdout/stderr & exit code in a dialog
   - Clipboard:                  Copies output to the clipboard
   - Replace selection/document: Replaces selection (or full text) with Undo
   - Insert at cursor:           Inserts output at the current cursor position

3. Practical examples:
   • Run current Python file (Windows):
     Command: py    Args: -3 "{file}"    Mode: Output window
   • Run current Python file (macOS/Linux):
     Command: python3    Args: "{file}"    Mode: Output window
   • Git status in current folder:
     Command: git    Args: status -sb    Working dir: {dir}    Mode: Output window
   • Format Python file with Ruff / Black:
     Command: ruff    Args: format "{file}"    Mode: Output window
   • Convert Markdown to DOCX via Pandoc:
     Command: pandoc    Args: "{file}" -o "{dir}/{stem}.docx"
   • PowerShell quick eval (Windows):
     Command: powershell    Args: -NoProfile -Command "Get-Date"

4. Security & Shortcuts:
   - Quotes around arguments like "{file}" handle spaces cleanly.
   - Optional shortcut (e.g. <Control-Alt-1>) binds the tool globally.
   - All saved tools also appear in Tools -> External Tools and Ctrl+K.
"""
    return """EXTERNE WERKZEUGE – ANLEITUNG & BEISPIELE
=========================================

Mit Externen Werkzeugen startest du beliebige Programme oder Skripte direkt aus
FederCode heraus (sicher per subprocess ohne shell=True und mit 30-s-Timeout).

1. Platzhalter (in Befehl, Argumenten und Arbeitsverzeichnis nutzbar):
   {file}       Vollständiger Pfad der aktuellen Datei
   {dir}        Ordner der aktuellen Datei (sonst aktueller Arbeitsordner)
   {filename}   Dateiname mit Endung (z. B. notizen.md)
   {stem}       Dateiname ohne Endung (z. B. notizen)
   {line}       Aktuelle Zeilennummer des Cursors (ab 1)
   {selection}  Aktuell markierter Text

2. Die 4 Ausgabemodi:
   - Ausgabefenster:                 Zeigt stdout, stderr & Exitcode im Dialog
   - Zwischenablage:                 Kopiert die Ausgabe direkt in die Zwischenablage
   - Markierung / Dokument ersetzen: Ersetzt Auswahl (oder Dokument) mit Strg+Z-Undo
   - Am Cursor einfügen:             Fügt die Ausgabe an der Cursor-Position ein

3. Praxisbeispiele (Windows & macOS):
   • Aktuelle Python-Datei ausführen (Windows):
     Befehl: py    Argumente: -3 "{file}"    Modus: Ausgabefenster
   • Aktuelle Python-Datei ausführen (macOS/Linux):
     Befehl: python3    Argumente: "{file}"    Modus: Ausgabefenster
   • Git-Status im Projektordner prüfen:
     Befehl: git    Argumente: status -sb    Ordner: {dir}    Modus: Ausgabefenster
   • Python-Code mit Ruff oder Black formatieren:
     Befehl: ruff    Argumente: format "{file}"    Modus: Ausgabefenster
   • Markdown per Pandoc in Word umwandeln:
     Befehl: pandoc    Argumente: "{file}" -o "{dir}/{stem}.docx"
   • PowerShell-Einzeiler (Windows):
     Befehl: powershell    Argumente: -NoProfile -Command "Get-Date"

4. Hinweise zu Sicherheit & Kürzeln:
   - Anführungszeichen wie "{file}" schützen Pfade mit Leerzeichen zuverlässig.
   - Ein optionales Tastenkürzel (z. B. <Control-Alt-1>) startet das Werkzeug direkt.
   - Alle Werkzeuge erscheinen unter Extras -> Externe Werkzeuge und in Strg+K.
"""


def _open_doc_dialog(parent, c: dict, title: str, body: str, app=None) -> tk.Toplevel:
    win = tk.Toplevel(parent)
    win.title(title)
    win.configure(bg=c["panel_bg"])
    win.transient(parent)
    win.resizable(True, True)
    win.minsize(580, 420)

    frame = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=10)
    frame.pack(fill="both", expand=True)
    ys = tk.Scrollbar(frame)
    ys.pack(side="right", fill="y")
    box = tk.Text(
        frame, wrap="word", bg=c["bg"], fg=c["fg"],
        selectbackground=c["select_bg"], selectforeground=c["select_fg"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
        padx=10, pady=8, yscrollcommand=ys.set,
    )
    box.insert("1.0", body)
    box.configure(state="disabled")
    box.pack(side="left", fill="both", expand=True)
    ys.configure(command=box.yview)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    b = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b, c)
    b.pack(side="right")
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, width=760, height=560, focus_widget=box)
    return win


def open_plugin_help(parent, c: dict, app=None) -> tk.Toplevel:
    """Öffnet das ausführliche Hilfe-Fenster für Plug-ins."""
    return _open_doc_dialog(parent, c, tr("Plug-in-Hilfe & Anleitung"), plugin_help_text(), app=app)


def open_external_tools_help(parent, c: dict, app=None) -> tk.Toplevel:
    """Öffnet das ausführliche Hilfe-Fenster für Externe Werkzeuge."""
    return _open_doc_dialog(parent, c, tr("Externe Werkzeuge – Hilfe & Beispiele"),
                            external_tools_help_text(), app=app)
