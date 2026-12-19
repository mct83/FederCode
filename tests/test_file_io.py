# -*- coding: utf-8 -*-
"""Tests für file_io.py: Kodierungen, Zeilenenden, sicheres Speichern."""
import os
import tempfile
import unittest
from unittest import mock

from federcode_app import file_io


def read(path):
    with open(path, "rb") as f:
        return f.read()


class TestDecode(unittest.TestCase):
    def test_utf8(self):
        self.assertEqual(file_io.decode_bytes("Öl für Bäume".encode()), ("Öl für Bäume", "utf-8"))

    def test_utf8_bom(self):
        text, enc = file_io.decode_bytes(b"\xef\xbb\xbfHallo")
        self.assertEqual((text, enc), ("Hallo", "utf-8-sig"))

    def test_utf16_bom(self):
        for key, codec, bom in (("utf-16-le", "utf-16-le", b"\xff\xfe"),
                                ("utf-16-be", "utf-16-be", b"\xfe\xff")):
            text, enc = file_io.decode_bytes(bom + "Grüße".encode(codec))
            self.assertEqual((text, enc), ("Grüße", key))

    def test_utf16_without_bom(self):
        text, enc = file_io.decode_bytes("Hallo Welt, schöne Grüße".encode("utf-16-le"))
        self.assertEqual(enc, "utf-16-le")
        self.assertEqual(text, "Hallo Welt, schöne Grüße")

    def test_ansi(self):
        text, enc = file_io.decode_bytes("Größe 5 €".encode("cp1252"))
        self.assertEqual((text, enc), ("Größe 5 €", "cp1252"))

    def test_forced_encoding(self):
        text, enc = file_io.decode_bytes("Öl".encode(), "latin-1")
        self.assertEqual(enc, "latin-1")
        self.assertEqual(text, "Ã\x96l")


class TestNewlines(unittest.TestCase):
    def test_detect(self):
        self.assertEqual(file_io.detect_newline("a\r\nb\r\n"), ("CRLF", False))
        self.assertEqual(file_io.detect_newline("a\nb\n"), ("LF", False))
        self.assertEqual(file_io.detect_newline("a\rb\r"), ("CR", False))
        self.assertEqual(file_io.detect_newline("a\r\nb\r\nc\n"), ("CRLF", True))
        self.assertEqual(file_io.detect_newline("ohne"), (None, False))

    def test_roundtrip_keeps_line_endings(self):
        with tempfile.TemporaryDirectory() as d:
            for nl in ("\r\n", "\n", "\r"):
                p = os.path.join(d, "t.txt")
                original = f"eins{nl}zwei{nl}drei äöü{nl}".encode("cp1252")
                with open(p, "wb") as f:
                    f.write(original)
                lf = file_io.load_file(p)
                self.assertNotIn("\r", lf.text)
                data = file_io.encode_text(lf.text, lf.encoding, lf.newline)
                self.assertEqual(data, original)

    def test_new_file_default(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "leer.txt")
            open(p, "wb").close()
            self.assertEqual(file_io.load_file(p, default_newline="CRLF").newline, "CRLF")


class TestEncode(unittest.TestCase):
    def test_bom_written(self):
        self.assertEqual(file_io.encode_text("a", "utf-8-sig", "LF"), b"\xef\xbb\xbfa")
        self.assertEqual(file_io.encode_text("a\n", "utf-16-le", "CRLF"),
                         b"\xff\xfea\x00\r\x00\n\x00")

    def test_unencodable(self):
        with self.assertRaises(UnicodeEncodeError):
            file_io.encode_text("Hallo 😀", "cp1252", "LF")
        self.assertEqual(file_io.first_unencodable("ab\ncd😀", "cp1252"), (2, 3, "😀"))
        self.assertIsNone(file_io.first_unencodable("äöü€", "cp1252"))


class TestSafeWrite(unittest.TestCase):
    def test_write_and_backup(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.txt")
            file_io.safe_write(p, b"alt")
            self.assertFalse(os.path.exists(p + ".bak"))
            file_io.safe_write(p, b"neu", backup=True)
            self.assertEqual(read(p), b"neu")
            self.assertEqual(read(p + ".bak"), b"alt")
            file_io.safe_write(p, b"neuer", backup=False)
            self.assertEqual(read(p + ".bak"), b"alt")
            self.assertEqual(sorted(os.listdir(d)), ["x.txt", "x.txt.bak"])

    def test_failure_keeps_original(self):
        """Bricht das Austauschen ab, bleibt die alte Datei vollständig erhalten."""
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.txt")
            with open(p, "wb") as f:
                f.write(b"wichtiger Inhalt")
            with mock.patch("os.replace", side_effect=OSError("Platte voll")):
                with self.assertRaises(OSError):
                    file_io.safe_write(p, b"kaputt", backup=False)
            self.assertEqual(read(p), b"wichtiger Inhalt")
            self.assertEqual(os.listdir(d), ["x.txt"])  # keine Zwischendatei übrig

    def test_failure_during_write(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.txt")
            with open(p, "wb") as f:
                f.write(b"bleibt")
            with mock.patch("os.fsync", side_effect=OSError("E/A-Fehler")):
                with self.assertRaises(OSError):
                    file_io.safe_write(p, b"neu")
            self.assertEqual(read(p), b"bleibt")
            self.assertEqual(os.listdir(d), ["x.txt"])

    def test_missing_folder(self):
        with self.assertRaises(OSError):
            file_io.safe_write("/gibt/es/nicht/x.txt", b"a")


if __name__ == "__main__":
    unittest.main()
