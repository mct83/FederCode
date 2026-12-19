# -*- coding: utf-8 -*-
"""
help_v3_en.py – Detailed English help chapters for all new features in FederCode 3.0.0.

Zweck:     Explains AI providers (customizing & resetting), MCP server, web links &
           browser choice, lexicon lookup, plug-ins, command palette, user snippets,
           file watching, auto-backup, and the emoji picker.
Schnittstelle:
    HELP_V3_EN – list of (id, title, body), included by help_en.py.
Benutzt von: help_en.py.
"""

HELP_V3_EN = [
    ("ai_mcp", "AI Assistant & MCP Server (3.0.0)", """\
FederCode 3.0.0 connects directly to local and cloud AI providers using only Python's \
standard library, with no mandatory account:

• Built-in editable provider profiles (Settings → “AI & MCP” tab):
  – Strata / LM Studio (local): OpenAI-compatible (default: http://localhost:1234/v1/chat/completions)
  – Hermes Agent: local/custom agent URL (default: http://localhost:8000/v1/chat/completions)
  – Grok (xAI): https://api.x.ai/v1/chat/completions
  – OpenAI / ChatGPT: https://api.openai.com/v1/chat/completions
  – Claude (Anthropic): Anthropic Messages API (x-api-key + anthropic-version)
  – Gemini (Google): Google Generative Language API ({model} is substituted automatically)
  – Custom: freely configurable protocol (OpenAI-compatible, Anthropic, Gemini)

• Customizing & resetting profiles:
  If a provider changes its endpoint URL or model name, you can edit every field \
(protocol, URL, model, API key, system prompt, timeout) in the “AI & MCP” tab. \
Use “Reset profile” to restore the selected provider to factory defaults, or \
“Reset all profiles” to reset all 7 profiles. Use “Test connection” to verify \
your setup immediately.

• Safe settings export:
  When exporting settings as JSON, all API keys are automatically stripped and never \
written to the exported file.

• Editor actions (Tools → AI Assistant or right-click menu):
  Summarize, Rewrite, Translate (DE ↔ EN), Explain, Review code, and Custom Prompt \
(Ctrl+Alt+I). Requests run in a background thread so the UI stays responsive; results \
appear in a themed preview dialog with Replace, Insert at cursor (single-step undo), and Copy.

• MCP server (federcode_mcp.py) for Grok Bot, Claude, Hermes Agent & Strata:
  FederCode ships a standalone JSON-RPC 2.0 MCP server over stdio. External agents can \
safely list files (list_workspace_files), read files (read_file), search text \
(search_text), and create unified diff edit proposals (propose_edit – never silently \
overwrites original files) strictly inside the configured workspace folder. Copy the \
ready-to-use JSON snippet via Settings → AI & MCP → “MCP Configuration …”."""),

    ("links_lexicon", "Web Links, Browser & Lexicon (3.0.0)", """\
• Web link detection:
  URLs starting with http://, https://, or www. are detected automatically and subtly \
underlined. Use Ctrl+Click (macOS: ⌘+Click) or right-click → “Open link in browser”.

• Preferred browser (Settings → Web & Plug-ins):
  Choose between System default, Microsoft Edge, Google Chrome, Mozilla Firefox, Brave, \
or a custom browser executable path. If the selected browser is not found, FederCode \
falls back cleanly to the system default browser.

• Lexicon lookup (Ctrl+Alt+L or right-click → “Look up in Lexicon”):
  Select a word (or place the cursor inside one) to look up a concise summary from \
Wikipedia or Wiktionary (German, English, or automatic UI language). The themed info \
window includes a “Read more in browser” button using your preferred browser and handles \
offline/timeout errors gracefully."""),

    ("plugins_palette", "Plug-ins & Command Palette (3.0.0)", """\
• Command Palette (Ctrl+K or View → Command Palette …):
  Launch any major action by typing a few letters – including all 5 themes, text and AI \
tools, JSON/XML, lexicon, snippets, emoji picker, and loaded plug-ins. Navigate with ↑/↓, \
press Enter to run, or Esc to close.

• Lightweight plug-in system (Tools → Plug-ins):
  Place small Python (.py) scripts in your user plug-ins folder (accessible via \
Settings → Web & Plug-ins → “Open plug-in folder”). Each plug-in defines PLUGIN_NAME \
and a function run(text, selection, ctx) -> str | None.
  Click “Create example plug-in” to generate a ready-to-try template (word_reverse.py). \
Every plug-in runs inside a try/except safety wrapper, respects read-only mode, and \
supports single-step Ctrl+Z undo. Plug-ins can be toggled on or off in Settings."""),

    ("snippets_emoji", "User Snippets & Emojis (3.0.0)", """\
• User snippets (Tools → Snippets):
  Store reusable text blocks or code templates with a short trigger (e.g. “mfg” or “todo”). \
Use the optional $CURSOR placeholder to position the caret after insertion.
  – Quick expand: type the trigger and press Ctrl+Alt+B.
  – Manage: Tools → Manage Snippets … to add, edit, delete, and export/import as JSON.

• Emoji picker (Ctrl+Shift+E or Edit → Insert Emoji …):
  Themed picker with 6 categories (Smileys, Gestures, Tech & Code, Office & Notes, \
Symbols, Nature & Food), live search with German and English keywords, and a persistent \
“Recent” bar. Click any emoji to insert it at the cursor."""),

    ("watch_backup", "File Watching & Auto-Backup (3.0.0)", """\
Both safety features can be enabled or disabled independently under Settings → Tabs & Files:

• File watching:
  Periodically checks open saved files in the background for external changes (e.g. from \
your local AI or build scripts) and asks whether to reload or ignore. When disabled, no \
external-change prompts appear.

• Auto-backup (crash protection):
  Periodically saves unsaved tabs at a configurable interval (10–600 seconds) in your \
user profile folder. Backups are cleaned up automatically on normal exit or save. After \
an unexpected crash, FederCode offers to restore unsaved tabs on the next launch."""),

    ("dictation_polish", "Dictation → AI Polish (3.1.0)", """\
With "Dictation → AI Polish", you can turn spoken text right inside the editor into clean, ready-to-use prose using your configured AI provider (Strata, Hermes Agent, Grok, ChatGPT, Claude, Gemini, or Custom):

• 5 practical modes:
  – Clean prose: removes filler words ("um", "uh"), repetitions, and speech slips while fixing grammar and punctuation without changing the meaning.
  – Structured note: clear heading and concise bullet points.
  – To-do / Checklist: Markdown checklist (- [ ] ...) with actionable tasks.
  – Email draft: subject line, greeting, structured body, and sign-off.
  – Minutes / Summary: key points, decisions, and open items.

• Smart target detection:
  While dictating (SAPI), FederCode remembers the last dictated range. When invoked via Ctrl+Shift+D, Extras → AI Assistant → Polish dictation …, right-click, or Command Palette (Ctrl+K), it prioritizes an active selection, otherwise the last dictated section, and otherwise the entire document.

• Auto-open after dictation & safe insertion:
  In Settings → Speech & Dictation, you can enable "Automatically open AI polish after dictation" and choose your default mode. The result dialog offers "Replace", "Insert at cursor" (both with 1-step Undo and read-only protection), "Copy", and "Close"."""),
    ("print_pdf", "Printing & PDF Export (3.2.0)", """\
FederCode 3.2.0 includes built-in printing and direct PDF export with zero external dependencies:

• Print (File → Print … or Ctrl+P / Command Palette):
  Generates a clean, light-themed HTML5 print view (A4 page layout, margins, document title, and date) and opens it in your preferred browser (Settings → Web & Plug-ins, fallback: system default). The browser automatically opens the native system print dialog with preview and printer selection. Markdown files (.md) are rendered cleanly as formatted documents, while source code and plain text include optional line numbers.

• Direct PDF Export (File → Export as PDF … or Command Palette):
  Writes a standards-compliant, multi-page PDF 1.4 file (A4) directly from FederCode using only the Python standard library. It supports Umlauts and WinAnsi characters, automatic line wrapping, a header with document title and date, a footer with "Page X / Y", and optional line numbers."""),
]
