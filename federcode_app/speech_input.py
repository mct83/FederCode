# -*- coding: utf-8 -*-
"""
speech_input.py – Diktieren per Mikrofon (nur Windows; macOS: Hinweis auf Fn-Fn-Diktat).

Zwei Wege (Einstellung speech_mode, Menü Extras → Diktat-Methode):
  "win_h" (Standard) – Windows-Spracheingabe: FederCode setzt den Cursor ins Textfeld und
      drückt per SendInput (ctypes) Win+H. Windows öffnet die Spracheingabe (Windows 10:
      „Diktat“, Windows 11: „Spracheingabe“) und tippt das Gesprochene ein. Nichts muss
      installiert werden, Sprache = Windows-Spracheinstellung, Erkennung online/offline durch
      Windows. ACHTUNG: Tk 8.6 unterstützt die moderne Text-Schnittstelle (TSF) nur teilweise;
      ob der Text ankommt, muss unter Windows ausprobiert werden (siehe Prüfliste README).
  "sapi" – klassische Windows-Spracherkennung (System.Speech, SAPI) in einem PowerShell-
      Prozess; erkannter Text wird direkt an der Cursorposition eingefügt (sicher in Tk).
      Braucht ein installiertes Spracherkennungs-Paket der Sprache (Deutsch/Englisch);
      Microsoft führt die alte Spracherkennung in Windows 11 als „veraltet“.
Ein zweites Drücken (F9 / Statusleiste „Diktat“) beendet das Diktat (bei win_h: Win+H erneut).
Schnittstelle:
    send_win_h() -> bool                   modifiers_down() -> bool   (nur Windows)
    sapi_script(sprache) -> str            sapi_command(sprache) -> list
    SapiDictation(command)  .start() .poll() -> [("ready"|"text"|"error"|"end", wert)] .stop()
Benutzt von: speech_actions.py.
"""

import base64
import ctypes
import queue
import subprocess
import sys
import threading

VK_LWIN, VK_H = 0x5B, 0x48
VK_SHIFT, VK_CONTROL, VK_MENU = 0x10, 0x11, 0x12
KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP = 0x1, 0x2
INPUT_KEYBOARD = 1


class _KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort), ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong), ("dwExtraInfo", ctypes.c_size_t)]


class _MOUSEINPUT(ctypes.Structure):   # nur, damit die Union die richtige Größe hat
    _fields_ = [("dx", ctypes.c_long), ("dy", ctypes.c_long), ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong),
                ("dwExtraInfo", ctypes.c_size_t)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("ki", _KEYBDINPUT), ("mi", _MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong), ("u", _INPUTUNION)]


def _key(vk, up=False, extended=False):
    flags = (KEYEVENTF_KEYUP if up else 0) | (KEYEVENTF_EXTENDEDKEY if extended else 0)
    return INPUT(INPUT_KEYBOARD, _INPUTUNION(ki=_KEYBDINPUT(vk, 0, flags, 0, 0)))


def win_h_inputs():
    """Win drücken, H drücken, H loslassen, Win loslassen."""
    return [_key(VK_LWIN, extended=True), _key(VK_H), _key(VK_H, up=True),
            _key(VK_LWIN, up=True, extended=True)]


def modifiers_down() -> bool:
    """Sind Strg/Umschalt/Alt noch gedrückt? (Sonst würde aus Win+H z. B. Strg+Win+H.)"""
    if sys.platform != "win32":
        return False
    get = ctypes.windll.user32.GetAsyncKeyState
    return any(get(vk) & 0x8000 for vk in (VK_SHIFT, VK_CONTROL, VK_MENU))


def send_win_h() -> bool:
    if sys.platform != "win32":
        return False
    items = win_h_inputs()
    arr = (INPUT * len(items))(*items)
    user32 = ctypes.windll.user32
    user32.SendInput.argtypes = [ctypes.c_uint, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.SendInput.restype = ctypes.c_uint
    sent = user32.SendInput(len(items), arr, ctypes.sizeof(INPUT))
    return sent == len(items)


# ------------------------------------------------------------------ SAPI
SAPI_TEMPLATE = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
try { Add-Type -AssemblyName System.Speech } catch { [Console]::Out.WriteLine('ERROR:NOSPEECH'); exit 2 }
try {
  $culture = New-Object Globalization.CultureInfo('__LANG__')
  $rec = New-Object System.Speech.Recognition.SpeechRecognitionEngine($culture)
} catch { [Console]::Out.WriteLine('ERROR:NORECOGNIZER'); exit 3 }
try { $rec.SetInputToDefaultAudioDevice() } catch { [Console]::Out.WriteLine('ERROR:NOMIC'); exit 4 }
$rec.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
[Console]::Out.WriteLine('READY'); [Console]::Out.Flush()
while ($true) {
  $r = $rec.Recognize([TimeSpan]::FromSeconds(30))
  if ($r -ne $null -and $r.Confidence -ge 0.25) {
    [Console]::Out.WriteLine('TEXT:' + $r.Text); [Console]::Out.Flush()
  }
}
"""


def sapi_script(lang: str) -> str:
    lang = lang if lang in ("de-DE", "en-US") else "de-DE"
    return SAPI_TEMPLATE.replace("__LANG__", lang)


def sapi_command(lang: str) -> list:
    encoded = base64.b64encode(sapi_script(lang).encode("utf-16-le")).decode("ascii")
    return ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
            "-EncodedCommand", encoded]


class SapiDictation:
    """Startet den Erkennungsprozess; ein Thread liest seine Ausgabe in eine Warteschlange.
    poll() wird vom Tk-Hauptthread aufgerufen (Tk ist nicht thread-sicher)."""

    def __init__(self, command: list):
        self.command = command
        self.proc = None
        self.events = queue.Queue()

    def start(self):
        flags = 0x08000000 if sys.platform == "win32" else 0     # CREATE_NO_WINDOW
        self.proc = subprocess.Popen(self.command, stdin=subprocess.DEVNULL,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     encoding="utf-8", errors="replace", creationflags=flags)
        threading.Thread(target=self._reader, args=(self.proc,), daemon=True).start()

    def _reader(self, proc):
        try:
            for line in proc.stdout:
                line = line.strip().lstrip("\ufeff")
                if line == "READY":
                    self.events.put(("ready", ""))
                elif line.startswith("TEXT:"):
                    self.events.put(("text", line[5:].strip()))
                elif line.startswith("ERROR:"):
                    self.events.put(("error", line[6:].strip()))
        except (OSError, ValueError):
            pass
        finally:
            proc.stdout.close()
        self.events.put(("end", proc.wait()))

    def poll(self) -> list:
        out = []
        while True:
            try:
                out.append(self.events.get_nowait())
            except queue.Empty:
                return out

    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def stop(self):
        if self.running:
            try:
                self.proc.terminate()
            except OSError:
                pass
