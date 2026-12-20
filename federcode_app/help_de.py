# -*- coding: utf-8 -*-
"""
help_de.py – Hilfetext Deutsch für das Hilfe-Fenster (F1).

Aufbau: HELP = [(id, Titel, Text), …]. Die ids sind in help_en.py identisch (Test prüft das).
Tastenangaben stehen als „Strg+“ / „Umschalt+“; auf dem Mac macht help_window.py daraus ⌘ / ⇧.
Abschnitt „shortcuts“ wird zur Laufzeit aus dialogs.SHORTCUTS erzeugt (hier nur die Einleitung).
Neue Funktion eingebaut? Hier UND in help_en.py ergänzen.
"""

HELP = [
    ("overview", "Überblick", """\
FederCode ist ein leichter Editor für Text, Markdown, JSON, CSV, HTML/XML, Code und Skripte \
(Python + tkinter, keine Zusatzbibliotheken).

Das Fenster besteht aus: Menüleiste, Suchleiste (erscheint mit Strg+F), Editor mit \
Zeilennummern, Statusleiste. Fast alles geht per Menü UND per Tastenkürzel. \
Alle Kürzel: Abschnitt „Tastenkürzel“ oder Menü Hilfe → Tastenkürzel.

Tipp: Dieses Fenster ist durchsuchbar (Feld oben, Enter = nächster Treffer)."""),

    ("files", "Dateien öffnen, speichern, zuletzt geöffnet", """\
• Neu (Strg+N), Öffnen (Strg+O), Speichern (Strg+S), Speichern unter (Strg+Umschalt+S).
• Datei → Zuletzt geöffnet: die letzten 10 Dateien; „Liste leeren“ löscht sie.
• Windows: Dateien aus dem Explorer ins Fenster ziehen (mit Rückfrage bei ungespeicherten \
Änderungen). Mac: Datei aufs Dock-Symbol ziehen oder im Finder „Öffnen mit“.
• Ungespeichert? Ein * im Fenstertitel zeigt es, beim Schließen/Neu/Öffnen wird nachgefragt.
• Beim Speichern entsteht (Einstellung) eine Sicherung „datei.bak“. Geschrieben wird erst in \
eine Zwischendatei – ein Fehler zerstört die Originaldatei nicht.
• Wird die Datei von einem anderen Programm geändert, fragt FederCode beim Zurückkehren, \
ob neu geladen werden soll.
• Dateien ab 20 MB öffnen schreibgeschützt (Ansicht → Schreibschutz schaltet um).
• Dateien mit NUL-Zeichen (vermutlich Binärdateien): Rückfrage vor dem Öffnen."""),

    ("encoding", "Kodierung und Zeilenenden", """\
Unten rechts in der Statusleiste stehen Kodierung und Zeilenende; ein Klick darauf (oder \
Menü Datei → Kodierung / Zeilenende) öffnet die Auswahl.

Kodierungen: UTF-8, UTF-8 mit BOM, UTF-16 LE/BE, ANSI (Windows-1252), ISO-8859-1. \
Beim Öffnen wird die Kodierung erkannt. Stimmt sie nicht (komische Zeichen), nutze \
Datei → Kodierung → „Neu laden als …“. Die Wahl im Menü „Kodierung beim Speichern“ gilt für \
das nächste Speichern. Passt ein Zeichen nicht in die Kodierung, bietet FederCode UTF-8 an.

Zeilenenden: CRLF (Windows), LF (Linux/macOS), CR (altes Mac-Format). FederCode erkennt das \
vorhandene, zeigt es an und speichert einheitlich. Für neue Dateien gilt die Einstellung \
„Zeilenende für neue Dateien“ (Standard CRLF). Bei gemischten Zeilenenden erscheint ein Hinweis."""),

    ("tabs", "Tabs & Sitzung", """\
• Mehrere Dateien parallel öffnen: Strg+T (oder „+“-Button) öffnet einen neuen Tab,
  Strg+W (oder „×“ / Mittelklick) schließt ihn, Strg+Tab / Strg+Umschalt+Tab wechseln.
• Ungespeicherte Tabs zeigen ein „*“ und fragen vor dem Schließen nach.
• Eine bereits offene Datei wird beim erneuten Öffnen direkt im bestehenden Tab gezeigt.
• Ein- und ausschaltbar: Ansicht → Tab-Leiste anzeigen (aus = voller Platz für Text).
• Sitzung: Offene gespeicherte Dateien und der aktive Tab werden beim Beenden gemerkt
  und beim Neustart automatisch wiederhergestellt (Einstellung bleibt erhalten)."""),

    ("editing", "Bearbeiten", """\
• Rückgängig/Wiederholen: Strg+Z / Strg+Y. „Alle ersetzen“ ist ein einziger Schritt.
• Gehe zu Zeile: Strg+G.
• Zeile duplizieren: Strg+D. Kommentar ein/aus: Strg+/ (Zeile oder Auswahl, passend zur Sprache).
• Tab / Umschalt+Tab rücken die Auswahl ein/aus; die Tab-Taste kann Leerzeichen einfügen \
(Einstellung; Breite einstellbar).
• Auto-Einrückung bei Enter, nur bei Code (nach „:“, „{“ usw. etwas tiefer).
• Klick auf eine Zeilennummer markiert die ganze Zeile.
• Rechtsklick im Text: Ausschneiden, Kopieren, Einfügen, Alles markieren (Strg+X/C/V/A).
• Extras → JSON / XML: JSON und XML formatieren (Strg+Alt+J / Strg+Alt+X), minifizieren
  oder prüfen. Bei Fehlern springt der Cursor direkt auf Zeile und Spalte; Strg+Z macht
  Formatieren/Minifizieren in einem Schritt rückgängig.
• Klammern: die zur Klammer unter dem Cursor passende wird hervorgehoben; eine ohne Partner \
wird rot. Strg+M springt zum Gegenstück (bei HTML/XML auch zum passenden Tag). \
Extras → Klammern prüfen meldet Klammern ohne Gegenstück.
• Schrift: Strg+Mausrad, Strg++ / Strg+- ; Strg+0 setzt zurück."""),

    ("completion", "Code-Vorschläge und Auto-Schließen", """\
• Beim Tippen zeigt FederCode ab zwei Zeichen ein kleines Fenster mit Vorschlägen: \
Schlüsselwörter und Eingebautes der aktuellen Sprache, „fertige Bausteine“ (Snippets) \
sowie Wörter, die im Dokument schon vorkommen. Bei JSON zusätzlich die Schlüssel, \
die im Dokument schon verwendet wurden.
• Strg+Leertaste öffnet die Vorschläge auch ohne Präfix (dann die Sprachliste).
• Tab oder Enter übernimmt den markierten Vorschlag, die Pfeiltasten ändern die \
Auswahl, Esc schließt das Fenster.
• Der Schalter „Vorschläge“ in der Statusleiste (bzw. die Einstellung „Code-Vorschläge \
beim Tippen“) schaltet alles ab.
• Klammern und Anführungszeichen schließen sich automatisch; ein bestehendes \
Schließzeichen wird bei Bedarf übersprungen, eine Markierung wird eingeschlossen.
• In HTML/XML/PHP wird nach „>“ das Endtag ergänzt und eingerückt; leere Elemente \
(z. B. <br>) bekommen keins.
• Snippets fügen fertige Code-Bausteine ein und setzen den Cursor an die passende \
Stelle darin."""),

    ("search", "Suchen und Ersetzen", """\
Strg+F öffnet die Suchleiste, Strg+H setzt den Cursor direkt ins Feld „Ersetzen“. Ist Text \
markiert, wird er als Suchtext übernommen. Alle Treffer werden markiert und gezählt.

Optionen: Aa = Groß/Klein beachten, Wort = nur ganze Wörter, Regex = regulärer Ausdruck \
(im Ersatztext geht \\1), Auswahl = nur in der Markierung ersetzen.
• F3 / Umschalt+F3 = nächster / vorheriger Treffer (Enter im Suchfeld = weiter).
• „Ersetzen“: Der erste Klick markiert den Treffer, der nächste ersetzt genau diesen.
• „Alle ersetzen“ ist ein Rückgängig-Schritt. Esc schließt die Leiste."""),

    ("view", "Ansicht und Darstellung", """\
Menü Ansicht (alles wird gespeichert):
• Zeilenumbruch, Zeilennummern, Syntax-Hervorhebung, Leerzeichen am Zeilenende zeigen.
• Aktive Zeile hervorheben (Hintergrund) und der Schalter „Rahmen“ in der Statusleiste: ein \
farbiger Rahmen um die aktive Zeile (im Dark Mode kräftig blau).
• Dark Mode (Standard) / helles Design. • Schreibschutz (nur lesen).
• Schrift größer/kleiner/normal. Schriftart und -größe: Einstellungen.
Die Farben beider Designs sind auf gute Sichtbarkeit geprüft (Kontrast-Test)."""),

    ("syntax", "Syntax-Hervorhebung", """\
FederCode färbt u. a.: Python, JavaScript/TypeScript, HTML (mit <script>/<style>), CSS, \
JSON, XML/SVG, Markdown, C/C++, C#, Java, PHP, SQL, YAML, INI/CFG, TOML, PowerShell, Batch, \
Shell, Log-Dateien, Registry (.reg), CSV/TSV.

Die Sprache wird automatisch an Endung und Inhalt erkannt („Auto: Python“ links in der \
Statusleiste). Dort kannst du eine Sprache fest wählen; „Automatisch“ schaltet zurück. \
Große Dateien werden nur im sichtbaren Bereich gefärbt (schnell). Abschalten: Ansicht → \
Syntax-Hervorhebung.
Die Statusleiste zeigt Infos zum Format, z. B. bei CSV die Zeilen- und Spaltenzahl."""),

    ("compare", "Dateien vergleichen", """\
Extras → Dateien vergleichen …
• Aktuelle Datei (Editor-Inhalt) mit einer anderen Datei vergleichen oder zwei beliebige \
Dateien wählen.
• Farben: grün = hinzugefügt, rot = entfernt, gelb = geändert; in geänderten Zeilen sind die \
Wörter/Zeichen zusätzlich hervorgehoben. Beide Seiten scrollen gemeinsam.
• Nebeneinander oder untereinander: Knopf in der Werkzeugleiste oder Strg+L; die letzte Wahl wird gemerkt.
• F7 / Umschalt+F7: nächster / vorheriger Unterschied (mit Zähler). F5 liest die Dateien neu, Esc schließt.
• „Leerzeichen ignorieren“ und „Groß/klein ignorieren“ blenden solche Unterschiede aus.
Das Vergleichsfenster ist nur zur Ansicht; bearbeitet wird im Hauptfenster."""),

    ("preview", "Vorschau im Browser (HTML & Markdown)", """\
• Live-Markdown-Vorschau: Markdown-Dateien (.md/.markdown oder Sprache Markdown) werden
  sauber als HTML im aktuellen Dark-/Light-Design gerendert (inkl. Tabellen, Codeblöcken,
  Listen und Live-Neuladen). Ein- und ausschaltbar unter Extras → Markdown-Vorschau
  aktivieren (bleibt beim Neustart erhalten).
Strg+Umschalt+P oder F12 (Extras → Vorschau im Browser) zeigt die HTML-Datei im Standard-Browser. \
Ein kleiner lokaler Server (nur 127.0.0.1, zufälliger Port) liefert den Ordner der Datei, \
darum funktionieren relative Pfade zu CSS, JavaScript und Bildern.
• Nach jedem Speichern lädt die Seite von selbst neu (Scrollposition bleibt).
• Noch nicht gespeichert? FederCode fragt: speichern oder Vorschau direkt aus dem Editor.
• Der Server endet beim Schließen von FederCode."""),

    ("settings", "Einstellungen", """\
Ansicht → Einstellungen … (Mac: FederCode → Einstellungen, ⌘,):
• Design (Dunkel/Hell), Sprache (Deutsch/English – wirkt sofort), Schriftart und -größe, \
Tabulatorbreite, Zeilenende für neue Dateien; unter Windows Rechtschreibprüfung (+ Sprache) \
und Diktat-Methode.
• Schalter: Zeilenumbruch, Zeilennummern, aktive Zeile, Rahmen um die aktive Zeile, Syntax-Hervorhebung, \
Leerzeichen am Zeilenende, Tab = Leerzeichen, .bak-Sicherung.
• „Auf Standard zurücksetzen …“ (auch Ansicht → Einstellungen zurücksetzen …) setzt \
ALLES auf die Werksvorgaben zurück (nach Rückfrage); die Sprache wird wieder Deutsch. \
„Zuletzt geöffnet“ und Fensterlage bleiben.
Gespeichert wird als settings.json: Windows %APPDATA%\\FederCode, Mac ~/Library/Application \
Support/FederCode, Linux ~/.config/FederCode. Zum kompletten Neustart diese Datei löschen."""),

    ("spelling", "Rechtschreibprüfung und Diktat (Windows)", """\
RECHTSCHREIBPRÜFUNG (nutzt die eingebaute Prüfung von Windows; die Sprache muss in Windows \
installiert sein):
• Ein/aus: Klick auf „ABC ✗“ / „ABC ✓ DE“ unten in der Statusleiste (neben „Rahmen“), F7 \
oder Extras → Rechtschreibprüfung. Der Zustand wird gespeichert.
• Sprache: Rechtsklick auf „ABC“ oder Extras → Rechtschreib-Sprache: Deutsch, Englisch oder \
„Deutsch + Englisch“ (ein Wort gilt nur als falsch, wenn es in BEIDEN Sprachen falsch ist – \
praktisch für Code-Kommentare).
• Falsche Wörter werden rot unterstrichen. Rechtsklick auf das Wort: Vorschläge (ersetzt das \
Wort, Strg+Z macht es rückgängig), „zum Wörterbuch hinzufügen“ (Windows-Wörterbuch, bleibt), \
„Ignorieren“ (bis zum Beenden).
• Geprüft wird nur der sichtbare Bereich, kurz nach dem Tippen. Text und Markdown komplett; \
Code-Dateien (Python, JSON, HTML …) nur Kommentare und Strings. Links, Mail-Adressen, \
Wörter mit Ziffern/Unterstrich und camelCase werden übersprungen.
• Sicherheit: Beim ersten Einschalten (und nach einem Update) prüft ein Selbsttest in einem \
eigenen Prozess, ob die Windows-Prüfung funktioniert („ABC …“). Schlägt er fehl, bleibt die \
Prüfung aus und unten rechts steht der Grund. Jeder Fehler während der Prüfung schaltet sie \
ebenfalls aus (Details in crash.log). „Einstellungen zurücksetzen“ schaltet sie aus.

DIKTAT PER MIKROFON:
• Start/Stopp: Klick auf „Diktat“ in der Statusleiste oder F9.
• Methode (Extras → Diktat-Methode): „Windows-Spracheingabe (Win+H)“ (Standard) öffnet die \
Spracheingabe von Windows, die das Gesprochene ins Textfeld tippt – ob das im Editor ankommt, \
bitte einmal ausprobieren. „Klassische Spracherkennung (SAPI)“ fügt den erkannten Text selbst \
an der Cursorposition ein („● Hört zu …“), braucht aber ein installiertes \
Spracherkennungs-Paket der Sprache (Extras → Diktat-Sprache).
• macOS: zweimal die Fn-Taste (Globus-Taste) drücken – das Diktat von macOS. Linux: nicht verfügbar.

KURZ-PRÜFLISTE (Windows): 1. „ABC ✗“ klicken → „ABC …“ → „ABC ✓ DE“. 2. „Das ist ein Tesst.“ \
tippen → rote Linie. 3. Rechtsklick → „Test“. 4. Rechtsklick auf „ABC“ → Deutsch + Englisch. \
5. F9 → sprechen → kommt Text an?"""),

    ("tools_260", "Themes, Lesezeichen, Text-Werkzeuge & Statistik", """\
• Farb-Themes (Ansicht → Design oder Einstellungen → Allgemein): Dunkel, Hell, Nord, \
Sepia (Warm) und Hoher Kontrast – alle kontrastgeprüft.
• Einstellungen: 5 Reiter (Allgemein inkl. Live-Schriftvorschau, Editor, Tabs & Dateien \
inkl. Sitzungswiederherstellung, Vorschau & Vergleich, Sprache & Diktat), Übernehmen ohne \
Schließen sowie Export/Import als JSON.
• Lesezeichen (Bearbeiten → Lesezeichen): Strg+F2 setzt/entfernt ein Lesezeichen (Marker \
in der Zeilennummern-Spalte), F2 / Umschalt+F2 springt weiter/zurück. Lesezeichen bleiben \
pro Tab erhalten.
• Text-Werkzeuge (Extras → Text-Werkzeuge): Groß-/Klein-/Titel-Schreibweise, Leerzeilen \
oder Duplikate entfernen, Zeilen sortieren (A→Z / Z→A), Base64 & URL kodieren/dekodieren – \
wirkt auf die Auswahl oder das ganze Dokument (1-Schritt-Undo).
• Wort- & Textstatistik: Klick auf den Zähler unten rechts (oder Extras → Textstatistik …) \
zeigt Wörter, Zeichen mit/ohne Leerzeichen, Zeilen, Absätze und Lesezeit für Dokument und Auswahl."""),

    # 3.0.0-Kapitel kommen aus help_v3_de.py
    ("statusbar", "Statusleiste", """\
Links: Dateiname (geändert/gespeichert, [nur lesen]), Syntax-Sprache (Auswahlfeld) und der \
Schalter „Rahmen“, unter Windows außerdem „ABC“ (Rechtschreibprüfung) und „Diktat“. Rechts: Format-Info, Zeilen/Wörter/Zeichen, Kodierung und Zeilenende \
(anklickbar) und die Cursor-Position (Zeile, Spalte). Meldungen (z. B. „Kein passendes Gegenstück gefunden“) erscheinen ebenfalls hier."""),

    ("shortcuts", "Tastenkürzel", """\
(Die Liste wird automatisch erzeugt.)"""),

    ("mac", "macOS", """\
• Statt Strg gilt ⌘ (Befehlstaste), statt Umschalt ⇧. Einstellungen und Beenden stehen im \
App-Menü (⌘, und ⌘Q).
• Dateien öffnen: aufs Dock-Symbol ziehen, im Finder „Öffnen mit“ oder ⌘O. Direktes Ziehen \
ins Fenster geht dort nicht.
• Die App ist nicht signiert: beim ersten Start Rechtsklick → Öffnen, ggf. \
„xattr -dr com.apple.quarantine FederCode.app“ (siehe PROMPT_fuer_lokale_KI_macOS_App_und_DMG.md)."""),

    ("tips", "Tipps und Fehlerbehebung", """\
• Komische Zeichen (Ã¤ statt ä)? Datei → Kodierung → „Neu laden als …“ → UTF-8.
• Nichts passiert bei Tastenkürzeln? Das Fenster muss den Fokus haben.
• Darstellung zu klein/groß? Strg+Mausrad oder Einstellungen → Schriftgröße.
• Rahmen/Linien schlecht sichtbar? Dark Mode ↔ Hell umschalten oder Einstellungen zurücksetzen.
• Vorschau öffnet nicht? Standard-Browser prüfen; Firewall-Meldung für 127.0.0.1 erlauben.
• Unerwarteter Fehler? FederCode zeigt eine Meldung und schreibt Details in die Datei crash.log
  (im Ordner der Einstellungen, Windows: %APPDATA%\\FederCode). Die Datei hilft bei der Fehlersuche.
• Mehr Details zu jeder Version: Hilfe → Änderungsprotokoll."""),

    ("about", "Über FederCode", """\
FederCode von Sebastian Teschner. Python + tkinter, keine Zusatzbibliotheken. \
Die Version steht im Fenstertitel und im Menü Hilfe → Über FederCode."""),
]

from .help_v3_de import HELP_V3_DE
_idx = next(i for i, x in enumerate(HELP) if x[0] == 'statusbar')
from .help_v33_de import HELP_V33_DE
from .help_v34_de import HELP_V34_DE
from .help_v35_de import HELP_V35_DE
from .help_v36_de import HELP_V36_DE
HELP[_idx:_idx] = HELP_V3_DE + HELP_V33_DE + HELP_V34_DE + HELP_V35_DE + HELP_V36_DE
