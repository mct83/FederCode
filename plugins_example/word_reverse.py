# -*- coding: utf-8 -*-
"""
word_reverse.py – Beispiel-Plug-in für FederCode 3.0.0.

Zweck:     Zeigt den minimalen Aufbau eines eigenen FederCode-Plug-ins.
           Zum Ausprobieren in den Plug-in-Ordner kopieren (Einstellungen → Web & Plugins).
Schnittstelle:
    PLUGIN_NAME, PLUGIN_DESC, run(text, selection, ctx) -> str | None
"""

PLUGIN_NAME = "Wörter umdrehen (Beispiel)"
PLUGIN_DESC = "Dreht die Buchstaben jedes Wortes in der Auswahl oder im Dokument um."


def run(text: str, selection: str, ctx: dict) -> str | None:
    target = selection if selection else text
    lines = [" ".join(word[::-1] for word in line.split(" ")) for line in target.splitlines()]
    return "\n".join(lines)
