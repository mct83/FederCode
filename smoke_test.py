# -*- coding: utf-8 -*-
"""
Schnelltest: führt ALLE Tests aus dem Ordner tests/ aus.

Aufruf:   py smoke_test.py          (Windows; Fenster blinken kurz auf)
          xvfb-run -a python3 smoke_test.py   (Linux ohne Bildschirm)
Gleichwertig: py -m unittest discover -s tests -t .
"""
import os
import sys
import unittest

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(here)
    sys.path.insert(0, here)
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=here)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    print("SMOKE-TEST OK" if result.wasSuccessful() else "SMOKE-TEST FEHLGESCHLAGEN")
    sys.exit(0 if result.wasSuccessful() else 1)
