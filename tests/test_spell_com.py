# -*- coding: utf-8 -*-
"""
test_spell_com.py – COM-Anbindung der Windows-Rechtschreibprüfung OHNE Windows prüfen.

Idee: Es werden falsche („gefälschte“) COM-Objekte im Speicher gebaut – echte Methodentabellen
(vtables) mit ctypes-Rückruffunktionen in genau der Reihenfolge aus dem Windows-Header
spellcheck.h / objidl.h (Listen unten). Ruft spell_com.py eine falsche Methodennummer auf,
landet der Aufruf bei der falschen Funktion und der Test schlägt fehl. Außerdem wird geprüft:
jedes Objekt wird freigegeben (Release), jeder COM-Text mit CoTaskMemFree freigegeben, und
UTF-16-Positionen (Emoji = 2 Einheiten) werden richtig umgerechnet.
"""
import ctypes
import unittest
from ctypes import POINTER, c_int, c_long, c_uint32, c_void_p, c_wchar_p
from unittest import mock

from federcode_app import spell_com

IUNK = ["QueryInterface", "AddRef", "Release"]
HEADER = {   # Reihenfolge wie im Header (Quelle siehe spell_com.py)
    "factory": IUNK + ["get_SupportedLanguages", "IsSupported", "CreateSpellChecker"],
    "checker": IUNK + ["get_LanguageTag", "Check", "Suggest", "Add", "Ignore", "AutoCorrect",
                       "GetOptionValue", "get_OptionIds", "get_Id", "get_LocalizedName",
                       "add_SpellCheckerChanged", "remove_SpellCheckerChanged",
                       "GetOptionDescription", "ComprehensiveCheck"],
    "enum_err": IUNK + ["Next"],
    "error": IUNK + ["get_StartIndex", "get_Length", "get_CorrectiveAction", "get_Replacement"],
    "enum_str": IUNK + ["Next", "Skip", "Reset", "Clone"],
}
E_NOTIMPL = -2147467263
F = spell_com._FUNCTYPE


def u16(text, i):
    return len(text[:i].encode("utf-16-le")) // 2


def put_ptr(out, value):
    ctypes.cast(out, POINTER(c_void_p))[0] = value


class FakeCom:
    """Baut Objekte mit vtables; zählt Aufrufe, Referenzen und freigegebene Texte."""

    def __init__(self):
        self.calls, self.keep, self.refs, self.strings, self.freed = [], [], {}, set(), set()
        self.wrong = {"Tesst": (1, ""), "Fehlr": (2, "Fehler")}

    def string(self, text):
        buf = ctypes.create_unicode_buffer(text)
        self.keep.append(buf)
        self.strings.add(ctypes.addressof(buf))
        return ctypes.addressof(buf)

    def make(self, kind, impl):
        funcs = []
        for name in HEADER[kind]:
            if name == "Release":
                func = F(c_long, c_void_p)(lambda this, k=kind: self._release(this))
            elif name in impl:
                proto, py = impl[name]
                func = F(c_long, c_void_p, *proto)(
                    lambda this, *a, n=name, p=py, k=kind: (self.calls.append(f"{k}.{n}"),
                                                            p(*a))[1])
            else:
                func = F(c_long, c_void_p)(
                    lambda this, n=name, k=kind: (self.calls.append(f"{k}.{n}!"), E_NOTIMPL)[1])
            funcs.append(func)
        vtbl = (c_void_p * len(funcs))(*[ctypes.cast(f, c_void_p).value for f in funcs])
        obj = c_void_p(ctypes.addressof(vtbl))
        self.keep += [funcs, vtbl, obj]
        addr = ctypes.addressof(obj)
        self.refs[addr] = 1
        return addr

    def _release(self, this):
        self.refs[this] -= 1
        return self.refs[this]

    # --- Objekte
    def enum_str(self, words):
        items = list(words)

        def nxt(celt, rgelt, fetched):
            if not items:
                ctypes.cast(fetched, POINTER(c_uint32))[0] = 0
                return 1
            put_ptr(rgelt, self.string(items.pop(0)))
            ctypes.cast(fetched, POINTER(c_uint32))[0] = 1
            return 0
        return self.make("enum_str", {"Next": ((c_uint32, c_void_p, c_void_p), nxt)})

    def error(self, start, length, action, repl):
        def u32(v):
            return ((c_void_p,), lambda out: (ctypes.cast(out, POINTER(c_uint32)).__setitem__(0, v), 0)[1])
        return self.make("error", {
            "get_StartIndex": u32(start), "get_Length": u32(length),
            "get_CorrectiveAction": ((c_void_p,), lambda out: (
                ctypes.cast(out, POINTER(c_int)).__setitem__(0, action), 0)[1]),
            "get_Replacement": ((c_void_p,), lambda out: (put_ptr(out, self.string(repl)), 0)[1]),
        })

    def check(self, text, out):
        errs = []
        for word, (action, repl) in self.wrong.items():
            i = text.find(word)
            if i >= 0:
                errs.append(self.error(u16(text, i), u16(text, i + len(word)) - u16(text, i),
                                       action, repl))

        def nxt(out2):
            if not errs:
                put_ptr(out2, None)
                return 1
            put_ptr(out2, errs.pop(0))
            return 0
        put_ptr(out, self.make("enum_err", {"Next": ((c_void_p,), nxt)}))
        return 0

    def checker(self):
        return self.make("checker", {
            "Check": ((c_wchar_p, c_void_p), self.check),
            "Suggest": ((c_wchar_p, c_void_p),
                        lambda w, out: (put_ptr(out, self.enum_str(["Test", "Tests"])), 0)[1]),
            "Add": ((c_wchar_p,), lambda w: (self.calls.append("add:" + w), 0)[1]),
            "Ignore": ((c_wchar_p,), lambda w: (self.calls.append("ignore:" + w), 0)[1]),
        })

    def factory(self):
        return self.make("factory", {
            "get_SupportedLanguages": ((c_void_p,), lambda out: (
                put_ptr(out, self.enum_str(["de-DE", "en-US"])), 0)[1]),
            "IsSupported": ((c_wchar_p, c_void_p), lambda lang, out: (
                ctypes.cast(out, POINTER(c_int)).__setitem__(0, int(lang in ("de-DE", "en-US"))),
                0)[1]),
            "CreateSpellChecker": ((c_wchar_p, c_void_p), lambda lang, out: (
                put_ptr(out, self.checker()), 0)[1]),
        })

    # --- ole32-Ersatz
    def ole32(self):
        ole = mock.Mock()
        ole.CoInitializeEx.return_value = 0

        def create(clsid, outer, ctx, iid, out):
            self.calls.append(("create", str(bytes(clsid._obj).hex()), str(bytes(iid._obj).hex())))
            out._obj.value = self.factory()
            return 0
        ole.CoCreateInstance.side_effect = create
        ole.CoTaskMemFree.side_effect = lambda p: self.freed.add(p.value)
        return ole


class TestSpellCom(unittest.TestCase):
    def setUp(self):
        self.fake = FakeCom()
        self.patches = [mock.patch.object(spell_com, "IS_WIN", True),
                        mock.patch.object(spell_com, "_ole32", self.fake.ole32)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def assert_all_released(self):
        self.assertTrue(all(n == 0 for n in self.fake.refs.values()), self.fake.refs)
        self.assertEqual(self.fake.strings, self.fake.freed, "CoTaskMemFree fehlt")

    def test_guids(self):
        g = spell_com.guid(spell_com.IID_FACTORY)
        self.assertEqual(g.Data1, 0x8E018A9D)
        self.assertEqual(g.Data2, 0x2415)
        self.assertEqual(bytes(g.Data4).hex(), "bf08794ea61f94bb")
        self.assertEqual(ctypes.sizeof(spell_com.GUID), 16)

    def test_check_uses_header_order_and_frees_everything(self):
        sc = spell_com.WinSpellChecker("de-DE")
        text = "😀 Das ist ein Tesst und ein Fehlr."
        hits = sc.check(text)
        self.assertEqual([text[s:s + n] for s, n, _a, _r in hits], ["Tesst", "Fehlr"])
        self.assertEqual([(a, r) for _s, _n, a, r in hits], [(1, ""), (2, "Fehler")])
        self.assertEqual(sc.suggest("Tesst"), ["Test", "Tests"])
        sc.add("FederCode")
        sc.ignore("Basti")
        sc.close()
        self.assertNotIn(True, [c.endswith("!") for c in self.fake.calls if isinstance(c, str)],
                         f"falsche Methode aufgerufen: {self.fake.calls}")
        for name in ("factory.IsSupported", "factory.CreateSpellChecker", "checker.Check",
                     "enum_err.Next", "error.get_StartIndex", "error.get_Length",
                     "error.get_CorrectiveAction", "error.get_Replacement", "checker.Suggest",
                     "enum_str.Next", "add:FederCode", "ignore:Basti"):
            self.assertIn(name, self.fake.calls)
        self.assert_all_released()

    def test_unsupported_language(self):
        with self.assertRaises(spell_com.ComError):
            spell_com.WinSpellChecker("fr-FR")
        self.assert_all_released()

    def test_supported_languages(self):
        self.assertEqual(spell_com.supported_languages(), ["de-DE", "en-US"])
        self.assert_all_released()

    def test_failed_hresult_raises(self):
        sc = spell_com.WinSpellChecker("en-US")
        with self.assertRaises(spell_com.ComError) as cm:
            spell_com._call(sc._obj, 8, (c_wchar_p, c_wchar_p), "a", "b", what="AutoCorrect")
        self.assertEqual(cm.exception.hr, E_NOTIMPL)
        sc.close()

    def test_utf16_map(self):
        self.assertEqual(spell_com.utf16_to_py_map("ab"), [0, 1, 2])
        self.assertEqual(spell_com.utf16_to_py_map("a😀b"), [0, 1, 1, 2, 3])


class TestNotWindows(unittest.TestCase):
    def test_raises_cleanly_without_windows(self):
        with mock.patch.object(spell_com, "IS_WIN", False):
            with self.assertRaises(OSError):
                spell_com.WinSpellChecker("de-DE")


if __name__ == "__main__":
    unittest.main()
