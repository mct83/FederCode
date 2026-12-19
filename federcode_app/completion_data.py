# -*- coding: utf-8 -*-
"""
completion_data.py – Daten für die Code-Vorschläge (AutoVervollständigung, 2.4.0).

Zweck:     Eine Quelle für das, was das Vorschlags-Fenster anbietet: Sprach-Schlüssel-
           wörter und eingebaute Namen (aus keywords.py – dieselben Listen, die
           languages.py zum Färben nutzt), kuratierte „fertige Bausteine“ (Snippets)
           und ein paar HTML-/CSS-Wörter. Hier liegt KEINE Logik – die steht in
           completer.py.
Schnittstelle:
    LANG_WORDS[Sprachschlüssel] -> Tuple von (Wort, Art); Art: "kw" oder "builtin"
    SNIPPETS[Sprachschlüssel]   -> Tuple von (Name, Text); "{|}" markiert die Ziel-
                                   Cursorposition im eingefügten Text
    HTML_TAGS, CSS_PROPS        – Wortlisten für html/xml und css
Benutzt von: completer.py. Datenquelle: keywords.py.
"""

from . import keywords as kw

# Gängige HTML/XML-Tags (für Vorschläge; das Färben kommt aus languages.py)
HTML_TAGS = (
    "a", "abbr", "article", "aside", "audio", "b", "blockquote", "body", "br", "button",
    "canvas", "caption", "cite", "code", "col", "div", "em", "embed", "fieldset", "figure",
    "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "head", "header", "hr", "html",
    "i", "iframe", "img", "input", "label", "legend", "li", "link", "main", "meta", "nav",
    "ol", "option", "p", "pre", "script", "section", "select", "small", "span", "strong",
    "style", "sub", "summary", "table", "tbody", "td", "textarea", "tfoot", "th", "thead",
    "title", "tr", "ul", "video",
)

# Gängige CSS-Eigenschaften
CSS_PROPS = (
    "align-items", "background", "background-color", "border", "border-radius", "bottom",
    "box-shadow", "box-sizing", "clear", "color", "cursor", "display", "flex", "float",
    "font", "font-family", "font-size", "font-style", "font-weight", "gap", "grid",
    "height", "justify-content", "left", "letter-spacing", "line-height", "list-style",
    "margin", "max-height", "max-width", "min-height", "min-width", "opacity", "outline",
    "overflow", "padding", "position", "resize", "right", "text-align", "text-decoration",
    "text-transform", "top", "transform", "transition", "user-select", "vertical-align",
    "visibility", "white-space", "width", "word-break", "z-index",
)

# PowerShell-Vergleichsoperatoren (PS_OP in keywords.py ist ein Regex, keine Wortliste)
PS_OPS = ("-eq", "-ne", "-gt", "-ge", "-lt", "-le", "-like", "-notlike", "-match",
          "-notmatch", "-and", "-or", "-not", "-contains")


def _entries(regex, kind):
    """(Wort, Art)-Tuple aus einer kw()-Regex-Liste (keywords.py ._Words.words)."""
    return tuple((word, kind) for word in regex.words)


LANG_WORDS = {
    "python": _entries(kw.PY_KW, "kw") + _entries(kw.PY_BUILTIN, "builtin"),
    "javascript": _entries(kw.JS_KW, "kw") + _entries(kw.JS_BUILTIN, "builtin"),
    "c": _entries(kw.C_KW, "kw"),
    "csharp": _entries(kw.CS_KW, "kw"),
    "java": _entries(kw.JAVA_KW, "kw"),
    "php": _entries(kw.PHP_KW, "kw"),
    "sql": _entries(kw.SQL_KW, "kw") + _entries(kw.SQL_FUNC, "builtin"),
    "powershell": _entries(kw.PS_KW, "kw") + tuple((op, "builtin") for op in PS_OPS),
    "batch": _entries(kw.BAT_KW, "kw"),
    "shell": _entries(kw.SH_KW, "kw") + _entries(kw.SH_BUILTIN, "builtin"),
    "json": (("true", "kw"), ("false", "kw"), ("null", "kw")),
    "html": tuple((tag, "kw") for tag in HTML_TAGS),
    "xml": tuple((tag, "kw") for tag in HTML_TAGS),
    "css": tuple((prop, "kw") for prop in CSS_PROPS),
}

# „Fertige Bausteine“: kuratiert, damit die Liste kurz und alltagstauglich bleibt.
SNIPPETS = {
    "python": (
        ("def", "def {|}name(args):\n    pass"),
        ("for", "for {|}item in items:\n    pass"),
        ("while", "while {|}condition:\n    pass"),
        ("if", "if {|}condition:\n    pass"),
        ("else", "if condition:\n    {|}pass\nelse:\n    pass"),
        ("try", "try:\n    {|}pass\nexcept Exception as exc:\n    raise"),
        ("with", "with open(\"{|}datei.txt\", encoding=\"utf-8\") as f:\n    pass"),
        ("class", "class {|}Name:\n    pass"),
        ("main", "def main():\n    {|}pass\n\n\nif __name__ == \"__main__\":\n    main()"),
    ),
    "javascript": (
        ("function", "function {|}name(args) {\n    \n}"),
        ("arrow", "const {|}name = (args) => {\n    \n};"),
        ("for", "for (let {|}i = 0; i < n; i++) {\n    \n}"),
        ("if", "if ({|}condition) {\n    \n}"),
        ("class", "class {|}Name {\n    constructor() {\n    }\n}"),
        ("try", "try {\n    {|}\n} catch (err) {\n    console.error(err);\n}"),
        ("fetch", "fetch(\"{|}url\")\n    .then(response => response.json())\n    .then(data => console.log(data));"),
    ),
    "html": (
        ("html5", "<!DOCTYPE html>\n<html lang=\"{|}de\">\n<head>\n    <meta charset=\"utf-8\">\n"
                  "    <title>Titel</title>\n</head>\n<body>\n    \n</body>\n</html>"),
        ("div", "<div{|}>\n    \n</div>"),
        ("a", "<a href=\"{|}#\">Link</a>"),
        ("img", "<img src=\"{|}\" alt=\"\">"),
        ("ul", "<ul>\n    <li>{|}</li>\n</ul>"),
        ("table", "<table>\n    <thead>\n        <tr>\n            <th>{|}</th>\n        </tr>\n    </thead>\n    <tbody>\n    </tbody>\n</table>"),
        ("script", "<script>\n    {|}\n</script>"),
        ("style", "<style>\n    {|}\n</style>"),
    ),
    "css": (
        ("media", "@media screen and (max-width: {|}600px) {\n    \n}"),
        ("keyframes", "@keyframes {|}name {\n    from {\n    }\n    to {\n    }\n}"),
    ),
    "sql": (
        ("select", "SELECT {|}* FROM tabelle;"),
        ("insert", "INSERT INTO tabelle (spalte1, spalte2)\nVALUES ({|}wert1, wert2);"),
        ("createtable", "CREATE TABLE {|}tabelle (\n    id INTEGER PRIMARY KEY,\n    name TEXT\n);"),
    ),
    "c": (
        ("main", "#include <stdio.h>\n\nint main(void) {\n    {|}printf(\"\");\n    return 0;\n}"),
        ("if", "if ({|}condition) {\n    \n}"),
        ("for", "for (int {|}i = 0; i < n; i++) {\n    \n}"),
    ),
    "csharp": (
        ("class", "public class {|}Name\n{\n    public static void Main()\n    {\n        \n    }\n}"),
        ("if", "if ({|}condition)\n{\n    \n}"),
    ),
    "java": (
        ("main", "public static void main(String[] args) {\n    {|}System.out.println(\"\");\n}"),
        ("class", "public class {|}Name {\n    \n}"),
        ("if", "if ({|}condition) {\n    \n}"),
    ),
    "php": (
        ("if", "if ({|}condition) {\n    \n}"),
        ("foreach", "foreach (${|}items as $item) {\n    \n}"),
    ),
    "powershell": (
        ("function", "function {|}Name {\n    param(\n    )\n    \n}"),
        ("if", "if ({|}condition) {\n    \n}"),
        ("foreach", "foreach (${|}item in $items) {\n    \n}"),
    ),
    "batch": (
        ("script", "@echo off\nsetlocal\n{|}\nendlocal"),
        ("for", "for %%{|}i in (*) do (\n    echo %%i\n)"),
    ),
    "shell": (
        ("script", "#!/bin/bash\nset -euo pipefail\n{|}"),
        ("if", "if [[ {|}bedingung ]]; then\n    \nfi"),
    ),
}