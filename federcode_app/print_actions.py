# -*- coding: utf-8 -*-
"""
print_actions.py – Druckansicht im Browser (Strg+P) & PDF-Export-Dialog (3.2.0).

Zweck:     Erzeugt eine druckoptimierte HTML5-Ansicht (@media print, optional gerendertes
           Markdown oder Quelltext mit Zeilennummern) zum Öffnen im bevorzugten Browser
           (inkl. nativem System-Druckdialog) sowie den „Als PDF exportieren …“-Dialog
           auf Basis von pdf_export.py.
Schnittstelle:
    is_markdown_document(path, language="") -> bool
    build_print_html(text, title="Unbenannt", *, is_markdown=False, line_numbers=False,
                     lang="de", auto_print=True, date_str=None) -> str
    suggest_pdf_name(current_path, fallback_title="Unbenannt") -> str
    open_file_in_browser(file_path, preferred="system", custom_path="") -> bool
    print_document(app, opener=None) -> str | None
    export_pdf_dialog(app, target_path=None) -> str | None
Benutzt von: v3_wiring.py, menus_v3.py, command_palette.py.
"""

from datetime import datetime
import html
import os
from pathlib import Path
import subprocess
import tempfile
from tkinter import filedialog, messagebox
import webbrowser

from .i18n import tr
from .links import resolve_browser_command
from .markdown_render import render_markdown
from .pdf_export import export_text_to_pdf

_MD_EXTENSIONS = {".md", ".markdown", ".mdown", ".mkd"}

_PRINT_CSS = """\
@page { size: A4; margin: 16mm 14mm; }
* { box-sizing: border-box; }
body {
  margin: 0; padding: 20px 28px; background: #ffffff; color: #16181d;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
  line-height: 1.5; font-size: 10.5pt;
}
.toolbar {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 14px; margin-bottom: 18px; border-radius: 8px;
  background: #f3f5f8; border: 1px solid #d9dfe8;
}
.toolbar button {
  padding: 7px 14px; border-radius: 6px; border: 1px solid #2b6cb0;
  background: #2b6cb0; color: #ffffff; font-size: 10pt; cursor: pointer;
}
.toolbar button:hover { background: #1e4e8c; }
.doc-header {
  display: flex; justify-content: space-between; align-items: baseline;
  border-bottom: 1px solid #cfd6e0; padding-bottom: 6px; margin-bottom: 16px;
}
.doc-title { font-size: 13pt; font-weight: 700; word-break: break-word; }
.doc-meta { font-size: 8.5pt; color: #555e6d; white-space: nowrap; margin-left: 12px; }
pre.code-body {
  margin: 0; white-space: pre-wrap; word-wrap: break-word;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 9.2pt; line-height: 1.42; color: #111318;
}
.ln {
  display: inline-block; min-width: 3.4em; padding-right: 0.8em; margin-right: 0.8em;
  text-align: right; color: #6e7785; border-right: 1px solid #dde2ea;
  user-select: none;
}
.md-body h1, .md-body h2, .md-body h3 { margin-top: 1.1em; margin-bottom: 0.4em; }
.md-body pre {
  background: #f6f8fa; border: 1px solid #dfe4ec; border-radius: 6px;
  padding: 10px 12px; overflow-x: auto; font-size: 9pt;
}
.md-body code { font-family: Consolas, "Courier New", monospace; font-size: 9.2pt; }
.md-body table { border-collapse: collapse; width: 100%; margin: 10px 0; }
.md-body th, .md-body td { border: 1px solid #cfd6e0; padding: 5px 8px; text-align: left; }
.md-body blockquote {
  margin: 10px 0; padding: 4px 12px; border-left: 3px solid #9aa5b4; color: #4a5568;
}
@media print {
  body { padding: 0; }
  .no-print { display: none !important; }
  pre.code-body, .md-body pre { page-break-inside: auto; }
}
"""


def is_markdown_document(path: str | None, language: str = "") -> bool:
    """Erkennt, ob das aktuelle Dokument als Markdown gerendert gedruckt werden soll."""
    if (language or "").strip().lower() == "markdown":
        return True
    if path and Path(path).suffix.lower() in _MD_EXTENSIONS:
        return True
    return False


def _render_plaintext_html(text: str, line_numbers: bool) -> str:
    normalized = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    if not line_numbers:
        return f'<pre class="code-body">{html.escape(normalized)}</pre>'
    lines = normalized.split("\n")
    width = max(3, len(str(len(lines))))
    rendered = [
        f'<span class="ln">{idx:>{width}}</span>{html.escape(line)}'
        for idx, line in enumerate(lines, 1)
    ]
    return '<pre class="code-body">' + "\n".join(rendered) + "</pre>"


def build_print_html(
    text: str,
    title: str = "Unbenannt",
    *,
    is_markdown: bool = False,
    line_numbers: bool = False,
    lang: str = "de",
    auto_print: bool = True,
    date_str: str | None = None,
) -> str:
    """Erzeugt eine vollständige, XSS-sichere HTML5-Druckansicht mit @media print."""
    safe_title = html.escape((title or "Unbenannt").strip() or "Unbenannt")
    date_label = html.escape(date_str or datetime.now().strftime("%Y-%m-%d %H:%M"))
    btn_label = "Print / Save as PDF" if lang == "en" else "Drucken / Als PDF speichern"
    hint_label = "FederCode Print Preview" if lang == "en" else "FederCode Druckansicht"
    if is_markdown:
        body_html = f'<article class="md-body">{render_markdown(text or "")}</article>'
    else:
        body_html = _render_plaintext_html(text or "", line_numbers)

    script = (
        '<script>window.addEventListener("load", function(){'
        ' setTimeout(function(){ window.print(); }, 180); });</script>'
        if auto_print else ""
    )
    return (
        f'<!DOCTYPE html>\n<html lang="{html.escape(lang or "de")}">\n<head>\n'
        f'<meta charset="utf-8">\n<title>{safe_title} – FederCode</title>\n'
        f'<style>\n{_PRINT_CSS}</style>\n</head>\n<body>\n'
        f'<div class="toolbar no-print">'
        f'<span>{html.escape(hint_label)}</span>'
        f'<button type="button" onclick="window.print()">{html.escape(btn_label)}</button>'
        f'</div>\n'
        f'<header class="doc-header">'
        f'<span class="doc-title">{safe_title}</span>'
        f'<span class="doc-meta">{date_label}</span>'
        f'</header>\n'
        f'{body_html}\n{script}\n</body>\n</html>\n'
    )


def suggest_pdf_name(current_path: str | None, fallback_title: str = "Unbenannt") -> str:
    """Leitet einen sauberen Standard-Dateinamen (<name>.pdf) ab."""
    if current_path:
        stem = Path(current_path).stem or "dokument"
        return f"{stem}.pdf"
    clean = "".join(
        ch if (ch.isalnum() or ch in ("-", "_", " ")) else "_"
        for ch in (fallback_title or "Unbenannt").strip()
    ).strip(" _")
    return f"{clean or 'dokument'}.pdf"


def open_file_in_browser(file_path: str | Path, preferred: str = "system", custom_path: str = "") -> bool:
    """Öffnet eine lokale HTML-Datei im bevorzugten Browser (Fallback: System-Standard)."""
    uri = Path(file_path).resolve().as_uri()
    cmd = resolve_browser_command(preferred, custom_path)
    if cmd:
        try:
            subprocess.Popen(cmd + [uri])
            return True
        except OSError:
            pass
    try:
        return bool(webbrowser.open(uri))
    except Exception:
        return False


def _current_doc_meta(app) -> tuple[str, str, str, bool, str]:
    text = app.text.get("1.0", "end-1c")
    path = getattr(app, "current_path", None)
    title = os.path.basename(path) if path else tr("Unbenannt")
    language = getattr(app, "language", "") or ""
    line_numbers = bool(app.settings.get("line_numbers", True))
    lang = app.settings.get("ui_language", "de")
    return text, title, language, line_numbers, lang


def print_document(app, opener=None) -> str | None:
    """Erzeugt eine temporäre HTML-Druckansicht und öffnet sie im Browser."""
    text, title, language, line_numbers, lang = _current_doc_meta(app)
    path = getattr(app, "current_path", None)
    html_doc = build_print_html(
        text, title=title,
        is_markdown=is_markdown_document(path, language),
        line_numbers=line_numbers, lang=lang, auto_print=True,
    )
    old_tmp = getattr(app, "_last_print_html", None)
    if old_tmp and os.path.exists(old_tmp):
        try:
            os.remove(old_tmp)
        except OSError:
            pass
    try:
        fd, tmp_path = tempfile.mkstemp(prefix="federcode_print_", suffix=".html")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(html_doc)
    except OSError as exc:
        messagebox.showerror(
            tr("Drucken"),
            tr("Druckansicht konnte nicht erstellt werden:\n{err}", err=str(exc)),
            parent=app.root,
        )
        return None
    app._last_print_html = tmp_path

    if opener is not None:
        ok = bool(opener(tmp_path))
    else:
        ok = open_file_in_browser(
            tmp_path,
            preferred=app.settings.get("preferred_browser", "system"),
            custom_path=app.settings.get("custom_browser_path", ""),
        )
    if ok:
        app.statusbar.show_message(tr("Druckansicht im Browser geöffnet."))
    else:
        app.statusbar.show_message(tr("Browser für die Druckansicht konnte nicht gestartet werden."))
    return tmp_path


def export_pdf_dialog(app, target_path: str | None = None) -> str | None:
    """Exportiert das aktuelle Dokument direkt als PDF-1.4-Datei."""
    text, title, _language, line_numbers, lang = _current_doc_meta(app)
    current_path = getattr(app, "current_path", None)
    out_path = target_path
    if not out_path:
        initialdir = os.path.dirname(current_path) if current_path else None
        out_path = filedialog.asksaveasfilename(
            parent=app.root,
            title=tr("Als PDF exportieren …"),
            defaultextension=".pdf",
            initialfile=suggest_pdf_name(current_path, title),
            initialdir=initialdir,
            filetypes=[(tr("PDF-Dokument"), "*.pdf"), (tr("Alle Dateien"), "*.*")],
        )
    if not out_path:
        return None
    if not str(out_path).lower().endswith(".pdf"):
        out_path = f"{out_path}.pdf"
    try:
        saved = export_text_to_pdf(
            text, out_path, title=title, line_numbers=line_numbers, lang=lang,
        )
    except OSError as exc:
        messagebox.showerror(
            tr("Als PDF exportieren …"),
            tr("PDF konnte nicht gespeichert werden:\n{err}", err=str(exc)),
            parent=app.root,
        )
        return None
    app.statusbar.show_message(tr("PDF gespeichert: {name}", name=os.path.basename(saved)))
    return saved
