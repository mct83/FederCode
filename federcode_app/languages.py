# -*- coding: utf-8 -*-
"""
languages.py – Regel-Tabellen für die Syntax-Hervorhebung (nur Daten).

Aufbau einer Sprache in LANGUAGES:
    "schlüssel": {
        "label": Anzeigename im Dropdown,
        "exts": Dateiendungen (klein, mit Punkt),
        "rules": [(tag, regex) oder (tag, regex, unter_sprache), ...],
        "line_comment": z. B. "#"   (für Strg+/)   – optional
        "block_comment": ("<!--", "-->")             – optional
        "header_line": True  -> erste Zeile als Kopfzeile färben (CSV)
    }
Regeln: Die Reihenfolge ist wichtig! highlight.py baut daraus EINEN Regex
und geht den Text von links nach rechts durch. An jeder Stelle gewinnt die
ERSTE Regel, die passt. Darum stehen Kommentare und Strings vorne – so wird
z. B. "http://x" nie als //-Kommentar gefärbt und ein "if" im String nicht
als Schlüsselwort. Mit unter_sprache wird der Treffer nochmals mit den
Regeln einer anderen Sprache gefärbt (z. B. <script> in HTML -> JavaScript).
Tag None = Text wird „verbraucht“, aber nicht gefärbt.
Erlaubte Tags: siehe themes.SYN_TAGS. Keine benannten Gruppen (?P<..>) verwenden!

Schnittstelle: LANGUAGES, LANG_ORDER (Reihenfolge im Dropdown), STRING_TAGS
(Tags, in denen brackets.py Klammern ignoriert). Erkennung: langdetect.py.
"""


from .keywords import (BAT_KW, C_KW, CS_KW, JAVA_KW, JS_BUILTIN, JS_KW, PHP_KW,
                       PS_KW, PS_OP, PY_BUILTIN, PY_KW, SH_BUILTIN, SH_KW, SQL_FUNC,
                       SQL_KW, kw)

NUM = r"(?<![\w.])(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?![\w.])"
STR_D = r'"(?:[^"\\\n]|\\.)*"'
STR_S = r"'(?:[^'\\\n]|\\.)*'"
C_LINE = r"//[^\n]*"
C_BLOCK = r"/\*[\s\S]*?(?:\*/|\Z)"

STRING_TAGS = frozenset(("syn_string", "syn_comment", "syn_code"))

C_LIKE_TAIL = [("syn_number", NUM)]

LANGUAGES = {
    "plain": {"label": "Keine Färbung", "exts": (), "rules": []},
    "json": {
        "label": "JSON", "exts": (".json", ".jsonc", ".geojson", ".webmanifest"),
        "line_comment": "//",
        "rules": [("syn_comment", C_LINE), ("syn_comment", C_BLOCK),
                  ("syn_key", r'"(?:[^"\\\n]|\\.)*"(?=\s*:)'),
                  ("syn_string", r'"(?:[^"\\\n]|\\.)*"'),
                  ("syn_keyword", kw("true", "false", "null")),
                  ("syn_number", r"-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b")],
    },
    "markdown": {
        "label": "Markdown", "exts": (".md", ".markdown", ".mdown", ".mkd"),
        "block_comment": ("<!--", "-->"),
        "rules": [("syn_code", r"^[ \t]*```[^\n]*\n[\s\S]*?(?:^[ \t]*```[ \t]*$|\Z)"),
                  ("syn_code", r"^[ \t]*~~~[^\n]*\n[\s\S]*?(?:^[ \t]*~~~[ \t]*$|\Z)"),
                  ("syn_comment", r"<!--[\s\S]*?(?:-->|\Z)"),
                  ("syn_heading", r"^#{1,6}[ \t][^\n]*|^#{1,6}$"),
                  ("syn_quote", r"^[ \t]*>[^\n]*"),
                  ("syn_delim", r"^[ \t]*(?:-{3,}|\*{3,}|_{3,})[ \t]*$"),
                  ("syn_keyword", r"^[ \t]*(?:[-*+]|\d+[.)])(?=[ \t])(?:[ \t]+\[[ xX]\])?"),
                  ("syn_code", r"`[^`\n]+`"),
                  ("syn_link", r"!?\[[^\]\n]*\]\([^)\n]*\)|<https?://[^>\s]+>|https?://[^\s)>\]]+"),
                  ("syn_bold", r"\*\*[^*\n]+\*\*|__[^_\n]+__"),
                  ("syn_italic", r"\*[^*\s][^*\n]*\*|(?<!\w)_[^_\n]+_(?!\w)|~~[^~\n]+~~"),
                  ("syn_delim", r"\|")],
    },
    "html_tag": {   # nur intern: Inneres eines <tags ...>
        "label": None, "exts": (),
        "rules": [("syn_tag", r"</?[A-Za-z][\w:.-]*|/?>"),
                  ("syn_string", r'"[^"]*"|\'[^\']*\''),
                  ("syn_attr", r"[^\s=<>/\"']+")],
    },
    "html": {
        "label": "HTML", "exts": (".html", ".htm", ".xhtml", ".vue"),
        "block_comment": ("<!--", "-->"),
        "rules": [("syn_comment", r"<!--[\s\S]*?(?:-->|\Z)"),
                  ("syn_keyword", r"<![A-Za-z][^>]*>"),
                  ("syn_code", r"<!\[CDATA\[[\s\S]*?(?:\]\]>|\Z)"),
                  (None, r"<script\b[^>]*>[\s\S]*?(?:</script\s*>|\Z)", "html_script"),
                  (None, r"<style\b[^>]*>[\s\S]*?(?:</style\s*>|\Z)", "html_style"),
                  (None, r"</?[A-Za-z][^<>]*>", "html_tag"),
                  ("syn_builtin", r"&#?\w+;")],
    },
    "html_script": {"label": None, "exts": (), "rules": []},  # wird unten befüllt
    "html_style": {"label": None, "exts": (), "rules": []},
    "xml": {
        "label": "XML / SVG", "exts": (".xml", ".svg", ".xsd", ".xsl", ".xaml", ".csproj",
                                        ".vcxproj", ".props", ".config", ".plist", ".wxs",
                                        ".resx", ".kml", ".gpx", ".rss", ".atom"),
        "block_comment": ("<!--", "-->"),
        "rules": [("syn_comment", r"<!--[\s\S]*?(?:-->|\Z)"),
                  ("syn_keyword", r"<\?[\s\S]*?(?:\?>|\Z)|<![A-Za-z][^>]*>"),
                  ("syn_code", r"<!\[CDATA\[[\s\S]*?(?:\]\]>|\Z)"),
                  (None, r"</?[A-Za-z_][^<>]*>", "html_tag"),
                  ("syn_builtin", r"&#?\w+;")],
    },
    "css": {
        "label": "CSS", "exts": (".css", ".scss", ".less"),
        "block_comment": ("/*", "*/"),
        "rules": [("syn_comment", C_BLOCK), ("syn_string", STR_D), ("syn_string", STR_S),
                  ("syn_keyword", r"@[\w-]+|!important"),
                  ("syn_key", r"(?<![\w-])[\w-]+(?=\s*:[^{};]*[;}])"),
                  ("syn_number", r"#[0-9a-fA-F]{3,8}\b"),
                  ("syn_number", r"(?<![\w.#-])-?\d+(?:\.\d+)?(?:px|em|rem|%|vh|vw|pt|s|ms|deg|fr|ch)?"),
                  ("syn_builtin", r"[.#][A-Za-z_][\w-]*|::?[\w-]+")],
    },
    "javascript": {
        "label": "JavaScript / TS", "exts": (".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx"),
        "line_comment": "//", "block_comment": ("/*", "*/"),
        "rules": [("syn_comment", C_LINE), ("syn_comment", C_BLOCK),
                  ("syn_string", r"`(?:[^`\\]|\\.)*`"), ("syn_string", STR_D),
                  ("syn_string", STR_S), ("syn_keyword", JS_KW),
                  ("syn_builtin", JS_BUILTIN)] + C_LIKE_TAIL,
    },
    "python": {
        "label": "Python", "exts": (".py", ".pyw", ".pyi"),
        "line_comment": "#",
        "rules": [("syn_comment", r"#[^\n]*"),
                  ("syn_string", r"(?i:[rbuf]{0,2})(?:\"\"\"[\s\S]*?(?:\"\"\"|\Z)|'''[\s\S]*?(?:'''|\Z))"),
                  ("syn_string", r"(?i:[rbuf]{0,2})(?:" + STR_D + "|" + STR_S + ")"),
                  ("syn_builtin", r"^[ \t]*@[\w.]+"), ("syn_keyword", PY_KW),
                  ("syn_builtin", PY_BUILTIN)] + C_LIKE_TAIL,
    },
    "c": {
        "label": "C / C++", "exts": (".c", ".h", ".cpp", ".cc", ".cxx", ".hpp", ".hh",
                                      ".ino"),
        "line_comment": "//", "block_comment": ("/*", "*/"),
        "rules": [("syn_comment", C_LINE), ("syn_comment", C_BLOCK),
                  ("syn_string", r'R"\((?:[\s\S]*?)\)"'), ("syn_string", STR_D),
                  ("syn_string", STR_S),
                  ("syn_section", r"^[ \t]*#[ \t]*\w+(?:[ \t]*<[^>\n]*>)?"),
                  ("syn_keyword", C_KW)] + C_LIKE_TAIL,
    },
    "csharp": {
        "label": "C#", "exts": (".cs", ".csx"),
        "line_comment": "//", "block_comment": ("/*", "*/"),
        "rules": [("syn_comment", C_LINE), ("syn_comment", C_BLOCK),
                  ("syn_string", r'\$?@"(?:[^"]|"")*"'), ("syn_string", r'\$?' + STR_D),
                  ("syn_string", STR_S), ("syn_section", r"^[ \t]*#[ \t]*\w+[^\n]*"),
                  ("syn_keyword", CS_KW)] + C_LIKE_TAIL,
    },
    "java": {
        "label": "Java", "exts": (".java", ".kt", ".kts", ".gradle"),
        "line_comment": "//", "block_comment": ("/*", "*/"),
        "rules": [("syn_comment", C_LINE), ("syn_comment", C_BLOCK),
                  ("syn_string", r'"""[\s\S]*?(?:"""|\Z)'), ("syn_string", STR_D),
                  ("syn_string", STR_S), ("syn_builtin", r"@\w+"),
                  ("syn_keyword", JAVA_KW)] + C_LIKE_TAIL,
    },
    "php_code": {
        "label": None, "exts": (),
        "rules": [("syn_tag", r"<\?(?:php|=)?|\?>"), ("syn_comment", C_LINE),
                  ("syn_comment", r"#[^\n]*"), ("syn_comment", C_BLOCK),
                  ("syn_string", STR_D), ("syn_string", STR_S),
                  ("syn_var", r"\$\w+"), ("syn_keyword", PHP_KW)] + C_LIKE_TAIL,
    },
    "php": {
        "label": "PHP", "exts": (".php", ".phtml", ".php5", ".php7", ".phps"),
        "line_comment": "//", "block_comment": ("/*", "*/"),
        "rules": [(None, r"<\?(?:php|=)?[\s\S]*?(?:\?>|\Z)", "php_code")],  # + HTML (unten)
    },
    "sql": {
        "label": "SQL", "exts": (".sql", ".ddl", ".dml"),
        "line_comment": "--", "block_comment": ("/*", "*/"),
        "rules": [("syn_comment", r"--[^\n]*"), ("syn_comment", C_BLOCK),
                  ("syn_string", r"'(?:[^']|'')*'"), ("syn_key", r'"[^"\n]*"|`[^`\n]*`|\[[^\]\n]*\]'),
                  ("syn_var", r"[@:]\w+"), ("syn_builtin", SQL_FUNC),
                  ("syn_keyword", SQL_KW)] + C_LIKE_TAIL,
    },
    "yaml": {
        "label": "YAML", "exts": (".yaml", ".yml"),
        "line_comment": "#",
        "rules": [("syn_comment", r"(?<!\S)#[^\n]*"),
                  ("syn_section", r"^(?:---|\.\.\.)[ \t]*$"),
                  ("syn_key", r"^[ \t]*(?:-[ \t]+)?[^\s#:\-'\"][^:#\n]*?(?=:(?:[ \t]|$))"),
                  ("syn_key", r"^[ \t]*(?:-[ \t]+)?(?:\"[^\"\n]*\"|'[^'\n]*')(?=:(?:[ \t]|$))"),
                  ("syn_string", STR_D), ("syn_string", r"'(?:[^'\n]|'')*'"),
                  ("syn_var", r"[&*][\w-]+"), ("syn_builtin", r"!!?[\w/]+"),
                  ("syn_keyword", kw("true", "false", "yes", "no", "on", "off", "null",
                                     nocase=True) + r"|~"),
                  ("syn_delim", r"^[ \t]*-(?=[ \t]|$)|[|>][-+]?$")] + C_LIKE_TAIL,
    },
    "ini": {
        "label": "INI / CFG", "exts": (".ini", ".cfg", ".conf", ".inf", ".properties",
                                        ".editorconfig", ".env", ".desktop"),
        "line_comment": ";",
        "rules": [("syn_comment", r"^[ \t]*[;#][^\n]*"),
                  ("syn_section", r"^[ \t]*\[+[^\]\n]*\]+"),
                  ("syn_key", r"^[ \t]*[^=:\s;#\[][^=:\n]*?(?=[ \t]*[=:])"),
                  ("syn_string", STR_D), ("syn_string", STR_S),
                  ("syn_var", r"%[\w()]+%|\$\{[^}\n]+\}"),
                  ("syn_keyword", kw("true", "false", "yes", "no", "on", "off",
                                     nocase=True))] + C_LIKE_TAIL,
    },
    "powershell": {
        "label": "PowerShell", "exts": (".ps1", ".psm1", ".psd1"),
        "line_comment": "#", "block_comment": ("<#", "#>"),
        "rules": [("syn_comment", r"<#[\s\S]*?(?:#>|\Z)"), ("syn_comment", r"#[^\n]*"),
                  ("syn_string", r'@"[\s\S]*?(?:^"@|\Z)'), ("syn_string", r"@'[\s\S]*?(?:^'@|\Z)"),
                  ("syn_string", r'"(?:[^"`]|`.)*"'), ("syn_string", r"'(?:[^']|'')*'"),
                  ("syn_var", r"\$(?:\{[^}\n]*\}|[\w:?]+)"), ("syn_keyword", PS_OP),
                  ("syn_keyword", PS_KW),
                  ("syn_builtin", r"\b[A-Za-z]+-[A-Za-z]+\b|\[[\w.]+\]")] + C_LIKE_TAIL,
    },
    "batch": {
        "label": "Batch (CMD)", "exts": (".bat", ".cmd"),
        "line_comment": "REM ",
        "rules": [("syn_comment", r"(?i:^[ \t]*@?(?:rem\b|::)[^\n]*)"),
                  ("syn_section", r"^[ \t]*:\w+"),
                  ("syn_string", r'"[^"\n]*"'),
                  ("syn_var", r"%%~?\w|%~[\w$:]*\d|%[\w~:\-=,. ]*%|![\w~:]+!|%\d"),
                  ("syn_keyword", r"^[ \t]*@"), ("syn_keyword", BAT_KW)] + C_LIKE_TAIL,
    },
    "shell": {
        "label": "Shell (sh/bash)", "exts": (".sh", ".bash", ".zsh", ".ksh", ".bashrc",
                                              ".profile"),
        "line_comment": "#",
        "rules": [("syn_comment", r"(?<![\w$#{\\])#[^\n]*"), ("syn_string", r"'[^']*'"),
                  ("syn_string", r'"(?:[^"\\]|\\.)*"'),
                  ("syn_var", r"\$(?:\{[^}\n]*\}|\w+|[@#?$!*\-0-9])"),
                  ("syn_keyword", SH_KW), ("syn_builtin", SH_BUILTIN)] + C_LIKE_TAIL,
    },
    "log": {
        "label": "Log-Datei", "exts": (".log", ".out", ".err"),
        "rules": [("syn_error", r"(?i:^[^\n]*\b(?:error|err|fatal|critical|crit|severe|"
                                r"exception|traceback|failed|failure)\b[^\n]*)"),
                  ("syn_warn", r"(?i:^[^\n]*\b(?:warn|warning)\b[^\n]*)"),
                  ("syn_date", r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?"
                               r"(?:Z|[+-]\d{2}:?\d{2})?|\b\d{2}\.\d{2}\.\d{4}(?: \d{2}:\d{2}(?::\d{2})?)?"),
                  ("syn_info", r"(?i:\b(?:info|notice)\b)"),
                  ("syn_debug", r"(?i:\b(?:debug|trace|verbose)\b)"),
                  ("syn_string", STR_D),
                  ("syn_number", r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b")] + C_LIKE_TAIL,
    },
    "reg": {
        "label": "Registry (.reg)", "exts": (".reg",),
        "line_comment": ";",
        "rules": [("syn_header", r"^(?:Windows Registry Editor[^\n]*|REGEDIT4)"),
                  ("syn_comment", r"^[ \t]*;[^\n]*"),
                  ("syn_section", r"^[ \t]*\[-?[^\]\n]+\]"),
                  ("syn_key", r'^[ \t]*(?:"(?:[^"\\\n]|\\.)*"|@)(?=\s*=)'),
                  ("syn_string", r'"(?:[^"\\\n]|\\.)*"'),
                  ("syn_keyword", r"(?i:\b(?:dword|qword|hex(?:\([0-9a-f]\))?)(?=:))"),
                  ("syn_number", r"\b[0-9a-fA-F]{2,8}\b")],
    },
    "csv": {
        "label": "CSV / TSV", "exts": (".csv", ".tsv", ".tab"), "header_line": True,
        "rules": [("syn_string", r'"(?:[^"]|"")*"'), ("syn_delim", r"[,;\t|]")] + C_LIKE_TAIL,
    },
}

# HTML-Unterbereiche: <script>/<style> mit JS bzw. CSS färben, Tags wie HTML
_SCRIPT_TAG = (None, r"</?script\b[^>]*>", "html_tag")
_STYLE_TAG = (None, r"</?style\b[^>]*>", "html_tag")
LANGUAGES["html_script"]["rules"] = [_SCRIPT_TAG] + LANGUAGES["javascript"]["rules"]
LANGUAGES["html_style"]["rules"] = [_STYLE_TAG] + LANGUAGES["css"]["rules"]
# PHP-Dateien: PHP-Blöcke zuerst, sonst normales HTML
LANGUAGES["php"]["rules"] = LANGUAGES["php"]["rules"] + LANGUAGES["html"]["rules"]
# TOML = INI-Regeln, aber Kommentar mit "#"
LANGUAGES["toml"] = dict(LANGUAGES["ini"], label="TOML", exts=(".toml",), line_comment="#")

# Reihenfolge im Dropdown (interne Hilfs-Sprachen haben label None)
LANG_ORDER = ("plain", "json", "markdown", "html", "xml", "css", "javascript", "python",
              "c", "csharp", "java", "php", "sql", "yaml", "ini", "toml", "powershell",
              "batch", "shell", "log", "reg", "csv")
