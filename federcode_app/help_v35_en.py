# -*- coding: utf-8 -*-
"""
help_v35_en.py – Help sections for all new features in FederCode 3.5.0 (English).

Zweck:     Extends help_en.py with 3.5.0 chapters (centered & larger dialogs,
           persistent federcode_settings.json with custom storage path, Windows DPAPI
           key encryption, PC migration export/import, English MCP system prompt &
           selectable AI response language DE/EN).
Schnittstelle:
    HELP_V35_EN – list of (id, title, text), imported by help_en.py.
"""

HELP_V35_EN = [
    ("v35_ui_storage", "Centered Dialogs & Configuration Storage Path (3.5.0)", """• Guaranteed centered dialogs: Settings (1100×700), Command Palette (900×640, Ctrl+K),
  and Help (1440×960, capped at 90% of screen size, F1) are built hidden and placed cleanly
  centered over the main window — never top-left.
• Persistent configuration file (federcode_settings.json):
  – Standalone EXE: stored right next to the FederCode executable (great for portable use).
  – MSI Installer: stored in the installation folder and automatically preserved across
    updates (MajorUpgrade). Falls back cleanly to AppData if the folder is read-only.
  – Custom storage path: under Settings → General → "Configuration storage location", you can
    pick any custom folder or restore the default at any time."""),

    ("v35_dpapi_mcp", "DPAPI Key Protection, PC Migration & AI Response Language (3.5.0)", """• Windows DPAPI encryption: All saved AI API keys, the MCP API key, and webhook tokens are
  automatically encrypted on Windows via DPAPI (crypt32.dll, dpapi:v1:…) — no plaintext keys
  are ever written to disk. Standard settings exports (.json) still never include keys/tokens.
• API key export/import for PC migration: Because DPAPI binds keys to user + PC, Settings →
  AI & MCP offers "Export API keys (PC migration) …" and "Import API keys (PC migration) …".
  The .fckeys file is password-protected with PBKDF2-HMAC-SHA256 (200,000 iterations) and
  Encrypt-then-MAC (HMAC-SHA256).
• English MCP & AI system prompt + selectable response language: The default system prompt
  is written in clear English for best model quality. Under Settings → AI & MCP, choose
  "AI response language" (German / English) to control the reply language (also overridable
  via FEDERCODE_AI_LANG)."""),
]
