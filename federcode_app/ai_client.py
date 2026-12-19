# -*- coding: utf-8 -*-
"""
ai_client.py – Stdlib-only HTTP-Client für OpenAI-kompatible, Anthropic- & Gemini-APIs (3.0.0).

Zweck:     Sendet Prompts an den gewählten KI-Provider ohne externe Pakete
           (nur urllib.request + json) und liefert saubere Fehlermeldungen.
Schnittstelle:
    AIError                        – strukturierter Fehler mit lesbarer Meldung
    build_request(profile, prompt) -> (url, headers, body_dict)
    parse_response(protocol, data) -> str
    run_ai_prompt(profile, prompt, opener=None) -> str
    test_connection(profile, opener=None) -> (bool, str)
Benutzt von: ai_actions.py, settings_tab_ai.py, tests/test_ai_providers.py.
"""

import json
import socket
import urllib.error
import urllib.parse
import urllib.request

from .i18n import tr


class AIError(Exception):
    """Fehler bei einer KI-Anfrage (Netz, Timeout, API-Key, Antwortformat)."""


def _is_local_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    return host in ("localhost", "127.0.0.1", "::1", "0.0.0.0") or host.endswith(".local")


def build_request(profile: dict, user_prompt: str) -> tuple[str, dict, dict]:
    """Baut (url, headers, json_payload) passend zum gewählten Protokoll."""
    protocol = profile.get("protocol", "openai_compat")
    url = (profile.get("url") or "").strip()
    model = (profile.get("model") or "").strip()
    api_key = (profile.get("api_key") or "").strip()
    system_prompt = (profile.get("system_prompt") or "").strip()

    if not url or not url.startswith(("http://", "https://")):
        raise AIError(tr("Ungültige Endpunkt-URL: Bitte mit http:// oder https:// angeben."))
    if not model:
        raise AIError(tr("Kein Modellname im Profil eingetragen."))
    if not api_key and not _is_local_url(url):
        raise AIError(tr("Für diesen Cloud-Anbieter fehlt der API-Key in den Einstellungen."))

    headers = {"Content-Type": "application/json", "User-Agent": "FederCode/3.0.0"}

    if protocol == "anthropic":
        headers["x-api-key"] = api_key
        headers["anthropic-version"] = "2023-06-01"
        body = {
            "model": model,
            "max_tokens": 2048,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        if system_prompt:
            body["system"] = system_prompt
        return url, headers, body

    if protocol == "gemini":
        final_url = url.replace("{model}", urllib.parse.quote(model, safe=""))
        if api_key:
            headers["x-goog-api-key"] = api_key
        body = {
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        }
        if system_prompt:
            body["system_instruction"] = {"parts": [{"text": system_prompt}]}
        return final_url, headers, body

    # Standard: openai_compat (Strata, LM Studio, Hermes, Grok, OpenAI, Ollama, Custom)
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    body = {"model": model, "messages": messages, "temperature": 0.3}
    return url, headers, body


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


def run_ai_prompt(profile: dict, user_prompt: str, opener=None) -> str:
    """Führt eine KI-Anfrage aus und gibt den Antworttext zurück (wirft AIError)."""
    url, headers, body = build_request(profile, user_prompt)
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


def test_connection(profile: dict, opener=None) -> tuple[bool, str]:
    """Prüft das Profil mit einem kurzen Ping-Prompt; gibt (ok, Meldung) zurück."""
    try:
        reply = run_ai_prompt(profile, "Antworte nur mit: OK", opener=opener)
        preview = reply.replace("\n", " ")[:60]
        return True, tr("Verbindung erfolgreich ({reply})", reply=preview)
    except AIError as err:
        return False, str(err)
