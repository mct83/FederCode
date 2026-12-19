# -*- coding: utf-8 -*-
"""
FederCode 2 – Startdatei.

Start:   python federcode.py [datei]      (ohne Konsole: pythonw federcode.py)
Diese Datei bleibt absichtlich klein: Das Programm steckt im Ordner
federcode_app/ (siehe README.md). PyInstaller bekommt diese Datei als Einstieg.
"""

from federcode_app.main import main

if __name__ == "__main__":
    main()
