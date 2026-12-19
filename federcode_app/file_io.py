# -*- coding: utf-8 -*-
"""
file_io.py – Dateien lesen und sicher schreiben (ohne GUI, voll testbar).

Zweck:
  * Kodierung erkennen: UTF-8, UTF-8 mit BOM, UTF-16 LE/BE (mit BOM),
    ANSI (Windows-1252), Latin-1 als letzte Rückfalloption.
  * Zeilenenden erkennen (CRLF / LF / CR) und beim Speichern wiederherstellen.
    Im Editor wird intern IMMER nur "\\n" benutzt.
  * Sicheres Speichern: erst Zwischendatei im selben Ordner schreiben,
    fsync, optional .bak anlegen, dann per os.replace austauschen.
    Bricht etwas ab, bleibt die Originaldatei unverändert.

Schnittstelle (benutzt von file_actions.py):
    ENCODINGS                      – Schlüssel -> (Python-Codec, BOM, Anzeigename)
    NEWLINES                       – "CRLF"/"LF"/"CR" -> Zeichenfolge
    LoadedFile                     – Ergebnis von load_file()
    load_file(pfad) -> LoadedFile
    decode_bytes(daten, kodierung=None) -> (text, kodierung)
    detect_newline(roher_text) -> ("CRLF"|"LF"|"CR", gemischt: bool)
    encode_text(text, kodierung, zeilenende) -> bytes   (wirft UnicodeEncodeError)
    first_unencodable(text, kodierung) -> (zeile, spalte, zeichen) | None
    safe_write(pfad, daten, backup=True)                (wirft OSError)
"""

import os
import shutil
import tempfile
from dataclasses import dataclass

# Schlüssel: (Python-Codec ohne BOM, BOM-Bytes, Anzeigename in Statusleiste/Menü)
ENCODINGS = {
    "utf-8": ("utf-8", b"", "UTF-8"),
    "utf-8-sig": ("utf-8", b"\xef\xbb\xbf", "UTF-8 mit BOM"),
    "utf-16-le": ("utf-16-le", b"\xff\xfe", "UTF-16 LE"),
    "utf-16-be": ("utf-16-be", b"\xfe\xff", "UTF-16 BE"),
    "cp1252": ("cp1252", b"", "ANSI (Windows-1252)"),
    "latin-1": ("latin-1", b"", "ISO-8859-1 (Latin-1)"),
}

NEWLINES = {"CRLF": "\r\n", "LF": "\n", "CR": "\r"}


@dataclass
class LoadedFile:
    text: str             # Inhalt mit "\n" als einzigem Zeilenende
    encoding: str         # Schlüssel aus ENCODINGS
    newline: str          # "CRLF", "LF" oder "CR"
    mixed_newlines: bool  # True, wenn die Datei verschiedene Zeilenenden hatte
    had_nul: bool         # True bei NUL-Bytes (vermutlich Binärdatei)


def _looks_like_utf16(data: bytes):
    """UTF-16 ohne BOM grob erkennen: viele NUL-Bytes auf geraden/ungeraden Stellen."""
    sample = data[:4096]
    if len(sample) < 4:
        return None
    even = sample[0::2].count(0)
    odd = sample[1::2].count(0)
    half = len(sample) // 2
    if odd > half * 0.4 and even < half * 0.05:
        return "utf-16-le"
    if even > half * 0.4 and odd < half * 0.05:
        return "utf-16-be"
    return None


def decode_bytes(data: bytes, encoding: str | None = None):
    """Bytes in Text umwandeln. Ohne Vorgabe wird die Kodierung erkannt."""
    if encoding is None:
        for key in ("utf-8-sig", "utf-16-le", "utf-16-be"):
            bom = ENCODINGS[key][1]
            if data.startswith(bom):
                encoding = key
                break
    if encoding is None:
        encoding = _looks_like_utf16(data)
    if encoding is None:
        for key in ("utf-8", "cp1252"):
            try:
                data.decode(ENCODINGS[key][0])
                encoding = key
                break
            except UnicodeDecodeError:
                pass
    if encoding is None:
        encoding = "latin-1"  # kann jedes Byte darstellen
    codec, bom, _label = ENCODINGS[encoding]
    if bom and data.startswith(bom):
        data = data[len(bom):]
    return data.decode(codec, errors="replace"), encoding


def detect_newline(raw: str):
    """Häufigstes Zeilenende ermitteln. Ohne Zeilenumbruch -> (None, False)."""
    crlf = raw.count("\r\n")
    lf = raw.count("\n") - crlf
    cr = raw.count("\r") - crlf
    counts = {"CRLF": crlf, "LF": lf, "CR": cr}
    used = [k for k, v in counts.items() if v]
    if not used:
        return None, False
    best = max(used, key=lambda k: counts[k])
    return best, len(used) > 1


def normalize_newlines(raw: str) -> str:
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def load_file(path: str, encoding: str | None = None,
              default_newline: str = "CRLF") -> LoadedFile:
    """Datei lesen (wirft OSError). encoding=None -> automatisch erkennen."""
    with open(path, "rb") as f:
        data = f.read()
    text, enc = decode_bytes(data, encoding)
    newline, mixed = detect_newline(text)
    had_nul = "\x00" in text
    return LoadedFile(normalize_newlines(text), enc, newline or default_newline,
                      mixed, had_nul)


def encode_text(text: str, encoding: str, newline: str) -> bytes:
    """Editor-Text in Bytes für die Datei umwandeln (wirft UnicodeEncodeError)."""
    codec, bom, _label = ENCODINGS[encoding]
    raw = text.replace("\n", NEWLINES[newline]) if newline != "LF" else text
    return bom + raw.encode(codec, errors="strict")


def first_unencodable(text: str, encoding: str):
    """Erstes Zeichen finden, das die Kodierung nicht kann -> (zeile, spalte, zeichen)."""
    codec = ENCODINGS[encoding][0]
    try:
        text.encode(codec)
        return None
    except UnicodeEncodeError as e:
        before = text[: e.start]
        line = before.count("\n") + 1
        col = e.start - (before.rfind("\n") + 1) + 1
        return line, col, text[e.start]


def safe_write(path: str, data: bytes, backup: bool = True) -> None:
    """Atomar speichern. Bei jedem Fehler bleibt die alte Datei, wie sie war."""
    path = os.path.abspath(path)
    folder = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix="." + os.path.basename(path) + ".",
                               suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(path):
            try:
                shutil.copymode(path, tmp)  # Dateirechte übernehmen
            except OSError:
                pass
            if backup:
                shutil.copy2(path, path + ".bak")
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
