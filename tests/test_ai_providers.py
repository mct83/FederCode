# -*- coding: utf-8 -*-
"""
test_ai_providers.py – Offline-Tests für KI-Provider-Profile, Export-Schutz & HTTP-Client (3.0.0).

Zweck:     Prüft alle 7 Profile, Anpassung, Einzel-/Gesamt-Reset, API-Key-Stripping
           beim Einstellungs-Export sowie Request-/Response-Handling für OpenAI,
           Anthropic und Gemini ohne echte Netzabhängigkeit.
Schnittstelle: unittest.TestCase
"""

import io
import json
import os
import tempfile
import unittest
import urllib.error

from federcode_app.ai_client import AIError, build_request, parse_response, run_ai_prompt, test_connection
from federcode_app.ai_providers import (
    DEFAULT_AI_PROVIDERS, PROVIDER_ORDER, get_profile, mcp_config_snippet,
    reset_all_profiles, reset_profile, update_profile,
)
from federcode_app.settings import DEFAULT_SETTINGS, export_settings, import_settings


class _FakeResponse:
    def __init__(self, payload: dict):
        self._data = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestAIProviders(unittest.TestCase):
    def test_all_seven_providers_exist(self):
        self.assertEqual(
            PROVIDER_ORDER,
            ("strata", "hermes", "grok", "openai", "claude", "gemini", "custom"),
        )
        for pid in PROVIDER_ORDER:
            prof = get_profile({}, pid)
            self.assertIn("url", prof)
            self.assertIn("model", prof)
            self.assertIn("protocol", prof)

    def test_edit_and_reset_single_and_all_profiles(self):
        s = dict(DEFAULT_SETTINGS)
        update_profile(s, "grok", {"model": "grok-4", "url": "https://api.x.ai/v2/chat", "api_key": "secret-1"})
        update_profile(s, "claude", {"model": "claude-opus-4", "api_key": "secret-2"})
        self.assertEqual(get_profile(s, "grok")["model"], "grok-4")
        self.assertEqual(get_profile(s, "claude")["model"], "claude-opus-4")

        # Einzel-Reset setzt nur grok zurück
        reset_profile(s, "grok")
        self.assertEqual(get_profile(s, "grok")["model"], DEFAULT_AI_PROVIDERS["grok"]["model"])
        self.assertEqual(get_profile(s, "grok")["api_key"], "")
        self.assertEqual(get_profile(s, "claude")["model"], "claude-opus-4")

        # Gesamt-Reset setzt alle zurück
        reset_all_profiles(s)
        self.assertEqual(get_profile(s, "claude")["model"], DEFAULT_AI_PROVIDERS["claude"]["model"])

    def test_export_strips_api_keys_and_import_preserves_local_keys(self):
        s = dict(DEFAULT_SETTINGS)
        update_profile(s, "openai", {"model": "gpt-4.1", "api_key": "sk-super-secret"})
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "exp.json")
            export_settings(s, p)
            with open(p, encoding="utf-8") as f:
                raw = json.load(f)
            self.assertNotIn("api_key", raw["ai_profiles"]["openai"])
            self.assertEqual(raw["ai_profiles"]["openai"]["model"], "gpt-4.1")

            # Import auf vorhandene Settings behält den lokalen Key
            merged = import_settings(p, base=s)
            self.assertEqual(merged["ai_profiles"]["openai"]["api_key"], "sk-super-secret")

    def test_build_and_parse_all_protocols(self):
        # OpenAI / Strata lokal ohne Key erlaubt
        url, hdr, body = build_request(get_profile({}, "strata"), "Hallo")
        self.assertIn("localhost", url)
        self.assertNotIn("Authorization", hdr)
        self.assertEqual(body["messages"][-1]["content"], "Hallo")

        # Cloud ohne Key -> AIError
        with self.assertRaises(AIError):
            build_request(get_profile({}, "grok"), "Hallo")

        # Anthropic
        cl = {**get_profile({}, "claude"), "api_key": "ant-key"}
        _, hdr_c, body_c = build_request(cl, "Test")
        self.assertEqual(hdr_c["x-api-key"], "ant-key")
        self.assertEqual(hdr_c["anthropic-version"], "2023-06-01")
        self.assertEqual(parse_response("anthropic", {"content": [{"type": "text", "text": "Hi"}]}), "Hi")

        # Gemini
        gm = {**get_profile({}, "gemini"), "api_key": "gem-key"}
        url_g, hdr_g, _ = build_request(gm, "Test")
        self.assertIn(gm["model"], url_g)
        self.assertEqual(hdr_g["x-goog-api-key"], "gem-key")
        self.assertEqual(
            parse_response("gemini", {"candidates": [{"content": {"parts": [{"text": "OK"}]}}]}),
            "OK",
        )

    def test_run_and_test_connection_with_mock_opener(self):
        prof = get_profile({}, "strata")
        ok, msg = test_connection(
            prof,
            opener=lambda req, timeout=10: _FakeResponse({"choices": [{"message": {"content": "OK"}}]}),
        )
        self.assertTrue(ok)
        self.assertIn("OK", msg)

        def _fail(req, timeout=10):
            raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b'{"error":{"message":"bad key"}}'))

        with self.assertRaises(AIError) as ctx:
            run_ai_prompt(prof, "Hi", opener=_fail)
        self.assertIn("401", str(ctx.exception))

    def test_mcp_snippet_valid_json(self):
        data = json.loads(mcp_config_snippet("/tmp/ws"))
        self.assertIn("federcode", data["mcpServers"])
        self.assertIn("federcode_mcp.py", data["mcpServers"]["federcode"]["args"][0])


if __name__ == "__main__":
    unittest.main()
