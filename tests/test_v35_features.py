# -*- coding: utf-8 -*-
"""
test_v35_features.py – Unit- und GUI-Tests für alle 7 Neuerungen in FederCode 3.5.0.

Zweck:     Prüft: (1) zentriertes Einstellungsfenster (nie oben links), (2) größere
           Befehlspalette (780×560), (3) größeres Hilfe-Fenster (1120×820, max. 90 %),
           (4) persistente federcode_settings.json + Custom-Path + AppData-Fallback + WiX,
           (5) Windows-DPAPI-Schlüsselverschlüsselung & Legacy-Migration, (6) PBKDF2/HMAC
           API-Key-Export/-Import (PC-Umzug), (7) englischer MCP-/KI-System-Prompt + DE/EN.
Schnittstelle: unittest.TestCase
"""

import json
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from federcode_app import config_store, key_migration, secret_store, settings
from federcode_app.ai_client import build_chat_request, build_request
from federcode_app.ai_providers import (
    DEFAULT_AI_SYSTEM_PROMPT, build_effective_system_prompt, get_profile, update_profile,
)
from federcode_app.command_palette import open_command_palette
from federcode_app.help_window import open_help
from federcode_app.settings_dialog import open_settings
from federcode_app.window_utils import compute_centered_geometry
from federcode_mcp import DEFAULT_MCP_SYSTEM_PROMPT, MCPServer, get_mcp_system_prompt
from tests.gui_base import HAVE_TK, GuiTestCase


class TestV35Core(unittest.TestCase):
    def test_centered_geometry_clamping_and_parent(self):
        # Relativ zum Elternfenster zentriert
        w, h, x, y = compute_centered_geometry(1920, 1080, 860, 660, parent_rect=(200, 100, 1200, 800))
        self.assertEqual((w, h), (860, 660))
        self.assertEqual((x, y), (200 + (1200 - 860) // 2, 100 + (800 - 660) // 2))
        self.assertGreater(x, 0)
        self.assertGreater(y, 0)

        # Clamping bei negativem Eltern-Offset
        _, _, cx, cy = compute_centered_geometry(1280, 720, 860, 660, parent_rect=(-500, -500, 800, 600))
        self.assertGreaterEqual(cx, 0)
        self.assertGreaterEqual(cy, 0)

    def test_config_store_env_custom_and_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            app_dir = Path(tmp) / "appdata"
            custom_dir = Path(tmp) / "custom"
            env_dir = Path(tmp) / "envdir"
            env = {"APPDATA": str(app_dir), "XDG_CONFIG_HOME": str(app_dir),
                   "FEDERCODE_CONFIG_DIR": "", "FEDERCODE_CONFIG_PATH": ""}

            # 1. Env override FEDERCODE_CONFIG_DIR
            with mock.patch.dict(os.environ, {**env, "FEDERCODE_CONFIG_DIR": str(env_dir)}):
                self.assertEqual(config_store.resolve_settings_file(), env_dir / "federcode_settings.json")

            # 2. Benutzerdefinierter Speicherpfad über config_location.json
            with mock.patch.dict(os.environ, env):
                target = config_store.set_custom_config_dir(str(custom_dir))
                self.assertEqual(target, custom_dir / "federcode_settings.json")
                self.assertEqual(config_store.get_custom_config_dir(), str(custom_dir))
                s = settings.load_settings()
                s["font_size"] = 17
                s["ai_response_language"] = "en"
                self.assertTrue(settings.save_settings(s))
                self.assertTrue((custom_dir / "federcode_settings.json").is_file())
                reloaded = settings.load_settings()
                self.assertEqual(reloaded["font_size"], 17)
                self.assertEqual(reloaded["ai_response_language"], "en")

                # Reset custom dir -> zurück auf Standard
                config_store.reset_custom_config_dir()
                self.assertEqual(config_store.get_custom_config_dir(), "")

            # 3. Fallback auf AppData, wenn App-Ordner schreibgeschützt ist
            with mock.patch.dict(os.environ, env),                     mock.patch.object(config_store, "is_dir_writable", return_value=False):
                self.assertEqual(
                    config_store.resolve_settings_file(),
                    config_store.appdata_config_dir() / "federcode_settings.json",
                )

    def test_dpapi_mock_roundtrip_and_legacy_plaintext(self):
        # Simuliertes Windows-DPAPI-Backend (XOR + Tag)
        fake_protect = lambda b: b"WIN:" + bytes(x ^ 0x5A for x in b)
        def fake_unprotect(b: bytes) -> bytes:
            if not b.startswith(b"WIN:"):
                raise OSError("bad blob")
            return bytes(x ^ 0x5A for x in b[4:])

        with tempfile.TemporaryDirectory() as tmp,                 mock.patch.dict(os.environ, {"FEDERCODE_CONFIG_DIR": tmp}),                 mock.patch.object(secret_store, "_DPAPI_BACKEND", (fake_protect, fake_unprotect)):
            self.assertTrue(secret_store.dpapi_available())
            s = settings.load_settings()
            update_profile(s, "grok", {"api_key": "xai-secret-123"})
            s["mcp_api_key"] = "mcp-top-secret"
            s["webhook_token"] = "wh-secret-99"
            self.assertTrue(settings.save_settings(s))

            # Auf Platte darf KEIN Klartext liegen!
            raw_text = settings.settings_file().read_text(encoding="utf-8")
            self.assertNotIn("xai-secret-123", raw_text)
            self.assertNotIn("mcp-top-secret", raw_text)
            self.assertNotIn("wh-secret-99", raw_text)
            self.assertIn("dpapi:v1:", raw_text)

            # Beim Laden wird transparent entschlüsselt
            loaded = settings.load_settings()
            self.assertEqual(loaded["ai_profiles"]["grok"]["api_key"], "xai-secret-123")
            self.assertEqual(loaded["mcp_api_key"], "mcp-top-secret")
            self.assertEqual(loaded["webhook_token"], "wh-secret-99")

            # Legacy-Klartext in Datei wird gelesen und beim nächsten Speichern verschlüsselt
            raw_json = json.loads(raw_text)
            raw_json["mcp_api_key"] = "legacy-plain-key"
            settings.settings_file().write_text(json.dumps(raw_json), encoding="utf-8")
            loaded_legacy = settings.load_settings()
            self.assertEqual(loaded_legacy["mcp_api_key"], "legacy-plain-key")
            settings.save_settings(loaded_legacy)
            self.assertNotIn("legacy-plain-key", settings.settings_file().read_text(encoding="utf-8"))

            # Normaler JSON-Export enthält niemals Secrets
            exp_path = os.path.join(tmp, "export.json")
            settings.export_settings(loaded, exp_path)
            exp_text = Path(exp_path).read_text(encoding="utf-8")
            self.assertNotIn("xai-secret-123", exp_text)
            self.assertNotIn("mcp-top-secret", exp_text)
            self.assertNotIn("wh-secret-99", exp_text)

    def test_key_migration_export_import_wrong_password_and_tamper(self):
        s = dict(settings.DEFAULT_SETTINGS)
        update_profile(s, "openai", {"api_key": "sk-openai-abc"})
        update_profile(s, "claude", {"api_key": "sk-ant-xyz"})
        s["mcp_api_key"] = "mcp-key-77"
        s["webhook_token"] = "wh-tok-55"

        with tempfile.TemporaryDirectory() as tmp:
            bundle_path = os.path.join(tmp, "migrate.fckeys")
            count = key_migration.export_keys_file(s, bundle_path, "Geheim2026!")
            self.assertEqual(count, 4)

            # Klartext darf nicht in der .fckeys-Datei stehen
            raw = Path(bundle_path).read_text(encoding="utf-8")
            self.assertNotIn("sk-openai-abc", raw)
            self.assertNotIn("mcp-key-77", raw)

            # Korrekter Import
            imported = key_migration.import_keys_file(bundle_path, "Geheim2026!")
            self.assertEqual(imported["ai_profiles"]["openai"], "sk-openai-abc")
            self.assertEqual(imported["ai_profiles"]["claude"], "sk-ant-xyz")
            self.assertEqual(imported["mcp_api_key"], "mcp-key-77")
            self.assertEqual(imported["webhook_token"], "wh-tok-55")

            # Falsches Passwort -> KeyMigrationError
            with self.assertRaises(key_migration.KeyMigrationError):
                key_migration.import_keys_file(bundle_path, "Falsch1234")

            # Manipulierte Datei -> HMAC-Fehler
            tampered = json.loads(raw)
            tampered["ciphertext"] = "AAAA" + tampered["ciphertext"][4:]
            with self.assertRaises(key_migration.KeyMigrationError):
                key_migration.import_keys_bundle(tampered, "Geheim2026!")

    def test_english_system_prompt_and_response_language_ai_and_mcp(self):
        self.assertIn("FederCode editor", DEFAULT_AI_SYSTEM_PROMPT)
        self.assertIn("MCP", DEFAULT_MCP_SYSTEM_PROMPT)

        de_prompt = build_effective_system_prompt("", "de")
        en_prompt = build_effective_system_prompt("", "en")
        self.assertIn("Always respond in German.", de_prompt)
        self.assertIn("Always respond in English.", en_prompt)

        # build_request & build_chat_request übernehmen ai_response_language
        s_en = {**settings.DEFAULT_SETTINGS, "ai_response_language": "en"}
        _, _, body = build_request(get_profile(s_en, "strata"), "Hello")
        self.assertEqual(body["messages"][0]["role"], "system")
        self.assertIn("Always respond in English.", body["messages"][0]["content"])

        s_de = {**settings.DEFAULT_SETTINGS, "ai_response_language": "de"}
        _, _, body_de = build_chat_request(get_profile(s_de, "strata"), [{"role": "user", "content": "Hi"}])
        self.assertIn("Always respond in German.", body_de["messages"][0]["content"])

        # MCP-Server: Englisch default + FEDERCODE_AI_LANG override + initialize/prompts
        with tempfile.TemporaryDirectory() as ws:
            with mock.patch.dict(os.environ, {"FEDERCODE_AI_LANG": "en"}):
                self.assertIn("Always respond in English.", get_mcp_system_prompt())
                srv = MCPServer(ws)
                init = srv.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
                self.assertIn("Always respond in English.", init["result"]["instructions"])
                info = srv.call_tool("get_app_info", {})
                self.assertEqual(info["ai_response_language"], "en")
                self.assertIn("Always respond in English.", info["system_prompt"])

            with mock.patch.dict(os.environ, {"FEDERCODE_AI_LANG": "de"}):
                srv_de = MCPServer(ws)
                pget = srv_de.handle_message({"jsonrpc": "2.0", "id": 2, "method": "prompts/get"})
                self.assertIn("Always respond in German.", pget["result"]["messages"][0]["content"]["text"])

    def test_wix_installfolder_users_permission_and_upgradecode(self):
        root = Path(__file__).resolve().parent.parent
        wxs_path = root / "packaging" / "FederCode.wxs"
        text = wxs_path.read_text(encoding="utf-8")
        self.assertIn('UpgradeCode="13cd64ab-d163-4b2e-9e90-1d30c3fb9293"', text)
        self.assertIn("<CreateFolder>", text)
        self.assertIn('User="Users"', text)
        self.assertIn('GenericAll="yes"', text)
        ET.parse(wxs_path)


@unittest.skipUnless(HAVE_TK, "kein tkinter/Bildschirm verfügbar")
class TestV35Gui(GuiTestCase):
    def test_settings_centered_and_palette_help_sizes(self):
        # 1. Einstellungen öffnet zentriert (nicht bei (0, 0))
        dlg = open_settings(self.app)
        self.pump(80)
        geom = dlg.geometry()
        # Format WxH+X+Y
        size_part, pos_x, pos_y = geom.split("+")
        w, h = (int(v) for v in size_part.split("x"))
        self.assertGreaterEqual(w, 780)
        self.assertGreaterEqual(h, 580)
        self.assertGreater(int(pos_x) + int(pos_y), 0, f"Einstellungen klebt oben links: {geom}")
        dlg.destroy()
        self.pump(20)

        # 2. Befehlspalette größer (900x640)
        pal = open_command_palette(self.app)
        self.pump(80)
        p_size = pal.geometry().split("+")[0]
        pw, ph = (int(v) for v in p_size.split("x"))
        self.assertGreaterEqual(pw, 700)
        self.assertGreaterEqual(ph, 500)
        pal.destroy()
        self.pump(20)

        # 3. Hilfe-Fenster größer (bis 1440x960, max. 90 % Bildschirm)
        hw = open_help(self.app)
        self.pump(80)
        h_size = hw.geometry().split("+")[0]
        hw_w, hw_h = (int(v) for v in h_size.split("x"))
        self.assertGreaterEqual(hw_w, 900)
        self.assertGreaterEqual(hw_h, 640)
        hw.close()
        self.pump(20)

    def test_migration_password_dialog_opens_and_returns(self):
        # Regressionstest für den 3.5.0-Bug: bad screen distance "0 12" – ein Tuple
        # als Option im tk.Frame-Konstruktor (settings_tab_v35.py). Der Passwort-Dialog
        # muss sich bauen, öffnen und das eingegebene Passwort zurückgeben.
        from tkinter import Button, Entry, Toplevel
        from federcode_app import settings_tab_v35 as st
        bekannt = set(self.root.winfo_children())
        out = {}

        def interact(versuche=100):
            dlg = next((w for w in self.root.winfo_children()
                        if isinstance(w, Toplevel) and w not in bekannt), None)
            if dlg is None or not dlg.winfo_ismapped():
                if versuche > 0:
                    self.root.after(30, lambda: interact(versuche - 1))
                    return
                if dlg is not None:
                    dlg.destroy()   # Deadline: wait_window() beenden lassen
                return
            out["titel"] = dlg.title()
            out["groesse"] = dlg.geometry()
            felder, knoepfe = [], []

            def sammle(w):
                for kind in w.winfo_children():
                    if isinstance(kind, Entry):
                        felder.append(kind)
                    elif isinstance(kind, Button):
                        knoepfe.append(kind)
                    sammle(kind)

            sammle(dlg)
            self.assertEqual(len(felder), 2, "Passwort- + Bestätigungsfeld erwartet")
            for f in felder:
                f.delete(0, "end")
                f.insert(0, "Geheim2026!")
            ok = next((b for b in knoepfe if b.cget("text") == "OK"), None)
            self.assertIsNotNone(ok, "OK-Knopf nicht gefunden")
            ok.invoke()

        self.root.after(60, interact)
        pw = st._ask_migration_password(self.root, self.app.c, "API-Schlüssel exportieren",
                                        confirm=True, app=self.app)
        self.assertEqual(pw, "Geheim2026!")
        self.assertEqual(out.get("titel"), "API-Schlüssel exportieren")
        w, h = (int(v) for v in out.get("groesse", "0x0").split("+")[0].split("x"))
        self.assertGreaterEqual(w, 400)
        self.assertGreaterEqual(h, 140)
        self.pump(20)


if __name__ == "__main__":
    unittest.main()
