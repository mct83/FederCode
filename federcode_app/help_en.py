# -*- coding: utf-8 -*-
"""
help_en.py – help text, English, for the help window (F1).

Structure: HELP = [(id, title, text), …]; the ids are identical to help_de.py (a test checks it).
Key names are written as “Ctrl+” / “Shift+”; on the Mac help_window.py turns them into ⌘ / ⇧.
The section “shortcuts” is generated at run time from dialogs.SHORTCUTS.
New feature? Extend this file AND help_de.py.
"""

HELP = [
    ("overview", "Overview", """\
FederCode is a lightweight editor for text, Markdown, JSON, CSV, HTML/XML, code and scripts \
(Python + tkinter, no extra libraries).

The window consists of: menu bar, search bar (appears with Ctrl+F), editor with line numbers, \
status bar. Almost everything works from the menu AND by keyboard shortcut. All shortcuts: \
section “Keyboard shortcuts” or menu Help → Keyboard shortcuts.

Tip: this window is searchable (field at the top, Enter = next match)."""),

    ("files", "Opening, saving, recent files", """\
• New (Ctrl+N), Open (Ctrl+O), Save (Ctrl+S), Save as (Ctrl+Shift+S).
• File → Recent files: the last 10 files; “Clear list” removes them.
• Windows: drag files from Explorer into the window (with a prompt if there are unsaved \
changes). Mac: drop a file on the Dock icon or use Finder “Open With”.
• Unsaved? A * in the window title shows it; you are asked on close/new/open.
• When saving, a backup “file.bak” is created (setting). The file is written to a temporary \
file first – an error cannot destroy the original.
• If another program changes the file, FederCode asks when you come back whether to reload it.
• Files of 20 MB or more open read-only (View → Read-only toggles it).
• Files containing NUL characters (probably binary): you are asked before opening."""),

    ("encoding", "Encoding and line endings", """\
Bottom right in the status bar you see the encoding and line ending; click one (or use menu \
File → Encoding / Line ending) to change it.

Encodings: UTF-8, UTF-8 with BOM, UTF-16 LE/BE, ANSI (Windows-1252), ISO-8859-1. The encoding \
is detected on opening. If it is wrong (odd characters), use File → Encoding → “Reload as …”. \
The choice under “Encoding when saving” applies to the next save. If a character does not fit \
the encoding, FederCode offers UTF-8.

Line endings: CRLF (Windows), LF (Linux/macOS), CR (old Mac format). FederCode detects the \
existing one, shows it and saves consistently. New files use the setting “Line ending for new \
files” (default CRLF). Mixed line endings produce a notice."""),

    ("tabs", "Tabs & session", """\
• Work with multiple files side by side: Ctrl+T (or “+”) opens a new tab, Ctrl+W
  (or “×” / middle-click) closes it, Ctrl+Tab / Ctrl+Shift+Tab switch tabs.
• Unsaved tabs show an “*” and ask before closing.
• Opening a file that is already open jumps directly to its existing tab.
• Toggleable: View → Show tab bar (off = full vertical space for text).
• Session: open saved files and the active tab are remembered on exit and restored
  automatically on restart (persisted across restarts)."""),

    ("editing", "Editing", """\
• Undo/Redo: Ctrl+Z / Ctrl+Y. “Replace all” is a single step.
• Go to line: Ctrl+G.
• Duplicate line: Ctrl+D. Toggle comment: Ctrl+/ (line or selection, fitting the language).
• Tab / Shift+Tab indent/unindent the selection; the Tab key can insert spaces (setting; \
width adjustable).
• Auto-indent on Enter, for code only (a bit deeper after “:”, “{” etc.).
• Clicking a line number selects the whole line.
• Right-click in the text: Cut, Copy, Paste, Select all (Ctrl+X/C/V/A).
• Tools → JSON / XML: format (Ctrl+Alt+J / Ctrl+Alt+X), minify, or validate JSON and
  XML. On syntax errors the cursor jumps directly to line and column; Ctrl+Z undoes
  formatting/minifying in a single step.
• Brackets: the partner of the bracket at the cursor is highlighted; one without a partner \
turns red. Ctrl+M jumps to the counterpart (also the matching tag in HTML/XML). \
Tools → Check brackets reports brackets without a counterpart.
• Font: Ctrl+mouse wheel, Ctrl++ / Ctrl+- ; Ctrl+0 resets."""),

    ("completion", "Code suggestions and auto-close", """\
• While typing, from two characters on, FederCode shows a small window with suggestions: \
keywords and built-ins of the current language, ready-made building blocks (snippets) \
and words already present in the document. For JSON, also the keys already used in it.
• Ctrl+Space opens the suggestions without a prefix (then the language list).
• Tab or Enter accepts the marked suggestion, the arrow keys change the selection, \
Esc closes the window.
• The “Suggestions” switch in the status bar (or the “Code suggestions while typing” \
setting) turns everything off.
• Brackets and quotes close automatically; an existing closing character is jumped \
over when needed, a selection is wrapped.
• In HTML/XML/PHP, “>” adds the matching end tag, indented; empty elements (e.g. <br>) \
get none.
• Snippets insert ready-made code blocks and place the cursor at the right spot \
inside them."""),

    ("search", "Find and replace", """\
Ctrl+F opens the search bar, Ctrl+H puts the cursor straight into the “Replace” field. \
Selected text is taken over as the search text. All matches are highlighted and counted.

Options: Aa = match case, Word = whole words only, Regex = regular expression (\\1 works in \
the replacement), Selection = replace only inside the selection.
• F3 / Shift+F3 = next / previous match (Enter in the search field = next).
• “Replace”: the first click selects the match, the next click replaces exactly that one.
• “Replace all” is one undo step. Esc closes the bar."""),

    ("view", "View and appearance", """\
View menu (everything is saved):
• Word wrap, line numbers, syntax highlighting, show trailing whitespace.
• Highlight active line (background) and the “Frame” switch in the status bar: a coloured \
frame around the active line (a strong blue in dark mode).
• Dark mode (default) / light theme. • Read-only.
• Larger/smaller/reset font. Font family and size: Settings.
The colours of both themes are checked for good visibility (contrast test)."""),

    ("syntax", "Syntax highlighting", """\
FederCode colours, among others: Python, JavaScript/TypeScript, HTML (with <script>/<style>), \
CSS, JSON, XML/SVG, Markdown, C/C++, C#, Java, PHP, SQL, YAML, INI/CFG, TOML, PowerShell, \
Batch, Shell, log files, Registry (.reg), CSV/TSV.

The language is detected automatically from extension and content (“Auto: Python” at the left \
of the status bar). There you can pick a language by hand; “Automatic” switches back. Large \
files are coloured only in the visible area (fast). Turn off: View → Syntax highlighting.
The status bar shows format info, e.g. the row and column count for CSV."""),

    ("compare", "Comparing files", """\
Tools → Compare files …
• Compare the current file (editor content) with another file, or choose any two files.
• Colours: green = added, red = removed, yellow = changed; inside changed lines the \
words/characters are highlighted as well. Both sides scroll together.
• Side by side or stacked: button in the toolbar or Ctrl+L; the last choice is remembered.
• F7 / Shift+F7: next / previous difference (with a counter). F5 re-reads the files, Esc closes.
• “Ignore whitespace” and “Ignore case” hide such differences.
The comparison window is view-only; edit in the main window."""),

    ("preview", "Preview in the browser (HTML & Markdown)", """\
• Live Markdown preview: Markdown files (.md/.markdown or Markdown language) render as
  clean HTML matching the current Dark/Light theme (including tables, code blocks, lists,
  and live reload). Toggleable under Tools → Enable Markdown preview (persisted).
Ctrl+Shift+P or F12 (Tools → Preview in browser) shows the HTML file in your default browser. \
A small local server (127.0.0.1 only, random port) serves the file's folder, so relative paths \
to CSS, JavaScript and images work.
• After every save the page reloads by itself (scroll position is kept).
• Not saved yet? FederCode asks: save, or preview straight from the editor.
• The server ends when you close FederCode."""),

    ("settings", "Settings", """\
View → Settings … (Mac: FederCode → Settings, ⌘,):
• Theme (dark/light), language (Deutsch/English – applies immediately), font family and size, \
tab width, line ending for new files; on Windows spell checking (+ language) and \
the dictation method.
• Switches: word wrap, line numbers, active line, frame around the active line, syntax \
highlighting, trailing whitespace, Tab = spaces, .bak backup.
• “Reset to defaults …” (also View → Reset settings …) puts EVERYTHING back to factory \
defaults (after a confirmation); the language goes back to German. “Recent files” and the \
window position are kept.
Stored as settings.json: Windows %APPDATA%\\FederCode, Mac ~/Library/Application \
Support/FederCode, Linux ~/.config/FederCode. Delete this file for a complete fresh start."""),

    ("spelling", "Spell checking and dictation (Windows)", """\
SPELL CHECKING (uses the spell checker built into Windows; the language must be installed in \
Windows):
• On/off: click “ABC ✗” / “ABC ✓ DE” in the status bar (next to “Frame”), F7 or \
Extras → Spell checking. The state is saved.
• Language: right-click “ABC” or Extras → Spelling language: German, English or \
“German + English” (a word only counts as wrong if it is wrong in BOTH languages – handy for \
code comments).
• Misspelled words get a red underline. Right-click the word: suggestions (replace the word, \
Ctrl+Z undoes it), “add to dictionary” (Windows dictionary, permanent), “Ignore” (until exit).
• Only the visible area is checked, shortly after typing. Text and Markdown completely; code \
files (Python, JSON, HTML …) only comments and strings. Links, mail addresses, words with \
digits/underscores and camelCase are skipped.
• Safety: when switched on for the first time (and after an update) a self-test in a separate \
process checks that the Windows spell checker works (“ABC …”). If it fails, spell checking \
stays off and the reason is shown at the bottom right. Any error while checking also switches \
it off (details in crash.log). “Reset settings” switches it off.

DICTATION BY MICROPHONE:
• Start/stop: click “Dictate” in the status bar or F9.
• Method (Extras → Dictation method): “Windows voice typing (Win+H)” (default) opens Windows \
voice typing, which types what you say into the text field – please try once whether it \
arrives in the editor. “Classic speech recognition (SAPI)” inserts the recognized text itself \
at the cursor (“● Listening …”) but needs an installed speech recognizer for the language \
(Extras → Dictation language).
• macOS: press the Fn key (globe key) twice – macOS dictation. Linux: not available.

QUICK CHECKLIST (Windows): 1. click “ABC ✗” → “ABC …” → “ABC ✓ DE”. 2. type “Das ist ein \
Tesst.” → red line. 3. right-click → “Test”. 4. right-click “ABC” → German + English. \
5. F9 → speak → does text arrive?"""),

    ("tools_260", "Themes, Bookmarks, Text Tools & Statistics", """\
• Color themes (View → Theme or Settings → General): Dark, Light, Nord, Sepia (Warm), and \
High Contrast – all contrast-checked.
• Settings: 5 tabs (General with live font preview, Editor, Tabs & Files with session-restore \
toggle, Preview & Compare, Language & Dictation), Apply without closing, and JSON export/import.
• Bookmarks (Edit → Bookmarks): Ctrl+F2 toggles a bookmark (gutter marker), F2 / Shift+F2 \
jumps next/previous with wrap-around. Bookmarks persist per tab.
• Text tools (Tools → Text Tools): UPPER/lower/Title Case, remove blank or duplicate lines, \
sort lines (A→Z / Z→A), Base64 & URL encode/decode – applies to selection or entire document \
with single-step undo.
• Word & text statistics: click the counter at bottom right (or Tools → Text Statistics …) \
for words, characters with/without spaces, lines, paragraphs, and reading time for document and selection."""),

    ("statusbar", "Status bar", """\
Left: file name (modified/saved, [read-only]), syntax language (selection box) and the “Frame” \
switch, on Windows also “ABC” (spell checking) and “Dictate”. Right: format info, lines/words/characters, encoding and line ending (clickable) and \
the cursor position (line, column). Messages (e.g. “No matching counterpart found”) also \
appear here."""),

    ("shortcuts", "Keyboard shortcuts", """\
(The list is generated automatically.)"""),

    ("mac", "macOS", """\
• ⌘ (Command) replaces Ctrl, ⇧ replaces Shift. Settings and Quit are in the app menu (⌘, and ⌘Q).
• Opening files: drop on the Dock icon, Finder “Open With”, or ⌘O. Dragging straight into \
the window does not work there.
• The app is not signed: on first launch right-click → Open, if needed \
“xattr -dr com.apple.quarantine FederCode.app” (see PROMPT_fuer_lokale_KI_macOS_App_und_DMG.md)."""),

    ("tips", "Tips and troubleshooting", """\
• Odd characters (Ã¤ instead of ä)? File → Encoding → “Reload as …” → UTF-8.
• Shortcuts do nothing? The window must have the focus.
• Text too small/large? Ctrl+mouse wheel or Settings → Font size.
• Frames/lines hard to see? Switch dark ↔ light mode or reset the settings.
• Preview does not open? Check your default browser; allow the firewall prompt for 127.0.0.1.
• Unexpected error? FederCode shows a message and writes details to the file crash.log
  (in the settings folder, Windows: %APPDATA%\\FederCode). The file helps finding the cause.
• More detail about every version: Help → Changelog."""),

    ("about", "About FederCode", """\
FederCode by Sebastian Teschner. Python + tkinter, no extra libraries. \
The version is shown in the window title and under Help → About FederCode."""),
]

from .help_v3_en import HELP_V3_EN
_idx = next(i for i, x in enumerate(HELP) if x[0] == 'statusbar')
from .help_v33_en import HELP_V33_EN
from .help_v34_en import HELP_V34_EN
from .help_v35_en import HELP_V35_EN
from .help_v36_en import HELP_V36_EN
HELP[_idx:_idx] = HELP_V3_EN + HELP_V33_EN + HELP_V34_EN + HELP_V35_EN + HELP_V36_EN
