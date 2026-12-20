# -*- coding: utf-8 -*-
"""
help_v35_de.py – Hilfe-Abschnitte für alle Neuerungen in FederCode 3.5.0 (Deutsch).

Zweck:     Erweitert help_de.py um die 3.5.0-Kapitel (zentrierte & größere Dialoge,
           persistente federcode_settings.json mit eigenem Speicherpfad, Windows-DPAPI-
           Schlüsselverschlüsselung, PC-Umzug-Export/-Import, englischer MCP-System-Prompt
           & wählbare KI-Antwortsprache DE/EN).
Schnittstelle:
    HELP_V35_DE – Liste von (id, titel, text), eingebunden von help_de.py.
"""

HELP_V35_DE = [
    ("v35_ui_storage", "Zentrierte Fenster & Konfigurations-Speicherort (3.5.0)", """• Garantiert zentrierte Dialoge: Das Einstellungsfenster (1100×700), die Befehlspalette
  (900×640, Strg+K) und das Hilfe-Fenster (1440×960, max. 90 % Bildschirmgröße, F1) öffnen
  versteckt vorgebaut und garantiert mittig über dem Hauptfenster – nie mehr oben links.
• Persistente Konfigurationsdatei (federcode_settings.json):
  – Standalone-EXE: wird direkt neben der FederCode-EXE gespeichert (ideal auch für USB).
  – MSI-Installer: wird im Installationsordner gespeichert und bleibt bei Updates (MajorUpgrade)
    automatisch erhalten. Bei schreibgeschützten Ordnern greift ein sauberer AppData-Fallback.
  – Eigener Speicherpfad: Unter Einstellungen → Allgemein → „Speicherort der Konfiguration“
    kannst du jederzeit einen eigenen Ordner wählen oder den Standard wiederherstellen."""),

    ("v35_dpapi_mcp", "DPAPI-Schlüsselschutz, PC-Umzug & KI-Antwortsprache (3.5.0)", """• Windows-DPAPI-Verschlüsselung: Alle gespeicherten KI-API-Keys, der MCP-API-Schlüssel und
  Webhook-Tokens werden unter Windows beim Speichern automatisch per Windows DPAPI
  (crypt32.dll, dpapi:v1:…) verschlüsselt – auf der Festplatte liegt kein Klartext-Key.
  Normale Einstellungs-Exporte (.json) enthalten weiterhin niemals API-Schlüssel oder Tokens.
• API-Schlüssel-Export/-Import für PC-Umzug: Da DPAPI an Benutzer + PC gebunden ist, findest
  du unter Einstellungen → KI & MCP die Schaltflächen „API-Schlüssel exportieren (PC-Umzug) …“
  und „API-Schlüssel importieren (PC-Umzug) …“. Die .fckeys-Datei wird per PBKDF2-HMAC-SHA256
  (200.000 Iterationen) + Encrypt-then-MAC (HMAC-SHA256) passwortgeschützt.
• Englischer MCP- & KI-System-Prompt + wählbare Antwortsprache: Der Standard-System-Prompt
  ist für maximale Modellqualität auf Englisch formuliert. Unter Einstellungen → KI & MCP
  wählst du mit „KI-Antwortsprache“ (Deutsch / Englisch), in welcher Sprache KI und MCP
  antworten (per Umgebungsvariable FEDERCODE_AI_LANG zusätzlich überschreibbar)."""),
]
