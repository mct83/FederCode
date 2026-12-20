# -*- coding: utf-8 -*-
"""
FederCode – Paket mit allen Programmteilen (Version 3.x).

Zweck:     Gemeinsame Konstanten (Name, Version, Autor) für alle Module.
Schnittstelle:
    APP_NAME, VERSION, AUTHOR  – werden von app.py (Fenstertitel, „Über“),
                                 settings.py (Ordnername) und packaging/ genutzt.
Regel:     JEDE Änderung zählt VERSION hoch (z. B. 2.3.0 -> 2.3.1 für Fehlerkorrekturen,
           2.4.0 für neue Funktionen). Dieselbe Nummer steht auch in
           packaging/version_info.txt, packaging/FederCode.wxs, packaging/*.spec,
           README.md und CHANGELOG.md – tests/test_version.py prüft das.
"""

APP_NAME = "FederCode"
VERSION = "3.6.0"
AUTHOR = "Sebastian Teschner"
