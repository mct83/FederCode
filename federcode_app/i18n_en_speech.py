# -*- coding: utf-8 -*-
"""
i18n_en_speech.py – Englisch-Wörterbuch für Rechtschreibprüfung und Diktat (seit 2.3.0).

Teil von i18n_en.py (dort zusammengeführt). Schnittstelle: EN_SPEECH = {deutsch: englisch}
"""

EN_SPEECH = {
    # Rechtschreibprüfung (spell_actions.py, spell_backend.py, menus.py, dialogs.py)
    "Rechtschreibprüfung": "Spell checking",
    "Rechtschreib-Sprache": "Spelling language",
    "Deutsch": "German", "Englisch": "English", "Deutsch + Englisch": "German + English",
    "F7 (Editor)": "F7 (editor)",
    "Rechtschreibprüfung ein/aus (Windows)": "Spell checking on/off (Windows)",
    "Rechtschreibprüfung an.": "Spell checking on.",
    "Rechtschreibprüfung aus.": "Spell checking off.",
    "Rechtschreibprüfung: Selbsttest läuft …": "Spell checking: self-test running …",
    "Rechtschreibprüfung wegen eines Fehlers ausgeschaltet: {err}":
        "Spell checking switched off because of an error: {err}",
    "Rechtschreibprüfung gibt es nur unter Windows.": "Spell checking is only available on Windows.",
    "Rechtschreibprüfung bleibt aus – Selbsttest fehlgeschlagen: {err}":
        "Spell checking stays off – self-test failed: {err}",
    "Rechtschreibprüfung: Sprache nicht installiert ({langs}).":
        "Spell checking: language not installed ({langs}).",
    "Nicht installiert: {langs}": "Not installed: {langs}",
    "„{word}“ zum Wörterbuch hinzufügen": "Add “{word}” to dictionary",
    "Ignorieren (bis zum Beenden)": "Ignore (until exit)",
    "(keine Vorschläge)": "(no suggestions)",
    # Diktat (speech_actions.py, menus.py, dialogs.py)
    "Diktat": "Dictate", "Diktat:": "Dictation:",
    "F9": "F9",
    "Diktat starten / beenden (Windows)": "Start / stop dictation (Windows)",
    "Diktat starten / beenden": "Start / stop dictation",
    "Diktat-Methode": "Dictation method",
    "Diktat-Sprache (klassisch)": "Dictation language (classic)",
    "Diktat (macOS) …": "Dictation (macOS) …",
    "Auf dem Mac bitte das Diktat von macOS benutzen: zweimal die Fn-Taste (Globus-Taste) drücken "
    "(Systemeinstellungen → Tastatur → Diktat).":
        "On the Mac please use macOS dictation: press the Fn key (globe key) twice "
        "(System Settings → Keyboard → Dictation).",
    "Windows-Spracheingabe (Win+H)": "Windows voice typing (Win+H)",
    "Klassische Spracherkennung (SAPI)": "Classic speech recognition (SAPI)",
    "System.Speech fehlt (PowerShell/.NET).": "System.Speech is missing (PowerShell/.NET).",
    "Für diese Sprache ist keine Spracherkennung installiert (Windows-Einstellungen → Zeit und "
    "Sprache → Sprache → Sprachpaket mit „Spracherkennung“).":
        "No speech recognizer is installed for this language (Windows Settings → Time & "
        "language → Language → language pack with “Speech recognition”).",
    "Kein Mikrofon gefunden.": "No microphone found.",
    "● Hört zu …": "● Listening …",
    "Diktat startet …": "Dictation starting …",
    "Windows-Spracheingabe geöffnet – jetzt sprechen. Beenden: F9 oder Win+H.":
        "Windows voice typing opened – speak now. Stop: F9 or Win+H.",
    "Win+H konnte nicht gesendet werden. Bitte Win+H selbst drücken oder Methode "
    "„Klassische Spracherkennung“ wählen.":
        "Could not send Win+H. Please press Win+H yourself or choose the method "
        "“Classic speech recognition”.",
    "Diktat gibt es nur unter Windows.": "Dictation is only available on Windows.",
    "Diktat konnte nicht starten: {err}": "Dictation could not start: {err}",
    "Hört zu … (F9 = beenden)": "Listening … (F9 = stop)",
    "Diktat beendet.": "Dictation stopped.",
    "Schreibgeschützt – Diktat nicht möglich.": "Read-only – dictation not possible.",
    "Diktat nicht möglich: {err}": "Dictation not possible: {err}",
}
