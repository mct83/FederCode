# -*- coding: utf-8 -*-
"""
i18n_en_v34.py – Englische Übersetzungen für alle neuen 3.4.0-Texte.

Zweck:     Lagert die 3.4.0-Übersetzungen (KI-Chat, Tab-Modus, Code-Folding-Pfeile,
           Windows-System-Design, Online-Suche, Plug-in- & Werkzeug-Hilfe) sauber aus.
Schnittstelle:
    EN_V34 – dict[str, str], zusammengeführt in i18n_en.py.
"""

EN_V34 = {
    # Windows-System-Design & Titelleiste
    "Windows-System (Auto)": "Windows System (Auto)",
    "Windows-Titelleiste an Design anpassen": "Match Windows titlebar to theme",
    # Tab-Modus & Code-Folding-Pfeile
    "Tab-Modus aktivieren": "Enable tab mode",
    "Tab-Modus aktivieren (Strg+N / Strg+O öffnen neue Tabs)": "Enable tab mode (Ctrl+N / Ctrl+O open new tabs)",
    "Code-Folding-Pfeile (▾/▸) im Zeilenrand anzeigen": "Show code-folding arrows (▾/▸) in gutter",
    # KI-Chat & Immer im Vordergrund
    "KI-Chat öffnen …": "Open AI Chat …",
    "KI-Chat ({prov})": "AI Chat ({prov})",
    "KI-Chat": "AI Chat",
    "KI-Assistent: KI-Chat öffnen": "AI Assistant: Open AI Chat",
    "Aktuellen Editor-Text als Kontext mitgeben": "Include current editor text as context",
    "Neuer Chat": "New chat",
    "Du:": "You:",
    "Es liegt noch keine KI-Antwort vor.": "No AI response yet.",
    "Gesamten Text ersetzen": "Replace all text",
    "Markierung ersetzen": "Replace selection",
    "Als Diff vergleichen": "Compare as diff",
    "KI-Antwort hat den gesamten Editor-Text ersetzt.": "AI response replaced the entire editor text.",
    "KI-Antwort hat die Markierung ersetzt.": "AI response replaced the selection.",
    "KI-Antwort am Cursor eingefügt.": "AI response inserted at cursor.",
    "Im Hauptfenster ist kein Text markiert.": "No text is selected in the main editor.",
    "Aktuelles Dokument": "Current document",
    "KI-Vorschlag": "AI Suggestion",
    "Senden": "Send",
    "Immer im Vordergrund": "Always on top",
    "Tipp: Strg+Enter zum Senden": "Tip: Ctrl+Enter to send",
    "Chat geleert.": "Chat cleared.",
    "Antwort erhalten.": "Response received.",
    "Im KI-Chat weiterführen": "Continue in AI Chat",
    "Keine Nachricht zum Senden vorhanden.": "No message to send.",
    # Onlinesuche
    "Onlinesuche": "Online search",
    "Onlinesuche ({engine})": "Online search ({engine})",
    "Online-Suchmaschine:": "Online search engine:",
    "Such-URL-Vorlage ({query}):": "Search URL template ({query}):",
    "Google (google.com)": "Google (google.com)",
    "DuckDuckGo (duckduckgo.com)": "DuckDuckGo (duckduckgo.com)",
    "Bing (bing.com)": "Bing (bing.com)",
    "Ecosia (ecosia.org)": "Ecosia (ecosia.org)",
    "Startpage (startpage.com)": "Startpage (startpage.com)",
    "Benutzerdefiniert": "Custom",
    "Bitte zuerst Text markieren oder Cursor auf ein Wort setzen.": "Please select text or place the cursor on a word first.",
    "Onlinesuche gestartet: {q}": "Online search started: {q}",
    "Browser konnte nicht geöffnet werden.": "Could not open browser.",
    # Plug-in- & Externe-Werkzeuge-Hilfe
    "Plug-in-Hilfe & Anleitung": "Plug-in Help & Guide",
    "Plug-ins sind eigene .py-Dateien mit register(api) im Benutzerordner.": "Plug-ins are custom .py files defining register(api) in the user folder.",
    "Externe Werkzeuge – Hilfe & Beispiele": "External Tools – Help & Examples",
    "Hilfe & Beispiele": "Help & Examples",
    "Platzhalter: {file}, {dir}, {filename}, {stem}, {line}, {selection}\nTipp: Ohne shell=True (30 s Timeout). Klicke auf „Hilfe & Beispiele“ für fertige Befehle.":
        "Placeholders: {file}, {dir}, {filename}, {stem}, {line}, {selection}\nTip: Runs without shell=True (30 s timeout). Click “Help & Examples” for ready-to-use commands.",
    "Strg+Alt+C": "Ctrl+Alt+C",
}
