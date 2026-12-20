# -*- coding: utf-8 -*-
"""
help_v36_de.py – Hilfe-Abschnitte für alle Neuerungen in FederCode 3.6.0 (Deutsch).

Zweck:     Erweitert help_de.py um die 3.6.0-Kapitel (Sitzungs-Wiederherstellung standardmäßig
           aus, eigener Reiter „Fenstergrößen“ mit automatischem Merken, Performance-Optimierung
           für große HTML- und Code-Dateien).
Schnittstelle:
    HELP_V36_DE – Liste von (id, titel, text), eingebunden von help_de.py.
"""

HELP_V36_DE = [
    ("v36_windows_perf", "Fenstergrößen, Start-Sitzung & Performance (3.6.0)", """• Sitzungs-Wiederherstellung standardmäßig AUS:
  FederCode startet jetzt sauber mit einem leeren Tab, statt automatisch die letzte Sitzung
  zu öffnen. Unter Einstellungen → Allgemein („Letzte Sitzung beim Start wiederherstellen“)
  lässt sich die Wiederherstellung jederzeit wieder einschalten. Ist sie deaktiviert, werden
  beim Beenden keine alten Dateipfade gespeichert.
• Neuer Reiter „Fenstergrößen“ (Einstellungen → Fenstergrößen):
  Lege Breite und Höhe (in Pixel) für Einstellungen (1100×760), Hilfe & Änderungsprotokoll
  (1440×960), Befehlspalette (960×680), KI-Chat (1000×740) und KI-Ergebnis (920×680) frei fest.
  Mit „Geänderte Dialoggrößen beim Schließen automatisch merken“ bleiben manuell aufgezogene
  Fenster dauerhaft in federcode_settings.json erhalten (max. 90 % Bildschirmgröße, zentriert).
• Performance für große HTML- & Code-Dateien (z. B. 156 KB+):
  – Viewport-Syntax-Highlighting greift schon ab ~35 KB (sichtbarer Bereich ± 120 Zeilen).
  – Langzeilen-Schutz begrenzt das Lexing ultra-langer/minifizierter Zeilen (> 4.000 Zeichen),
    sodass umliegende Zeilen blitzschnell gefärbt werden ohne Einfrieren.
  – Adaptives Debouncing, Wortzahl-Cache pro Dokumentversion sowie Viewport-Link- und
    gezielte Klammer-/Tag-Prüfung halten Tippen und Scrollen flüssig."""),
]
