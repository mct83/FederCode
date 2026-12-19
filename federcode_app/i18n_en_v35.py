# -*- coding: utf-8 -*-
"""
i18n_en_v35.py – Englische Übersetzungen für FederCode 3.5.0.

Zweck:     Ergänzt i18n_en.py um alle neuen UI-Texte und Meldungen aus 3.5.0
           (Konfigurations-Speicherort, Windows-DPAPI, PC-Umzug API-Key-Export/-Import,
           wählbare KI-Antwortsprache DE/EN).
Schnittstelle:
    EN_V35 – dict[str, str], zusammengeführt in i18n_en.py.
"""

EN_V35 = {
    # Konfigurations-Speicherort
    "Speicherort der Konfiguration:": "Configuration storage location:",
    "Ordner wählen …": "Choose folder …",
    "Standard wiederherstellen": "Restore default",
    "Ordner für Konfigurationsdatei wählen": "Choose folder for configuration file",
    "Aktiv: {path}": "Active: {path}",
    "Standard: {path}": "Default: {path}",
    # KI-Antwortsprache & MCP-API-Key
    "KI-Antwortsprache:": "AI response language:",
    "Deutsch": "German",
    "Englisch": "English",
    "MCP-API-Schlüssel (DPAPI):": "MCP API key (DPAPI):",
    # API-Schlüssel PC-Umzug
    "API-Schlüssel exportieren (PC-Umzug) …": "Export API keys (PC migration) …",
    "API-Schlüssel importieren (PC-Umzug) …": "Import API keys (PC migration) …",
    "API-Schlüssel exportieren": "Export API keys",
    "API-Schlüssel importieren": "Import API keys",
    "API-Schlüssel exportieren (PC-Umzug)": "Export API keys (PC migration)",
    "API-Schlüssel importieren (PC-Umzug)": "Import API keys (PC migration)",
    "FederCode-Schlüsseldatei": "FederCode key file",
    "Passwort (mind. 4 Zeichen):": "Password (at least 4 characters):",
    "Passwort bestätigen:": "Confirm password:",
    "Bitte ein Passwort mit mindestens 4 Zeichen angeben.": "Please enter a password with at least 4 characters.",
    "Die beiden Passwörter stimmen nicht überein.": "The two passwords do not match.",
    "Es sind keine API-Schlüssel zum Exportieren vorhanden.": "There are no API keys available to export.",
    "{n} API-Schlüssel verschlüsselt exportiert.": "{n} API key(s) exported encrypted.",
    "{n} API-Schlüssel wurden verschlüsselt gespeichert.": "{n} API key(s) were saved encrypted.",
    "{n} API-Schlüssel importiert & lokal verschlüsselt gespeichert.": "{n} API key(s) imported & saved locally encrypted.",
    "{n} API-Schlüssel wurden importiert und lokal geschützt gespeichert.": "{n} API key(s) were imported and saved locally protected.",
    "Ungültige Schlüssel-Datei (unbekanntes Format).": "Invalid key file (unknown format).",
    "Nicht unterstützte Version der Schlüssel-Datei.": "Unsupported key file version.",
    "Bitte das Passwort für die Schlüssel-Datei eingeben.": "Please enter the password for the key file.",
    "Beschädigte Schlüssel-Datei.": "Corrupted key file.",
    "Falsches Passwort oder manipulierte Schlüssel-Datei.": "Wrong password or tampered key file.",
    "Entschlüsselte Schlüssel-Daten sind ungültig.": "Decrypted key data is invalid.",
    "Schlüssel-Datei konnte nicht gelesen werden: {err}": "Could not read key file: {err}",
    "Ungültige JSON-Struktur in der Schlüssel-Datei.": "Invalid JSON structure in key file.",
}
