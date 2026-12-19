# -*- coding: utf-8 -*-
"""
key_migration.py – Passwortgeschützter API-Schlüssel-Export/-Import für PC-Umzug (3.5.0).

Zweck:     Da Windows-DPAPI-Schlüssel an Benutzer + PC gebunden sind, ermöglicht dieses
           Modul den sicheren Umzug aller KI-/MCP-API-Keys & Webhook-Tokens per
           verschlüsselter .fckeys-Datei (PBKDF2-HMAC-SHA256 mit 200.000 Iterationen,
           SHA-256-CTR-Keystream + Encrypt-then-MAC mit HMAC-SHA256). 100 % stdlib.
Schnittstelle:
    KeyMigrationError
    PBKDF2_ITERATIONS, BUNDLE_FORMAT, BUNDLE_VERSION
    count_secrets(secrets) -> int
    export_keys_bundle(settings, password) -> dict
    export_keys_file(settings, path, password) -> int
    import_keys_bundle(bundle, password) -> dict
    import_keys_file(path, password) -> dict
Benutzt von: settings_tab_v35.py, tests/test_v35_features.py.
"""

import base64
import hashlib
import hmac
import json
import secrets
import struct
from pathlib import Path

from .i18n import tr
from .secret_store import TOP_LEVEL_SECRET_KEYS, extract_secrets

PBKDF2_ITERATIONS = 200_000
BUNDLE_FORMAT = "federcode-keys"
BUNDLE_VERSION = 1
_MAC_DOMAIN = b"fckeys-v1"


class KeyMigrationError(ValueError):
    """Fehler beim Export oder Import eines verschlüsselten Schlüssel-Pakets."""


def _derive_keys(password: str, salt: bytes,
                 iterations: int = PBKDF2_ITERATIONS) -> tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, int(iterations), dklen=64,
    )
    return dk[:32], dk[32:]


def _ctr_xor(enc_key: bytes, nonce: bytes, data: bytes) -> bytes:
    """SHA-256-CTR-Keystream (100 % stdlib, deterministisch für gleiches key+nonce)."""
    out = bytearray(len(data))
    offset = 0
    counter = 0
    while offset < len(data):
        block = hashlib.sha256(enc_key + nonce + struct.pack(">I", counter)).digest()
        chunk = data[offset : offset + 32]
        for i, b in enumerate(chunk):
            out[offset + i] = b ^ block[i]
        offset += len(chunk)
        counter += 1
    return bytes(out)


def _compute_mac(mac_key: bytes, salt: bytes, nonce: bytes, ciphertext: bytes) -> bytes:
    return hmac.new(mac_key, _MAC_DOMAIN + salt + nonce + ciphertext, hashlib.sha256).digest()


def count_secrets(secret_map: dict) -> int:
    """Zählt alle enthaltenen nicht-leeren API-Keys und Tokens."""
    if not isinstance(secret_map, dict):
        return 0
    total = 0
    ai_keys = secret_map.get("ai_profiles")
    if isinstance(ai_keys, dict):
        total += sum(1 for v in ai_keys.values() if isinstance(v, str) and v.strip())
    for key in TOP_LEVEL_SECRET_KEYS:
        val = secret_map.get(key)
        if isinstance(val, str) and val.strip():
            total += 1
    return total


def export_keys_bundle(settings: dict, password: str) -> dict:
    """Erstellt ein verschlüsseltes .fckeys-JSON-Objekt aus allen API-Keys/Tokens."""
    if not isinstance(password, str) or len(password) < 4:
        raise KeyMigrationError(tr("Bitte ein Passwort mit mindestens 4 Zeichen angeben."))
    secret_map = extract_secrets(settings)
    if count_secrets(secret_map) == 0:
        raise KeyMigrationError(tr("Es sind keine API-Schlüssel zum Exportieren vorhanden."))
    plaintext = json.dumps(secret_map, ensure_ascii=False, sort_keys=True).encode("utf-8")
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = _derive_keys(password, salt, PBKDF2_ITERATIONS)
    ciphertext = _ctr_xor(enc_key, nonce, plaintext)
    mac = _compute_mac(mac_key, salt, nonce, ciphertext)
    return {
        "format": BUNDLE_FORMAT,
        "version": BUNDLE_VERSION,
        "kdf": "pbkdf2-hmac-sha256",
        "iterations": PBKDF2_ITERATIONS,
        "cipher": "sha256-ctr-hmac-sha256",
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        "mac": base64.b64encode(mac).decode("ascii"),
    }


def export_keys_file(settings: dict, path, password: str) -> int:
    """Schreibt das verschlüsselte Schlüssel-Paket in eine .fckeys-Datei; gibt Anzahl zurück."""
    secret_map = extract_secrets(settings)
    bundle = export_keys_bundle(settings, password)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(bundle, f, indent=2, ensure_ascii=False)
    return count_secrets(secret_map)


def import_keys_bundle(bundle: dict, password: str) -> dict:
    """Prüft Integrität & Passwort (HMAC) und entschlüsselt ein .fckeys-Paket."""
    if not isinstance(bundle, dict) or bundle.get("format") != BUNDLE_FORMAT:
        raise KeyMigrationError(tr("Ungültige Schlüssel-Datei (unbekanntes Format)."))
    if bundle.get("version") != BUNDLE_VERSION:
        raise KeyMigrationError(tr("Nicht unterstützte Version der Schlüssel-Datei."))
    if not isinstance(password, str) or not password:
        raise KeyMigrationError(tr("Bitte das Passwort für die Schlüssel-Datei eingeben."))
    try:
        iterations = int(bundle.get("iterations", PBKDF2_ITERATIONS))
        if iterations < 10_000 or iterations > 2_000_000:
            raise ValueError("iterations out of range")
        salt = base64.b64decode(str(bundle["salt"]).encode("ascii"), validate=True)
        nonce = base64.b64decode(str(bundle["nonce"]).encode("ascii"), validate=True)
        ciphertext = base64.b64decode(str(bundle["ciphertext"]).encode("ascii"), validate=True)
        stored_mac = base64.b64decode(str(bundle["mac"]).encode("ascii"), validate=True)
    except (KeyError, ValueError, TypeError) as exc:
        raise KeyMigrationError(tr("Beschädigte Schlüssel-Datei.")) from exc

    enc_key, mac_key = _derive_keys(password, salt, iterations)
    expected_mac = _compute_mac(mac_key, salt, nonce, ciphertext)
    if not hmac.compare_digest(expected_mac, stored_mac):
        raise KeyMigrationError(tr("Falsches Passwort oder manipulierte Schlüssel-Datei."))

    plaintext = _ctr_xor(enc_key, nonce, ciphertext)
    try:
        data = json.loads(plaintext.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise KeyMigrationError(tr("Entschlüsselte Schlüssel-Daten sind ungültig.")) from exc
    if not isinstance(data, dict):
        raise KeyMigrationError(tr("Entschlüsselte Schlüssel-Daten sind ungültig."))
    return data


def import_keys_file(path, password: str) -> dict:
    """Liest und entschlüsselt eine .fckeys-Datei."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            bundle = json.load(f)
    except OSError as exc:
        raise KeyMigrationError(tr("Schlüssel-Datei konnte nicht gelesen werden: {err}", err=exc)) from exc
    except ValueError as exc:
        raise KeyMigrationError(tr("Ungültige JSON-Struktur in der Schlüssel-Datei.")) from exc
    return import_keys_bundle(bundle, password)
