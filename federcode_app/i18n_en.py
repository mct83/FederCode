# -*- coding: utf-8 -*-
"""
i18n_en.py – Englisches Wörterbuch (aus drei Teilmodulen + 3.0.0 zusammengesetzt).

Zweck:     Führt UI-Texte (i18n_en_ui.py), Meldungen (i18n_en_msgs.py),
           Rechtschreibung/Diktat (i18n_en_speech.py) und 3.0.0-Texte (i18n_en_v3.py)
           zu einem Wörterbuch EN zusammen.
Schnittstelle:
    EN  – dict[str, str] (deutscher Text -> englischer Text), geladen von i18n.py.
"""

from .i18n_en_msgs import EN_MSGS
from .i18n_en_speech import EN_SPEECH
from .i18n_en_ui import EN_UI
from .i18n_en_v3 import EN_V3
from .i18n_en_v33 import EN_V33
from .i18n_en_v34 import EN_V34
from .i18n_en_v35 import EN_V35
from .i18n_en_v36 import EN_V36

EN = {**EN_UI, **EN_MSGS, **EN_SPEECH, **EN_V3, **EN_V33, **EN_V34, **EN_V35, **EN_V36}
