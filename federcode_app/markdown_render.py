# -*- coding: utf-8 -*-
"""
markdown_render.py – Reiner stdlib-Markdown-zu-HTML-Konverter (2.5.0).

Zweck:     Wandelt Markdown XSS-sicher in sauberes HTML5 um (Überschriften, Absätze,
           Fett/Kursiv/Durchgestrichen, Inline-Code, Fenced-Codeblöcke, Links, Bilder,
           geordnete/ungeordnete/Aufgaben-Listen, Blockzitate, Trennlinien, Tabellen)
           und liefert ein modernes Dark-/Light-HTML-Template für den Vorschau-Server.
Schnittstelle:
    render_markdown(md_text) -> str                   HTML-Fragment (Body-Inhalt)
    render_markdown_page(md_text, title, dark=True)   vollständige HTML5-Seite
Benutzt von: preview_server.py.
"""

import html
import re

_HEADING_RX = re.compile(r"^(#{1,6})\s+(.*)$")
_HR_RX = re.compile(r"^\s*(?:---+|\*\*\*+|___+)\s*$")
_FENCE_RX = re.compile(r"^```([A-Za-z0-9_+-]*)\s*$")
_UL_RX = re.compile(r"^\s*[-*+]\s+(.*)$")
_TASK_RX = re.compile(r"^\[([ xX])\]\s+(.*)$")
_OL_RX = re.compile(r"^\s*\d+\.\s+(.*)$")
_TABLE_SEP_RX = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
_SAFE_URL_RX = re.compile(r"^(?:https?://|mailto:|#|/|(?![a-zA-Z][a-zA-Z0-9+.-]*:))")


def _safe_url(url: str) -> str:
    clean = url.strip()
    if _SAFE_URL_RX.match(clean):
        return html.escape(clean, quote=True)
    return "#"


def _inline(text: str) -> str:
    """Inline-Formatierung auf rohem Text (XSS-sicher über html.escape)."""
    codes: list[str] = []

    def _hold_code(m):
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _hold_code, text)
    s = html.escape(s)
    # Bilder und Links (URLs werden gegen javascript: u. ä. geprüft)
    s = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        lambda m: f'<img src="{_safe_url(html.unescape(m.group(2)))}" alt="{m.group(1)}">',
        s,
    )
    s = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{_safe_url(html.unescape(m.group(2)))}">{m.group(1)}</a>',
        s,
    )
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", s)
    s = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"<em>\1</em>", s)
    for idx, snippet in enumerate(codes):
        s = s.replace(f"\x00CODE{idx}\x00", snippet)
    return s


def _split_cells(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def render_markdown(md_text: str) -> str:
    """Markdown in sicheres HTML-Fragment umwandeln."""
    lines = md_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    i, n = 0, len(lines)

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        # Fenced Codeblock
        fm = _FENCE_RX.match(line)
        if fm:
            lang = html.escape(fm.group(1))
            code_lines = []
            i += 1
            while i < n and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            cls = f' class="lang-{lang}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Überschrift
        hm = _HEADING_RX.match(line)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{_inline(hm.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        # Horizontale Linie
        if _HR_RX.match(line):
            out.append("<hr>")
            i += 1
            continue

        # Blockzitat
        if line.lstrip().startswith(">"):
            q_lines = []
            while i < n and lines[i].lstrip().startswith(">"):
                q_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{render_markdown(chr(10).join(q_lines))}</blockquote>")
            continue

        # Tabelle
        if "|" in line and i + 1 < n and _TABLE_SEP_RX.match(lines[i + 1]):
            headers = _split_cells(line)
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(_split_cells(lines[i]))
                i += 1
            th = "".join(f"<th>{_inline(h)}</th>" for h in headers)
            trs = "".join(
                "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>")
            continue

        # Ungeordnete Liste / Aufgabenliste
        if _UL_RX.match(line):
            items = []
            while i < n:
                um = _UL_RX.match(lines[i])
                if not um:
                    break
                item = um.group(1)
                tm = _TASK_RX.match(item)
                if tm:
                    chk = " checked" if tm.group(1).lower() == "x" else ""
                    items.append(
                        f'<li class="task"><input type="checkbox" disabled{chk}> '
                        f"{_inline(tm.group(2))}</li>"
                    )
                else:
                    items.append(f"<li>{_inline(item)}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Geordnete Liste
        if _OL_RX.match(line):
            items = []
            while i < n:
                om = _OL_RX.match(lines[i])
                if not om:
                    break
                items.append(f"<li>{_inline(om.group(1))}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Absatz
        para = []
        while (i < n and lines[i].strip() and not _FENCE_RX.match(lines[i])
               and not _HEADING_RX.match(lines[i]) and not _HR_RX.match(lines[i])
               and not lines[i].lstrip().startswith(">")
               and not _UL_RX.match(lines[i]) and not _OL_RX.match(lines[i])):
            if "|" in lines[i] and i + 1 < n and _TABLE_SEP_RX.match(lines[i + 1]):
                break
            para.append(lines[i])
            i += 1
        out.append("<p>" + "<br>\n".join(_inline(p) for p in para) + "</p>")

    return "\n".join(out)


def render_markdown_page(md_text: str, title: str = "Markdown", dark: bool = True) -> str:
    """Vollständige, responsive HTML5-Seite für die Browser-Vorschau."""
    bg = "#1e1e1e" if dark else "#ffffff"
    fg = "#d4d4d4" if dark else "#1f1f1f"
    muted = "#9aa0a6" if dark else "#5f6368"
    code_bg = "#2a2d2e" if dark else "#f4f4f6"
    border = "#3c3c3c" if dark else "#d8dce0"
    link = "#4ea1ff" if dark else "#0969da"
    body = render_markdown(md_text)
    safe_title = html.escape(title)
    return (
        "<!DOCTYPE html>\n<html lang=\"de\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{safe_title}</title>\n"
        "<style>\n"
        f"body{{margin:0;padding:2rem 1.25rem;background:{bg};color:{fg};"
        "font:16px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;}\n"
        "main{max-width:860px;margin:0 auto;}\n"
        f"h1,h2,h3{{border-bottom:1px solid {border};padding-bottom:.25em;}}\n"
        f"a{{color:{link};}} img{{max-width:100%;height:auto;}}\n"
        f"code{{background:{code_bg};padding:.15em .35em;border-radius:4px;"
        "font-family:Consolas,Menlo,monospace;font-size:.92em;}\n"
        f"pre{{background:{code_bg};padding:1em;border-radius:6px;overflow-x:auto;}}\n"
        "pre code{background:none;padding:0;}\n"
        f"blockquote{{margin:1em 0;padding:.2em 1em;border-left:4px solid {link};color:{muted};}}\n"
        f"table{{border-collapse:collapse;width:100%;margin:1em 0;}}\n"
        f"th,td{{border:1px solid {border};padding:.45em .75em;text-align:left;}}\n"
        f"th{{background:{code_bg};}} hr{{border:0;border-top:1px solid {border};margin:1.5em 0;}}\n"
        "li.task{list-style:none;margin-left:-1.2em;}\n"
        "</style>\n</head>\n<body>\n<main>\n"
        f"{body}\n</main>\n</body>\n</html>\n"
    )
