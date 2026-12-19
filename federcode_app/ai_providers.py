# -*- coding: utf-8 -*-
"""
ai_providers.py – Fertige, anpassbare KI-Provider-Profile & MCP-Snippet (3.5.0).

Zweck:     Verwaltet unveränderliche Werkseinstellungen für Strata/LM Studio,
           Hermes Agent, Grok (xAI), OpenAI/ChatGPT, Claude (Anthropic),
           Gemini (Google) und Benutzerdefiniert. Nutzer können jedes Profil
           anpassen und einzeln oder komplett zurücksetzen.
Schnittstelle:
    PROVIDER_ORDER, PROVIDER_LABELS, PROTOCOL_ORDER, PROTOCOL_LABELS
    DEFAULT_AI_PROVIDERS, DEFAULT_AI_SYSTEM_PROMPT, RESPONSE_LANGUAGE_INSTRUCTIONS
    build_effective_system_prompt(base_prompt, response_language="de") -> str
    get_profile(settings, provider_id=None) -> dict
    update_profile(settings, provider_id, values) -> dict
    reset_profile(settings, provider_id) -> dict
    reset_all_profiles(settings) -> dict
    strip_api_keys(profiles) -> dict
    validate_ai_profiles(raw) -> dict
    mcp_config_snippet(workspace_dir=None) -> str
Benutzt von: settings_v3.py, ai_client.py, ai_actions.py, settings_tab_ai.py.
"""

import copy
import json
import sys
from pathlib import Path

from .i18n import N_

PROTOCOL_ORDER = ("openai_compat", "anthropic", "gemini")
PROTOCOL_LABELS = {
    "openai_compat": N_("OpenAI-kompatibel"),
    "anthropic": N_("Anthropic Messages API"),
    "gemini": N_("Google Gemini API"),
}

PROVIDER_ORDER = (
    "strata", "hermes", "grok", "openai", "claude", "gemini", "custom",
)

PROVIDER_LABELS = {
    "strata": N_("Strata / LM Studio (lokal)"),
    "hermes": N_("Hermes Agent"),
    "grok": N_("Grok (xAI)"),
    "openai": N_("OpenAI / ChatGPT"),
    "claude": N_("Claude (Anthropic)"),
    "gemini": N_("Gemini (Google)"),
    "custom": N_("Benutzerdefiniert"),
}

DEFAULT_AI_SYSTEM_PROMPT = (
    "You are a helpful, precise writing and coding assistant integrated in the FederCode editor. "
    "Respond clearly and directly without unnecessary filler."
)
_DEFAULT_SYSTEM = DEFAULT_AI_SYSTEM_PROMPT

RESPONSE_LANGUAGE_INSTRUCTIONS = {
    "de": "Always respond in German.",
    "en": "Always respond in English.",
}

DEFAULT_AI_PROVIDERS = {
    "strata": {
        "protocol": "openai_compat",
        "url": "http://localhost:1234/v1/chat/completions",
        "model": "local-model",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 60,
    },
    "hermes": {
        "protocol": "openai_compat",
        "url": "http://localhost:8000/v1/chat/completions",
        "model": "hermes-agent",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 60,
    },
    "grok": {
        "protocol": "openai_compat",
        "url": "https://api.x.ai/v1/chat/completions",
        "model": "grok-3-mini",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 45,
    },
    "openai": {
        "protocol": "openai_compat",
        "url": "https://api.openai.com/v1/chat/completions",
        "model": "gpt-4o-mini",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 45,
    },
    "claude": {
        "protocol": "anthropic",
        "url": "https://api.anthropic.com/v1/messages",
        "model": "claude-sonnet-4-20250514",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 45,
    },
    "gemini": {
        "protocol": "gemini",
        "url": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "model": "gemini-2.5-flash",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 45,
    },
    "custom": {
        "protocol": "openai_compat",
        "url": "http://localhost:11434/v1/chat/completions",
        "model": "llama3",
        "api_key": "",
        "system_prompt": _DEFAULT_SYSTEM,
        "timeout": 60,
    },
}

PROFILE_FIELDS = ("protocol", "url", "model", "api_key", "system_prompt", "timeout")


def default_profile(provider_id: str) -> dict:
    """Gibt eine frische Kopie der Werkseinstellungen eines Providers zurück."""
    pid = provider_id if provider_id in DEFAULT_AI_PROVIDERS else "strata"
    return copy.deepcopy(DEFAULT_AI_PROVIDERS[pid])


def clean_profile_patch(provider_id: str, raw: dict) -> dict:
    """Prüft und bereinigt benutzerdefinierte Felder für ein Provider-Profil."""
    base = default_profile(provider_id)
    if not isinstance(raw, dict):
        return base
    out = dict(base)
    if isinstance(raw.get("protocol"), str) and raw["protocol"] in PROTOCOL_ORDER:
        out["protocol"] = raw["protocol"]
    for key in ("url", "model", "api_key", "system_prompt"):
        val = raw.get(key)
        if isinstance(val, str):
            out[key] = val.strip() if key != "system_prompt" else val
    timeout = raw.get("timeout")
    if isinstance(timeout, int) and not isinstance(timeout, bool):
        out["timeout"] = max(5, min(300, timeout))
    return out


def validate_ai_profiles(raw) -> dict:
    """Validiert das komplette ai_profiles-Dictionary aus settings.json."""
    if not isinstance(raw, dict):
        return {}
    cleaned = {}
    for pid in PROVIDER_ORDER:
        if pid in raw and isinstance(raw[pid], dict):
            cleaned[pid] = clean_profile_patch(pid, raw[pid])
    return cleaned


def build_effective_system_prompt(base_prompt: str | None,
                                  response_language: str = "de") -> str:
    """Kombiniert englischen System-Prompt mit der gewählten KI-Antwortsprache (DE/EN)."""
    base = (base_prompt or "").strip() or DEFAULT_AI_SYSTEM_PROMPT
    lang = response_language if response_language in RESPONSE_LANGUAGE_INSTRUCTIONS else "de"
    instr = RESPONSE_LANGUAGE_INSTRUCTIONS[lang]
    if instr.lower() in base.lower():
        return base
    return f"{base} {instr}"


def get_profile(settings: dict, provider_id: str | None = None) -> dict:
    """Liefert das effektive Profil (Werkseinstellungen + Nutzer-Anpassungen + Antwortsprache)."""
    pid = provider_id or settings.get("ai_active_provider", "strata")
    if pid not in DEFAULT_AI_PROVIDERS:
        pid = "strata"
    profiles = settings.get("ai_profiles")
    if isinstance(profiles, dict) and isinstance(profiles.get(pid), dict):
        prof = clean_profile_patch(pid, profiles[pid])
    else:
        prof = default_profile(pid)
    lang = settings.get("ai_response_language", "de")
    prof["response_language"] = lang if lang in RESPONSE_LANGUAGE_INSTRUCTIONS else "de"
    return prof


def update_profile(settings: dict, provider_id: str, values: dict) -> dict:
    """Speichert Anpassungen für ein Provider-Profil in settings['ai_profiles']."""
    pid = provider_id if provider_id in DEFAULT_AI_PROVIDERS else "strata"
    profiles = dict(settings.get("ai_profiles") or {})
    merged = get_profile(settings, pid)
    merged.update(values)
    profiles[pid] = clean_profile_patch(pid, merged)
    settings["ai_profiles"] = profiles
    return profiles[pid]


def reset_profile(settings: dict, provider_id: str) -> dict:
    """Setzt genau ein Provider-Profil auf die Werkseinstellungen zurück."""
    pid = provider_id if provider_id in DEFAULT_AI_PROVIDERS else "strata"
    profiles = dict(settings.get("ai_profiles") or {})
    profiles.pop(pid, None)
    settings["ai_profiles"] = profiles
    return default_profile(pid)


def reset_all_profiles(settings: dict) -> dict:
    """Setzt alle Provider-Profile auf die Werkseinstellungen zurück."""
    settings["ai_profiles"] = {}
    return default_profile(settings.get("ai_active_provider", "strata"))


def strip_api_keys(profiles: dict) -> dict:
    """Entfernt alle api_key-Werte für den sicheren Einstellungs-JSON-Export."""
    if not isinstance(profiles, dict):
        return {}
    safe = {}
    for pid, entry in profiles.items():
        if pid in DEFAULT_AI_PROVIDERS and isinstance(entry, dict):
            item = dict(entry)
            item.pop("api_key", None)
            safe[pid] = item
    return safe


def mcp_config_snippet(workspace_dir: str | None = None) -> str:
    """Erzeugt ein kopierbares MCP-JSON-Snippet für Grok Bot, Claude, Hermes & Strata."""
    root = Path(__file__).resolve().parent.parent
    script = str(root / "federcode_mcp.py")
    ws = workspace_dir or str(Path.home())
    py_exe = sys.executable or "python"
    payload = {
        "mcpServers": {
            "federcode": {
                "command": py_exe,
                "args": [script, "--workspace", ws],
            }
        }
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
