# -*- coding: utf-8 -*-
"""
external_tools.py – Konfigurierbare Externe Werkzeuge mit Platzhaltern (3.3.0).

Zweck:     Startet benutzerdefinierte Programme oder Skripte sicher via subprocess.run
           (ohne shell=True, mit Timeout) und ersetzt Platzhalter wie {file}, {dir},
           {filename}, {stem}, {line} und {selection}. Unterstützt die Ausgabemodi
           Fenster (window), Zwischenablage (clipboard), Ersetzen (replace) und
           Einfügen (insert).
Schnittstelle:
    ToolResult(returncode, stdout, stderr, error)
    expand_placeholders(template, ctx) -> str
    build_tool_context(app) -> dict[str, str]
    run_external_tool(tool, ctx, timeout=30) -> ToolResult
    execute_external_tool(app, tool) -> ToolResult
Benutzt von: external_tools_dialog.py, menus_v33.py, v33_wiring.py, tests/test_v33_features.py.
"""

from dataclasses import dataclass
import os
from pathlib import Path
import shlex
import subprocess
import tkinter as tk

from .i18n import N_, tr
from .settings_tabs import style_btn
from .window_utils import style_toplevel

OUTPUT_MODE_LABELS = {
    "window": N_("Ausgabefenster"),
    "clipboard": N_("Zwischenablage"),
    "replace": N_("Markierung / Dokument ersetzen"),
    "insert": N_("Am Cursor einfügen"),
}


@dataclass
class ToolResult:
    returncode: int
    stdout: str = ""
    stderr: str = ""
    error: str = ""


def expand_placeholders(template: str, ctx: dict[str, str]) -> str:
    """Ersetzt bekannte Platzhalter sicher (ohne str.format-Crash bei fremden {})."""
    out = template or ""
    for key in ("file", "dir", "filename", "stem", "line", "selection"):
        out = out.replace("{" + key + "}", str(ctx.get(key, "")))
    return out


def build_tool_context(app) -> dict[str, str]:
    """Sammelt Datei-, Ordner-, Zeilen- und Markierungswerte aus der App."""
    path = app.path or ""
    p = Path(path) if path else None
    try:
        sel = app.text.get("sel.first", "sel.last")
    except tk.TclError:
        sel = ""
    try:
        line = app.text.index("insert").split(".")[0]
    except tk.TclError:
        line = "1"
    return {
        "file": str(p) if p else "",
        "dir": str(p.parent) if p else os.getcwd(),
        "filename": p.name if p else "",
        "stem": p.stem if p else "",
        "line": line,
        "selection": sel,
    }


def _strip_outer_quotes(token: str) -> str:
    """Entfernt unter Windows äußere Anführungszeichen, die shlex(posix=False) stehen lässt."""
    if len(token) >= 2 and token[0] == token[-1] and token[0] in ('"', "'"):
        return token[1:-1]
    return token


def run_external_tool(tool: dict, ctx: dict[str, str], timeout: int = 30) -> ToolResult:
    """Führt ein konfiguriertes Werkzeug per subprocess.run (ohne shell=True) aus."""
    cmd = expand_placeholders(tool.get("command", ""), ctx).strip()
    if not cmd:
        return ToolResult(returncode=-1, error=tr("Kein Befehl angegeben."))
    args_str = expand_placeholders(tool.get("args", ""), ctx).strip()
    argv = [cmd]
    if args_str:
        try:
            parts = shlex.split(args_str, posix=(os.name != "nt"))
            if os.name == "nt":
                parts = [_strip_outer_quotes(p) for p in parts]
            argv.extend(parts)
        except ValueError as exc:
            return ToolResult(returncode=-1, error=str(exc))
    cwd = expand_placeholders(tool.get("cwd", ""), ctx).strip() or None
    if cwd and not os.path.isdir(cwd):
        cwd = None
    try:
        proc = subprocess.run(
            argv,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=max(1, int(timeout)),
            shell=False,
        )
        return ToolResult(returncode=proc.returncode, stdout=proc.stdout or "", stderr=proc.stderr or "")
    except subprocess.TimeoutExpired:
        return ToolResult(returncode=-1, error=tr("Zeitüberschreitung nach {s} s.", s=timeout))
    except OSError as exc:
        return ToolResult(returncode=-1, error=str(exc))


def _show_output_window(app, title: str, res: ToolResult) -> tk.Toplevel:
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(tr("Externes Werkzeug: {name}", name=title))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(True, True)
    win.minsize(520, 340)

    status = tr("Exitcode: {code}", code=res.returncode)
    if res.error:
        status += f"  ·  {res.error}"
    tk.Label(win, text=status, anchor="w", bg=c["panel_bg"], fg=c["panel_fg"], padx=10, pady=6).pack(fill="x")

    box = tk.Text(
        win, bg=c["bg"], fg=c["fg"], relief="flat",
        highlightthickness=1, highlightbackground=c["border"], font=app.editor_font,
    )
    box.pack(fill="both", expand=True, padx=10, pady=(0, 8))
    parts = []
    if res.stdout:
        parts.append(res.stdout)
    if res.stderr:
        parts.append(f"--- STDERR ---\n{res.stderr}")
    if res.error and not parts:
        parts.append(res.error)
    box.insert("1.0", "\n".join(parts) or tr("(keine Ausgabe)"))
    box.configure(state="disabled")

    bar = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=6)
    bar.pack(fill="x")
    b = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b, c)
    b.pack(side="right")
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, width=720, height=480, focus_widget=box)
    return win


def execute_external_tool(app, tool: dict) -> ToolResult:
    """Führt das Werkzeug aus und verarbeitet die Ausgabe nach gewähltem Ausgabemodus."""
    ctx = build_tool_context(app)
    res = run_external_tool(tool, ctx)
    mode = tool.get("output_mode", "window")
    name = tool.get("name", tool.get("command", ""))
    output = res.stdout if res.stdout else res.stderr

    if res.error or mode == "window":
        _show_output_window(app, name, res)
    elif mode == "clipboard":
        app.root.clipboard_clear()
        app.root.clipboard_append(output)
        app.statusbar.show_message(tr("Werkzeug „{name}“: Ausgabe in Zwischenablage kopiert", name=name))
    elif mode == "replace" and not app.read_only:
        app.text.edit_separator()
        try:
            a, b = app.text.index("sel.first"), app.text.index("sel.last")
            app.text.delete(a, b)
            app.text.insert(a, output)
        except tk.TclError:
            app.text.delete("1.0", "end")
            app.text.insert("1.0", output)
        app.text.edit_separator()
        app.statusbar.show_message(tr("Werkzeug „{name}“: Text ersetzt", name=name))
    elif mode == "insert" and not app.read_only:
        app.text.edit_separator()
        app.text.insert("insert", output)
        app.text.edit_separator()
        app.statusbar.show_message(tr("Werkzeug „{name}“: Ausgabe eingefügt", name=name))
    return res
