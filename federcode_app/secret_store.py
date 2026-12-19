# -*- coding: utf-8 -*-
"""
secret_store.py – Windows-DPAPI-Verschlüsselung für API-Schlüssel & Tokens (3.5.0).

Zweck:     Verschlüsselt KI-API-Keys, MCP-API-Keys und Webhook-Tokens beim Speichern
           unter Windows über crypt32.dll (CryptProtectData / CryptUnprotectData,
           CRYPTPROTECT_UI_FORBIDDEN = 0x01) und entschlüsselt sie transparent beim
           Laden. Legacy-Klartextwerte werden gelesen und beim nächsten Speichern
           automatisch geschützt. 100 % Python-Standardbibliothek.
Schnittstelle:
    DPAPI_PREFIX, TOP_LEVEL_SECRET_KEYS
    dpapi_available() -> bool
    is_protected(value) -> bool
    protect_secret(plaintext) -> str
    unprotect_secret(stored) -> str
    encrypt_settings_secrets(settings) -> dict
    decrypt_settings_secrets(settings) -> dict
    extract_secrets(settings) -> dict
    apply_secrets(settings, secrets) -> dict
Benutzt von: settings.py, key_migration.py, settings_tab_v35.py.
"""

import base64
import copy
import ctypes
import sys

DPAPI_PREFIX = "dpapi:v1:"
CRYPTPROTECT_UI_FORBIDDEN = 0x01
TOP_LEVEL_SECRET_KEYS = ("mcp_api_key", "webhook_token", "webhook_listener_token")

# Optionaler Test-Hook (Tuple aus (protect_bytes_fn, unprotect_bytes_fn))
_DPAPI_BACKEND = None


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [
        ("cbData", ctypes.c_uint32),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    ]


def _win32_crypt_funcs():
    """Lädt CryptProtectData, CryptUnprotectData und LocalFree aus Windows-DLLs."""
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    p_blob = ctypes.POINTER(_DATA_BLOB)

    crypt32.CryptProtectData.argtypes = [
        p_blob, ctypes.c_wchar_p, p_blob, ctypes.c_void_p,
        ctypes.c_void_p, ctypes.c_uint32, p_blob,
    ]
    crypt32.CryptProtectData.restype = ctypes.c_int

    crypt32.CryptUnprotectData.argtypes = [
        p_blob, ctypes.c_void_p, p_blob, ctypes.c_void_p,
        ctypes.c_void_p, ctypes.c_uint32, p_blob,
    ]
    crypt32.CryptUnprotectData.restype = ctypes.c_int

    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    kernel32.LocalFree.restype = ctypes.c_void_p
    return crypt32, kernel32


def _win32_protect_bytes(raw: bytes) -> bytes:
    crypt32, kernel32 = _win32_crypt_funcs()
    buf = ctypes.create_string_buffer(raw, len(raw))
    blob_in = _DATA_BLOB(len(raw), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    blob_out = _DATA_BLOB()
    ok = crypt32.CryptProtectData(
        ctypes.byref(blob_in), "FederCodeSecret", None, None, None,
        CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(blob_out),
    )
    if not ok:
        raise OSError("CryptProtectData fehlgeschlagen.")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        if blob_out.pbData:
            kernel32.LocalFree(blob_out.pbData)


def _win32_unprotect_bytes(blob: bytes) -> bytes:
    crypt32, kernel32 = _win32_crypt_funcs()
    buf = ctypes.create_string_buffer(blob, len(blob))
    blob_in = _DATA_BLOB(len(blob), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    blob_out = _DATA_BLOB()
    ok = crypt32.CryptUnprotectData(
        ctypes.byref(blob_in), None, None, None, None,
        CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(blob_out),
    )
    if not ok:
        raise OSError("CryptUnprotectData fehlgeschlagen.")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        if blob_out.pbData:
            kernel32.LocalFree(blob_out.pbData)


def dpapi_available() -> bool:
    """True auf Windows mit crypt32.dll (oder wenn im Test ein Backend gesetzt ist)."""
    if _DPAPI_BACKEND is not None:
        return True
    if sys.platform != "win32":
        return False
    try:
        _win32_crypt_funcs()
        return True
    except (AttributeError, OSError):
        return False


def is_protected(value: str) -> bool:
    """True, wenn ein gespeicherter Wert bereits DPAPI-verschlüsselt ist."""
    return isinstance(value, str) and value.startswith(DPAPI_PREFIX)


def protect_secret(plaintext: str) -> str:
    """Verschlüsselt einen Klartext-Schlüssel via Windows DPAPI als dpapi:v1:<base64>."""
    if not isinstance(plaintext, str) or not plaintext:
        return ""
    if is_protected(plaintext):
        return plaintext
    if not dpapi_available():
        return plaintext
    fn = _DPAPI_BACKEND[0] if _DPAPI_BACKEND is not None else _win32_protect_bytes
    try:
        encrypted = fn(plaintext.encode("utf-8"))
        return DPAPI_PREFIX + base64.b64encode(encrypted).decode("ascii")
    except (OSError, ValueError):
        return plaintext


def unprotect_secret(stored: str) -> str:
    """Entschlüsselt einen dpapi:v1:-Wert; Legacy-Klartext bleibt lesbar."""
    if not isinstance(stored, str) or not stored:
        return ""
    if not is_protected(stored):
        return stored
    if not dpapi_available():
        return ""
    payload = stored[len(DPAPI_PREFIX):]
    fn = _DPAPI_BACKEND[1] if _DPAPI_BACKEND is not None else _win32_unprotect_bytes
    try:
        raw = base64.b64decode(payload.encode("ascii"), validate=True)
        return fn(raw).decode("utf-8")
    except (OSError, ValueError, UnicodeDecodeError):
        return ""


def encrypt_settings_secrets(settings: dict) -> dict:
    """Erstellt eine Kopie der Einstellungen mit DPAPI-verschlüsselten API-Keys/Tokens."""
    out = copy.deepcopy(settings)
    for key in TOP_LEVEL_SECRET_KEYS:
        if isinstance(out.get(key), str) and out[key]:
            out[key] = protect_secret(out[key])
    profiles = out.get("ai_profiles")
    if isinstance(profiles, dict):
        for pid, entry in profiles.items():
            if isinstance(entry, dict) and isinstance(entry.get("api_key"), str) and entry["api_key"]:
                entry["api_key"] = protect_secret(entry["api_key"])
    return out


def decrypt_settings_secrets(settings: dict) -> dict:
    """Entschlüsselt alle DPAPI-geschützten API-Keys/Tokens für die Nutzung im Speicher."""
    out = copy.deepcopy(settings)
    for key in TOP_LEVEL_SECRET_KEYS:
        if isinstance(out.get(key), str) and out[key]:
            out[key] = unprotect_secret(out[key])
    profiles = out.get("ai_profiles")
    if isinstance(profiles, dict):
        for pid, entry in profiles.items():
            if isinstance(entry, dict) and isinstance(entry.get("api_key"), str) and entry["api_key"]:
                entry["api_key"] = unprotect_secret(entry["api_key"])
    return out


def extract_secrets(settings: dict) -> dict:
    """Extrahiert alle nicht-leeren Klartext-Schlüssel für den PC-Umzug-Export."""
    plain = decrypt_settings_secrets(settings)
    secrets: dict = {"ai_profiles": {}}
    profiles = plain.get("ai_profiles")
    if isinstance(profiles, dict):
        for pid, entry in profiles.items():
            if isinstance(entry, dict):
                key = str(entry.get("api_key") or "").strip()
                if key:
                    secrets["ai_profiles"][str(pid)] = key
    for key in TOP_LEVEL_SECRET_KEYS:
        val = str(plain.get(key) or "").strip()
        if val:
            secrets[key] = val
    return secrets


def apply_secrets(settings: dict, secrets: dict) -> dict:
    """Übernimmt importierte Schlüssel in eine Kopie der Einstellungen."""
    out = copy.deepcopy(settings)
    if not isinstance(secrets, dict):
        return out
    ai_keys = secrets.get("ai_profiles")
    if isinstance(ai_keys, dict):
        profiles = out.setdefault("ai_profiles", {})
        if isinstance(profiles, dict):
            for pid, key in ai_keys.items():
                if isinstance(key, str) and key.strip():
                    entry = profiles.setdefault(str(pid), {})
                    if isinstance(entry, dict):
                        entry["api_key"] = key.strip()
    for key in TOP_LEVEL_SECRET_KEYS:
        val = secrets.get(key)
        if isinstance(val, str) and val.strip():
            out[key] = val.strip()
    return out
