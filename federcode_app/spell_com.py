# -*- coding: utf-8 -*-
"""
spell_com.py – Windows-Rechtschreibprüfung (ISpellChecker, ab Windows 8) direkt über ctypes.

Warum ctypes und nicht „comtypes“/„pywin32“? Nur Standardbibliothek. Dafür werden die
COM-Methoden über ihre Nummer in der Methodentabelle (vtable) aufgerufen. Eine falsche Nummer
ruft die falsche Funktion auf und kann den Prozess HART beenden (kein Python-Fehler).
Darum: 1. Nummern NUR aus dem Header übernehmen, 2. vor der ersten Benutzung läuft ein
Selbsttest in einem eigenen Prozess (spell_selftest.py).

VTABLE-QUELLEN (Reihenfolge der Methoden = Reihenfolge im C-Header, NICHT die alphabetische
Reihenfolge der Microsoft-Doku):
    Windows SDK  um/spellcheck.h  (MIDL-generiert aus spellcheck.idl), geprüft gegen
    mingw-w64-headers/include/spellcheck.idl und spellcheck.h (Struct ...Vtbl).
    IEnumString: Windows SDK um/objidl.h (IEnumStringVtbl).
    Jede Schnittstelle erbt von IUnknown: 0 QueryInterface, 1 AddRef, 2 Release.
    ISpellCheckerFactory {8E018A9D-2415-4677-BF08-794EA61F94BB}
        3 get_SupportedLanguages(IEnumString**)  4 IsSupported(LPCWSTR, BOOL*)
        5 CreateSpellChecker(LPCWSTR, ISpellChecker**)
    ISpellChecker {B6FD0B71-E2BC-4653-8D05-F197E412770B}
        3 get_LanguageTag(LPWSTR*)  4 Check(LPCWSTR, IEnumSpellingError**)
        5 Suggest(LPCWSTR, IEnumString**)  6 Add(LPCWSTR)  7 Ignore(LPCWSTR)
        (8 AutoCorrect … 16 ComprehensiveCheck – hier nicht benutzt)
    IEnumSpellingError {803E3BD4-2828-4410-8290-418D1D73C762}
        3 Next(ISpellingError**)  -> S_OK = ein Fehler, S_FALSE (1) = keine weiteren
    ISpellingError {B7C82D61-FBE8-4B47-9B27-6C0D2E0DE0A3}
        3 get_StartIndex(ULONG*)  4 get_Length(ULONG*)
        5 get_CorrectiveAction(CORRECTIVE_ACTION*)  6 get_Replacement(LPWSTR*)
    IEnumString (objidl.h)
        3 Next(ULONG celt, LPOLESTR* rgelt, ULONG* pceltFetched)  4 Skip  5 Reset  6 Clone
    CLSID SpellCheckerFactory {7AB36653-1796-484B-BDFA-E74F1DB7C1DC}, CLSCTX_INPROC_SERVER.
Speicher: Von COM gelieferte Texte (LPWSTR) gibt CoTaskMemFree frei; jede Schnittstelle wird
mit Release (Nummer 2) freigegeben. StartIndex/Length zählen UTF-16-Einheiten (Emojis = 2)
und werden mit utf16_to_py_map() in Python-Positionen umgerechnet.

Schnittstelle:
    WinSpellChecker(sprache)  .check(text) -> [(start, länge, aktion, ersatz)]  (Python-Positionen)
                              .suggest(wort) -> [str]  .add(wort)  .ignore(wort)  .close()
    supported_languages() -> [str]     utf16_to_py_map(text) -> list   (ohne Windows testbar)
    ComError(hresult)                  nur unter Windows benutzbar (sonst OSError beim Erzeugen)
"""

import ctypes
import sys
import uuid
from ctypes import POINTER, byref, c_int, c_long, c_uint32, c_void_p, c_wchar_p

IS_WIN = sys.platform == "win32"
_FUNCTYPE = getattr(ctypes, "WINFUNCTYPE", ctypes.CFUNCTYPE)   # stdcall unter Windows

CLSID_FACTORY = "7AB36653-1796-484B-BDFA-E74F1DB7C1DC"
IID_FACTORY = "8E018A9D-2415-4677-BF08-794EA61F94BB"
# vtable-Nummern (siehe Quellen oben)
RELEASE = 2
F_SUPPORTED_LANGS, F_IS_SUPPORTED, F_CREATE = 3, 4, 5
C_CHECK, C_SUGGEST, C_ADD, C_IGNORE = 4, 5, 6, 7
E_NEXT = 3
ERR_START, ERR_LENGTH, ERR_ACTION, ERR_REPLACEMENT = 3, 4, 5, 6
S_NEXT = 3
S_OK, S_FALSE = 0, 1
RPC_E_CHANGED_MODE = -2147417850       # 0x80010106: COM schon in anderem Modus – in Ordnung
COINIT_APARTMENTTHREADED, CLSCTX_INPROC_SERVER = 0x2, 0x1
MAX_ITEMS = 5000                       # Schutz gegen Endlosschleifen


class ComError(OSError):
    def __init__(self, hr, what=""):
        super().__init__(f"COM-Fehler 0x{hr & 0xFFFFFFFF:08X} {what}".strip())
        self.hr = hr


class GUID(ctypes.Structure):
    _fields_ = [("Data1", c_uint32), ("Data2", ctypes.c_uint16), ("Data3", ctypes.c_uint16),
                ("Data4", ctypes.c_uint8 * 8)]


def guid(text: str) -> GUID:
    return GUID.from_buffer_copy(uuid.UUID(text).bytes_le)


def utf16_to_py_map(text: str) -> list:
    """Liste: UTF-16-Position -> Python-Position (Länge len16+1). Ohne Emojis: Identität."""
    out = []
    for i, ch in enumerate(text):
        out.append(i)
        if ch > "\uffff":
            out.append(i)          # zweite Hälfte des Ersatzpaars
    out.append(len(text))
    return out


def _ole32():
    ole = ctypes.windll.ole32
    ole.CoInitializeEx.argtypes = [c_void_p, ctypes.c_ulong]
    ole.CoInitializeEx.restype = c_long
    ole.CoCreateInstance.argtypes = [POINTER(GUID), c_void_p, ctypes.c_ulong, POINTER(GUID),
                                     POINTER(c_void_p)]
    ole.CoCreateInstance.restype = c_long
    ole.CoTaskMemFree.argtypes = [c_void_p]
    ole.CoTaskMemFree.restype = None
    return ole


def _call(obj, index, argtypes, *args, what=""):
    """COM-Methode Nummer `index` von `obj` (c_void_p) aufrufen; Fehler-HRESULT -> ComError."""
    if not obj or not obj.value:
        raise ComError(-1, f"{what}: kein Objekt")
    vtbl = ctypes.cast(obj, POINTER(POINTER(c_void_p)))[0]
    func = _FUNCTYPE(c_long, c_void_p, *argtypes)(vtbl[index])
    hr = func(obj, *args)
    if hr < 0:
        raise ComError(hr, what)
    return hr


def _release(obj):
    if obj and obj.value:
        vtbl = ctypes.cast(obj, POINTER(POINTER(c_void_p)))[0]
        _FUNCTYPE(ctypes.c_ulong, c_void_p)(vtbl[RELEASE])(obj)
        obj.value = None


def _take_string(ole, ptr) -> str:
    """LPWSTR von COM lesen und mit CoTaskMemFree freigeben."""
    if not ptr.value:
        return ""
    try:
        return ctypes.wstring_at(ptr.value)
    finally:
        ole.CoTaskMemFree(ptr)


def _read_enum_string(ole, enum) -> list:
    words = []
    try:
        for _ in range(MAX_ITEMS):
            item, fetched = c_void_p(), c_uint32(0)
            hr = _call(enum, S_NEXT, (c_uint32, POINTER(c_void_p), POINTER(c_uint32)),
                       1, byref(item), byref(fetched), what="IEnumString.Next")
            if hr != S_OK or fetched.value == 0:
                break
            words.append(_take_string(ole, item))
    finally:
        _release(enum)
    return words


def _init_com():
    if not IS_WIN:
        raise OSError("Windows-Rechtschreibprüfung gibt es nur unter Windows")
    ole = _ole32()
    hr = ole.CoInitializeEx(None, COINIT_APARTMENTTHREADED)
    if hr < 0 and hr != RPC_E_CHANGED_MODE:
        raise ComError(hr, "CoInitializeEx")
    return ole


def _factory(ole) -> c_void_p:
    fac = c_void_p()
    hr = ole.CoCreateInstance(byref(guid(CLSID_FACTORY)), None, CLSCTX_INPROC_SERVER,
                              byref(guid(IID_FACTORY)), byref(fac))
    if hr < 0:
        raise ComError(hr, "CoCreateInstance(SpellCheckerFactory)")
    return fac


def supported_languages() -> list:
    ole = _init_com()
    fac = _factory(ole)
    try:
        enum = c_void_p()
        _call(fac, F_SUPPORTED_LANGS, (POINTER(c_void_p),), byref(enum),
              what="get_SupportedLanguages")
        return _read_enum_string(ole, enum)
    finally:
        _release(fac)


class WinSpellChecker:
    def __init__(self, language: str):
        self.language = language
        self._ole = _init_com()
        self._obj = c_void_p()
        fac = _factory(self._ole)
        try:
            ok = c_int(0)
            _call(fac, F_IS_SUPPORTED, (c_wchar_p, POINTER(c_int)), language, byref(ok),
                  what="IsSupported")
            if not ok.value:
                raise ComError(-1, f"Sprache {language} nicht installiert")
            _call(fac, F_CREATE, (c_wchar_p, POINTER(c_void_p)), language, byref(self._obj),
                  what="CreateSpellChecker")
        finally:
            _release(fac)

    def check(self, text: str) -> list:
        text = text.replace("\x00", " ")
        enum = c_void_p()
        _call(self._obj, C_CHECK, (c_wchar_p, POINTER(c_void_p)), text, byref(enum),
              what="Check")
        pos = utf16_to_py_map(text)
        found = []
        try:
            for _ in range(MAX_ITEMS):
                err = c_void_p()
                hr = _call(enum, E_NEXT, (POINTER(c_void_p),), byref(err), what="Next")
                if hr != S_OK or not err.value:
                    break
                try:
                    start, length, action = c_uint32(), c_uint32(), c_int()
                    _call(err, ERR_START, (POINTER(c_uint32),), byref(start), what="StartIndex")
                    _call(err, ERR_LENGTH, (POINTER(c_uint32),), byref(length), what="Length")
                    _call(err, ERR_ACTION, (POINTER(c_int),), byref(action), what="Action")
                    repl = ""
                    if action.value == 2:      # CORRECTIVE_ACTION_REPLACE
                        p = c_void_p()
                        _call(err, ERR_REPLACEMENT, (POINTER(c_void_p),), byref(p),
                              what="Replacement")
                        repl = _take_string(self._ole, p)
                finally:
                    _release(err)
                s16, e16 = start.value, start.value + length.value
                if e16 < len(pos):
                    found.append((pos[s16], pos[e16] - pos[s16], action.value, repl))
        finally:
            _release(enum)
        return found

    def suggest(self, word: str) -> list:
        enum = c_void_p()
        _call(self._obj, C_SUGGEST, (c_wchar_p, POINTER(c_void_p)), word, byref(enum),
              what="Suggest")
        return _read_enum_string(self._ole, enum)

    def add(self, word: str):
        _call(self._obj, C_ADD, (c_wchar_p,), word, what="Add")

    def ignore(self, word: str):
        _call(self._obj, C_IGNORE, (c_wchar_p,), word, what="Ignore")

    def close(self):
        _release(self._obj)
