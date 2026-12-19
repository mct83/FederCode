# -*- coding: utf-8 -*-
"""
help_v34_en.py – Help sections for all new features in FederCode 3.4.0 (English).

Zweck:     Extends help_en.py with the 3.4.0 chapters (AI Chat & Always on Top,
           Tab Mode, clickable Code-Folding arrows, Windows System Theme, Right-Click
           Online Search, and detailed Plug-ins & External Tools guides).
Schnittstelle:
    HELP_V34_EN – list of (id, title, body), imported by help_en.py.
"""

HELP_V34_EN = [
    ("v34_ai_chat", "AI Chat & Window Ergonomics (3.4.0)", """• Interactive AI Chat (Ctrl+Alt+C or Tools → AI Assistant → Open AI Chat …):
  Have multi-turn conversations with full chat history in one resizable window.
• Editor context: With “Include current editor text as context”, the AI automatically sees
  your current selection (or the whole document).
• Apply straight to the editor: Click “Replace all text”, “Replace selection”, “Insert at
  cursor” (all undoable with Ctrl+Z) or “Compare as diff” to inspect changes side by side.
• Always on top: Toggle “Always on top” at the bottom of the AI Chat and AI Result windows.
• Larger, centered dialogs: Settings (860×680), Help (980×720), MCP Configuration (840×620)
  and AI windows open centered on screen and can be freely resized."""),

    ("v34_tabs_fold_theme", "Tab Mode, Folding Arrows & System Theme (3.4.0)", """• Enable / disable Tab Mode (View → Enable tab mode or Settings → Tabs & Files):
  – ON (default): File → New (Ctrl+N) and File → Open (Ctrl+O) open real new tabs instead of
    overwriting the active tab. An empty, unnamed tab is reused; already open files jump to
    their existing tab.
  – OFF: Pure single-window mode without a tab bar (New/Open replace the active document).
• Clickable Code-Folding arrows (▾ / ▸): In Python and JSON files, small arrows appear next
  to foldable blocks in the gutter – click once to collapse or expand. Toggle independently
  under Settings → Editor.
• Windows System Theme & native titlebar: Choose “Windows System (Auto)” under View → Theme
  or Settings → General to follow the OS light/dark mode automatically. On Windows 10/11,
  the native window titlebar also adapts automatically to dark and light themes."""),

    ("v34_search_plugins", "Online Search, Plug-ins & External Tools (3.4.0)", """• Right-click → Online search: Select text (or place the cursor on a word) and pick
  “Online search” from the context menu (also in Tools and the Command Palette Ctrl+K).
• Configure search engine: Under Settings → Web & Plug-ins choose Google (default),
  DuckDuckGo, Bing, Ecosia, Startpage or a custom URL template with {query}.
• Writing plug-ins: Any .py file in the plug-ins folder defining register(api) is loaded
  automatically. Click “Plug-in Help & Guide” in Settings → Web & Plug-ins for a complete
  minimal example and API reference.
• External Tools: In Tools → External Tools → Manage external tools …, click “Help & Examples”
  for all placeholders ({file}, {dir}, {filename}, {stem}, {line}, {selection}), the 4 output
  modes and ready-to-use Windows & macOS commands."""),
]
