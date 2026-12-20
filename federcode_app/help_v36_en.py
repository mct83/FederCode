# -*- coding: utf-8 -*-
"""
help_v36_en.py – Help sections for all new features in FederCode 3.6.0 (English).

Zweck:     Extends help_en.py with the 3.6.0 chapters (session restore off by default,
           dedicated Window Sizes settings tab with auto-remember, and large HTML/code
           file performance optimizations).
Schnittstelle:
    HELP_V36_EN – list of (id, title, text), imported by help_en.py.
"""

HELP_V36_EN = [
    ("v36_windows_perf", "Window Sizes, Startup Session & Performance (3.6.0)", """• Session restore OFF by default:
  FederCode now starts cleanly with a fresh tab instead of automatically reopening the last
  session. You can re-enable it anytime under Settings → General (“Restore last session on
  startup”). While disabled, no old file paths are stored on exit.
• New “Window Sizes” tab (Settings → Window Sizes):
  Freely configure Width × Height (in pixels) for Settings (1100×760), Help & Changelog
  (1440×960), Command Palette (960×680), AI Chat (1000×740), and AI Result (920×680).
  With “Automatically remember resized dialog sizes on close”, manually resized dialogs are
  persisted to federcode_settings.json automatically (capped at 90% of screen size, centered).
• Performance for large HTML & code files (e.g. 156 KB+):
  – Viewport syntax highlighting now activates at ~35 KB (visible area ± 120 lines).
  – Long-line protection caps lexing of ultra-long/minified lines (> 4,000 chars) so
    surrounding lines stay highlighted instantly without freezing.
  – Adaptive debouncing, per-version word-count caching, viewport link scanning, and
    targeted bracket/tag matching keep typing and scrolling smooth."""),
]
