# -*- coding: utf-8 -*-
"""Hilfsfunktion für test_i18n.py: alle tr("…")- und N_("…")-Texte im Programm einsammeln."""
import ast
import glob
import os

PKG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "federcode_app")


def collect_texts() -> dict:
    """{deutscher Text: "datei.py:zeile"} für jeden Aufruf tr("…") bzw. N_("…") mit Textliteral."""
    found = {}
    for path in sorted(glob.glob(os.path.join(PKG, "*.py"))):
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), path)
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("tr", "N_") and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)):
                found.setdefault(node.args[0].value, f"{os.path.basename(path)}:{node.lineno}")
    return found
