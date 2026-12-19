# -*- coding: utf-8 -*-
"""
keywords.py – Schlüsselwort-Listen für languages.py (nur Daten).

Zweck:     Hält languages.py kurz. Jede Konstante ist ein fertiger Regex-Text
           (mit Wortgrenzen), erzeugt mit kw().
Schnittstelle:
    kw(*wörter, nocase=False) -> Regex-Text (mit Anhängsel .words = die Wörter)
    PY_KW, PY_BUILTIN, JS_KW, JS_BUILTIN, C_KW, CS_KW, JAVA_KW, PHP_KW,
    SQL_KW, SQL_FUNC, PS_KW, PS_OP, BAT_KW, SH_KW, SH_BUILTIN
Neue Wörter einfach in die passende Liste schreiben.
"""


class _WordList(str):
    """Regex-Text, der zusätzlich die Wörter als .words-Anhängsel mitliefert.

    Die Auto-Vervollständigung (completion_data.py) liest daraus dieselben Listen,
    die languages.py als Regex färbt – eine Wahrheit, keine doppelte Pflege."""


def kw(*words, nocase=False):
    """Schlüsselwörter mit Wortgrenzen (optional ohne Groß-/Kleinschreibung)."""
    body = r"\b(?:" + "|".join(words) + r")\b"
    rx = _WordList("(?i:" + body + ")") if nocase else _WordList(body)
    rx.words = words
    return rx


PY_KW = kw("and", "as", "assert", "async", "await", "break", "class", "continue", "def",
           "del", "elif", "else", "except", "finally", "for", "from", "global", "if",
           "import", "in", "is", "lambda", "nonlocal", "not", "or", "pass", "raise",
           "return", "try", "while", "with", "yield", "match", "case",
           "None", "True", "False")
PY_BUILTIN = kw("print", "len", "range", "open", "str", "int", "float", "list", "dict",
                "set", "tuple", "bool", "type", "isinstance", "super", "self", "cls",
                "enumerate", "zip", "map", "filter", "sorted", "min", "max", "sum",
                "Exception", "ValueError", "KeyError", "OSError")
JS_KW = kw("async", "await", "break", "case", "catch", "class", "const", "continue",
           "debugger", "default", "delete", "do", "else", "export", "extends", "false",
           "finally", "for", "from", "function", "if", "import", "in", "instanceof",
           "let", "new", "null", "of", "return", "static", "super", "switch", "this",
           "throw", "true", "try", "typeof", "undefined", "var", "void", "while",
           "with", "yield", "interface", "type", "enum", "implements", "private",
           "public", "protected", "readonly", "declare", "namespace", "abstract", "as")
JS_BUILTIN = kw("console", "document", "window", "Math", "JSON", "Promise", "Array",
                "Object", "String", "Number", "Boolean", "Date", "RegExp", "Map", "Set",
                "Error", "fetch", "localStorage", "setTimeout", "setInterval")
C_KW = kw("auto", "break", "case", "char", "const", "continue", "default", "do",
          "double", "else", "enum", "extern", "float", "for", "goto", "if", "inline",
          "int", "long", "register", "return", "short", "signed", "sizeof", "static",
          "struct", "switch", "typedef", "union", "unsigned", "void", "volatile",
          "while", "bool", "class", "namespace", "template", "typename", "public",
          "private", "protected", "virtual", "override", "new", "delete", "this",
          "nullptr", "true", "false", "using", "try", "catch", "throw", "constexpr",
          "friend", "operator", "explicit", "mutable", "noexcept", "final")
CS_KW = kw("abstract", "as", "async", "await", "base", "bool", "break", "byte", "case",
           "catch", "char", "checked", "class", "const", "continue", "decimal",
           "default", "delegate", "do", "double", "else", "enum", "event", "explicit",
           "extern", "false", "finally", "fixed", "float", "for", "foreach", "get",
           "goto", "if", "implicit", "in", "int", "interface", "internal", "is",
           "lock", "long", "namespace", "new", "null", "object", "out", "override",
           "params", "private", "protected", "public", "readonly", "record", "ref",
           "return", "sealed", "set", "short", "sizeof", "static", "string", "struct",
           "switch", "this", "throw", "true", "try", "typeof", "uint", "ulong",
           "using", "var", "virtual", "void", "while", "yield")
JAVA_KW = kw("abstract", "assert", "boolean", "break", "byte", "case", "catch", "char",
             "class", "const", "continue", "default", "do", "double", "else", "enum",
             "extends", "final", "finally", "float", "for", "if", "implements",
             "import", "instanceof", "int", "interface", "long", "native", "new",
             "package", "private", "protected", "public", "return", "short", "static",
             "super", "switch", "synchronized", "this", "throw", "throws",
             "transient", "try", "void", "volatile", "while", "true", "false", "null",
             "var", "record")
PHP_KW = kw("abstract", "and", "array", "as", "break", "case", "catch", "class",
            "clone", "const", "continue", "declare", "default", "do", "echo", "else",
            "elseif", "empty", "endforeach", "endif", "endwhile", "extends", "false",
            "final", "finally", "fn", "for", "foreach", "function", "global", "if",
            "implements", "include", "include_once", "instanceof", "interface",
            "isset", "list", "match", "namespace", "new", "null", "or", "print",
            "private", "protected", "public", "require", "require_once", "return",
            "static", "switch", "throw", "trait", "true", "try", "unset", "use",
            "var", "while", "yield", nocase=True)
SQL_KW = kw("select", "from", "where", "and", "or", "not", "insert", "into", "values",
            "update", "set", "delete", "create", "table", "view", "index", "drop",
            "alter", "add", "column", "primary", "key", "foreign", "references",
            "join", "inner", "left", "right", "outer", "full", "cross", "on", "as",
            "group", "by", "order", "having", "limit", "offset", "distinct", "union",
            "all", "case", "when", "then", "else", "end", "null", "is", "in",
            "between", "like", "exists", "default", "unique", "constraint", "asc",
            "desc", "begin", "commit", "rollback", "transaction", "if", "procedure",
            "function", "returns", "declare", "with", "top", "true", "false",
            "integer", "int", "varchar", "text", "date", "datetime", "boolean",
            "decimal", "float", "char", nocase=True)
SQL_FUNC = kw("count", "sum", "avg", "min", "max", "coalesce", "ifnull", "isnull",
              "concat", "substr", "substring", "lower", "upper", "trim", "length",
              "round", "now", "cast", "convert", "replace", nocase=True)
PS_KW = kw("if", "else", "elseif", "function", "param", "foreach", "for", "while", "do",
           "until", "switch", "return", "try", "catch", "finally", "throw", "begin",
           "process", "end", "break", "continue", "in", "filter", "trap", "exit",
           "class", "using", nocase=True)
PS_OP = r"(?i:-(?:eq|ne|gt|lt|ge|le|like|notlike|match|notmatch|and|or|not|xor|"\
        r"contains|notcontains|in|notin|replace|split|join|is|isnot|as|f)\b)"
BAT_KW = kw("echo", "set", "if", "else", "goto", "call", "exit", "for", "in", "do",
            "not", "exist", "defined", "errorlevel", "setlocal", "endlocal", "pause",
            "cd", "chdir", "pushd", "popd", "shift", "start", "title", "cls", "copy",
            "xcopy", "robocopy", "del", "erase", "move", "mkdir", "md", "rmdir", "rd",
            "ren", "type", "equ", "neq", "lss", "leq", "gtr", "geq", "off", "on",
            "enabledelayedexpansion", nocase=True)
SH_KW = kw("if", "then", "else", "elif", "fi", "for", "while", "until", "do", "done",
           "case", "esac", "in", "function", "return", "local", "export", "readonly",
           "select", "time")
SH_BUILTIN = kw("echo", "printf", "read", "cd", "pwd", "test", "exit", "source",
                "alias", "unset", "shift", "trap", "eval", "exec", "set", "sudo",
                "grep", "sed", "awk", "cat", "ls", "cp", "mv", "rm", "mkdir", "chmod")
