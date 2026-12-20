# -*- coding: utf-8 -*-
"""
ai_client.py – Stdlib-only HTTP-Client für OpenAI-kompatible, Anthropic- & Gemini-APIs (3.5.0).

Zweck:     Sendet Einzel-Prompts und Multi-Turn-Chat-Verläufe an den gewählten KI-Provider
           ohne externe Pakete (nur urllib.request + json) und liefert saubere Fehlermeldungen.
Schnittstelle:
    AIError                                     – strukturierter Fehler mit lesbarer Meldung
    build_request(profile, prompt) -> (url, headers, body_dict)
    build_chat_request(profile, messages, system_prompt=None) -> (url, headers, body_dict)
    parse_response(protocol, data) -> str
    run_ai_prompt(profile, prompt, opener=None) -> str
    run_ai_chat(profile, messages, system_prompt=None, opener=None) -> str
    test_connection(profile, opener=None) -> (bool, str)
Benutzt von: ai_actions.py, ai_chat.py, settings_tab_ai.py, tests/test_ai_providers.py.
"""

import json
import socket
import urllib.error
import urllib.parse
import urllib.request

from . import VERSION
from .ai_providers import build_effective_system_prompt
from .i18n import tr


class AIError(Exception):
    """Fehler bei einer KI-Anfrage (Netz, Timeout, API-Key, Antwortformat)."""


def _is_local_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    return host in ("localhost", "127.0.0.1", "::1", "0.0.0.0") or host.endswith(".local")


def build_chat_request(profile: dict, messages: list[dict],
                       system_prompt: str | None = None) -> tuple[str, dict, dict]:
    """Baut (url, headers, json_payload) für einen Multi-Turn-Chat-Verlauf."""
    protocol = profile.get("protocol", "openai_compat")
    url = (profile.get("url") or "").strip()
    model = (profile.get("model") or "").strip()
    api_key = (profile.get("api_key") or "").strip()
    sys_prompt = (
        profile.get("system_prompt") if system_prompt is None else system_prompt
    )
    sys_prompt = (sys_prompt or "").strip()
    resp_lang = profile.get("response_language")
    if resp_lang in ("de", "en"):
        sys_prompt = build_effective_system_prompt(sys_prompt, resp_lang)

    if not url or not url.startswith(("http://", "https://")):
        raise AIError(tr("Ungültige Endpunkt-URL: Bitte mit http:// oder https:// angeben."))
    if not model:
        raise AIError(tr("Kein Modellname im Profil eingetragen."))
    if not api_key and not _is_local_url(url):
        raise AIError(tr("Für diesen Cloud-Anbieter fehlt der API-Key in den Einstellungen."))

    cleaned = [
        {"role": ("assistant" if m.get("role") == "assistant" else "user"),
         "content": str(m.get("content", ""))}
        for m in (messages or [])
        if str(m.get("content", "")).strip()
    ]
    if not cleaned:
        raise AIError(tr("Keine Nachricht zum Senden vorhanden."))

    headers = {"Content-Type": "application/json", "User-Agent": f"FederCode/{VERSION}"}

    if protocol == "anthropic":
        headers["x-api-key"] = api_key
        headers["anthropic-version"] = "2023-06-01"
        body = {"model": model, "max_tokens": 2048, "messages": cleaned}
        if sys_prompt:
            body["system"] = sys_prompt
        return url, headers, body

    if protocol == "gemini":
        final_url = url.replace("{model}", urllib.parse.quote(model, safe=""))
        if api_key:
            headers["x-goog-api-key"] = api_key
        contents = [
            {"role": ("model" if m["role"] == "assistant" else "user"),
             "parts": [{"text": m["content"]}]}
            for m in cleaned
        ]
        body = {"contents": contents}
        if sys_prompt:
            body["system_instruction"] = {"parts": [{"text": sys_prompt}]}
        return final_url, headers, body

    # Standard: openai_compat (Strata, LM Studio, Hermes, Grok, OpenAI, Ollama, Custom)
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    full_msgs = []
    if sys_prompt:
        full_msgs.append({"role": "system", "content": sys_prompt})
    full_msgs.extend(cleaned)
    body = {"model": model, "messages": full_msgs, "temperature": 0.3}
    return url, headers, body


def build_request(profile: dict, user_prompt: str) -> tuple[str, dict, dict]:
    """Baut (url, headers, json_payload) für einen einzelnen Benutzer-Prompt."""
    return build_chat_request(profile, [{"role": "user", "content": user_prompt}])


def parse_response(protocol: str, data: dict) -> str:
    """Extrahiert den Antworttext aus dem JSON der jeweiligen API."""
    if not isinstance(data, dict):
        raise AIError(tr("Unerwartete Antwort der KI-API (kein JSON-Objekt)."))
    try:
        if protocol == "anthropic":
            blocks = data.get("content") or []
            parts = [b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text"]
            text = "\n".join(p for p in parts if p).strip()
            if text:
                return text
        elif protocol == "gemini":
            cands = data.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            text = "\n".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
            if text:
                return text
        else:
            choices = data.get("choices") or []
            if choices and isinstance(choices[0], dict):
                msg = choices[0].get("message") or {}
                content = msg.get("content")
                if isinstance(content, str) and content.strip():
                    return content.strip()
                if isinstance(choices[0].get("text"), str) and choices[0]["text"].strip():
                    return choices[0]["text"].strip()
    except (IndexError, KeyError, TypeError, AttributeError):
        pass
    raise AIError(tr("Die KI hat keine auswertbare Textantwort geliefert."))


def _extract_http_error(err: urllib.error.HTTPError) -> str:
    detail = ""
    try:
        raw = err.read().decode("utf-8", errors="replace")[:400]
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            e = parsed.get("error")
            if isinstance(e, dict) and e.get("message"):
                detail = str(e["message"])
            elif isinstance(e, str):
                detail = e
            elif parsed.get("message"):
                detail = str(parsed["message"])
        if not detail:
            detail = raw.strip()
    except Exception:
        pass
    if detail:
        return tr("HTTP-Fehler {code}: {detail}", code=err.code, detail=detail)
    return tr("HTTP-Fehler {code}: {reason}", code=err.code, reason=err.reason)


def _send_json_request(url: str, headers: dict, body: dict, profile: dict, opener=None) -> str:
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    timeout = max(5, min(300, int(profile.get("timeout", 45))))
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        raise AIError(_extract_http_error(err)) from err
    except (urllib.error.URLError, TimeoutError, socket.timeout, OSError) as err:
        reason = getattr(err, "reason", err)
        raise AIError(tr("Verbindung zum KI-Anbieter fehlgeschlagen: {err}", err=reason)) from err
    try:
        data = json.loads(raw)
    except ValueError as err:
        raise AIError(tr("Antwort der KI ist kein gültiges JSON.")) from err
    return parse_response(profile.get("protocol", "openai_compat"), data)


def run_ai_prompt(profile: dict, user_prompt: str, opener=None) -> str:
    """Führt eine einzelne KI-Anfrage aus und gibt den Antworttext zurück (wirft AIError)."""
    url, headers, body = build_request(profile, user_prompt)
    return _send_json_request(url, headers, body, profile, opener=opener)


def run_ai_chat(profile: dict, messages: list[dict], system_prompt: str | None = None,
                opener=None) -> str:
    """Führt eine Multi-Turn-Chat-Anfrage aus und gibt die Antwort zurück (wirft AIError)."""
    url, headers, body = build_chat_request(profile, messages, system_prompt=system_prompt)
    return _send_json_request(url, headers, body, profile, opener=opener)


def test_connection(profile: dict, opener=None) -> tuple[bool, str]:
    """Prüft das Profil mit einem kurzen Ping-Prompt; gibt (ok, Meldung) zurück."""
    try:
        reply = run_ai_prompt(profile, "Reply only with: OK", opener=opener)
        preview = reply.replace("\n", " ")[:60]
        return True, tr("Verbindung erfolgreich ({reply})", reply=preview)
    except AIError as err:
        return False, str(err)
