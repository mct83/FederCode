# -*- coding: utf-8 -*-
"""
help_v33_en.py – English help chapters for all 3.3.0 features.

Zweck:     Documents all 9 new features introduced in FederCode 3.3.0 (CSV helper,
           template generator, diff extensions, generators, regex tester, privacy
           anonymizer, webhook & Home Assistant bridge, code folding, external tools)
           in English without emojis.
Schnittstelle:
    HELP_V33_EN – list of (id, title, body), loaded by help_en.py.
Benutzt von: help_en.py.
"""

HELP_V33_EN = [
    ("v33_tools", "CSV, Templates, Generators & Regex (3.3.0)", """\
• CSV / Table Helper (Tools → CSV / Table Helper …): Automatically detects comma, semicolon \
and tab delimiters, formats CSV/TSV as an aligned Markdown table, sorts by any column \
(alphabetical or numeric including German decimal commas) and calculates count, sum, average, \
min and max for numeric columns.
• Template Generator (Tools → Insert Template …, Ctrl+Alt+N): Inserts clean boilerplates for \
YAML, HTML5, CSV, JSON and Markdown. Under Settings → Tabs & Files you can optionally enable \
inserting a default template automatically for every new file.
• Generators (Tools → Generators (Password/UUID/Hash) …): Generates secure passwords (secrets), \
UUID v4, SHA-256 and MD5 checksums as well as Unix and ISO-8601 timestamps right at the cursor.
• Regex Tester & Live Matcher (Tools → Regex Tester & Live Matcher …): Highlights all matches \
live in the editor, lists line/column hits, previews replacements and applies them in a single \
undo step."""),

    ("v33_privacy_diff", "Tab/Clipboard Compare & Privacy Anonymizer (3.3.0)", """\
• Compare Open Tabs (Tools → Compare Open Tabs …): Compares any two open tabs directly in the \
diff window (including live F5 refresh).
• Compare with Clipboard (Tools → Compare with Clipboard): Compares the current editor buffer \
directly against the clipboard text.
• Privacy Anonymizer (Tools → Privacy Anonymizer …): Consistently replaces email addresses, \
IBANs, IPv4/IPv6 addresses and person names (salutation patterns plus custom name list) with \
numbered placeholders ([EMAIL_1], [IBAN_1], [IP_1], [NAME_1]). The session mapping lets you \
restore original values with one click after processing text with a cloud AI."""),

    ("v33_automation", "Code Folding, Webhooks & External Tools (3.3.0)", """\
• Code Folding (Tools → Code Folding, Ctrl+Alt+F / Ctrl+Alt+Shift+F): Folds indentation blocks \
in Python and brace/bracket blocks in JSON, also via double-click on the line number gutter. \
Saved document content stays completely unchanged. Toggleable under Settings → Editor.
• Webhook & Home Assistant (Tools → Webhook & Home Assistant): Fires a JSON webhook on save or \
manually (optional Bearer token, never exported to JSON settings). You can also enable a local \
HTTP command listener on 127.0.0.1 (optional X-FederCode-Token) accepting JSON commands \
(status, insert_text, new_tab, open_file, notify).
• External Tools (Tools → External Tools): Configurable programs or scripts with placeholders \
{file}, {dir}, {filename}, {stem}, {line}, {selection}, optional shortcuts and selectable output \
mode (output window, clipboard, replace, insert). All tools appear in the menu and Command \
Palette (Ctrl+K)."""),
]
