#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
federcode_mcp.py – Eigenständiger MCP-Server (JSON-RPC 2.0 über stdio) für FederCode 3.5.0.

Zweck:     Ermöglicht Grok Bot, Claude, Hermes Agent, Strata und anderen MCP-Clients
           sicheren Zugriff auf Dateien im Arbeitsordner (Lesen, Suchen, Auflisten,
           Unified-Diff-Vorschläge ohne Überschreiben). Standard-System-Prompt auf
           Englisch mit wählbarer Antwortsprache (DE/EN). 100 % stdlib.
Schnittstelle:
    DEFAULT_MCP_SYSTEM_PROMPT
    get_mcp_response_language() -> str
    get_mcp_system_prompt(response_language=None) -> str
    CLI: python federcode_mcp.py --workspace <ordner>
    Klasse MCPServer(workspace, response_language=None) mit handle_message(msg) -> dict | None
"""

import argparse
import difflib
import fnmatch
import json
import os
import sys
from pathlib import Path

from federcode_app import APP_NAME, VERSION
from federcode_app.ai_providers import RESPONSE_LANGUAGE_INSTRUCTIONS
from federcode_app.settings import load_settings

PROTOCOL_VERSION = "2024-11-05"
MAX_READ_BYTES = 512_000
MAX_LIST_FILES = 200
MAX_SEARCH_HITS = 100

DEFAULT_MCP_SYSTEM_PROMPT = (
    "You are an assistant connected to the FederCode editor via MCP. "
    "Use the workspace tools to inspect files, search code, and propose safe unified-diff edits "
    "without overwriting files directly."
)

TOOLS = [
    {"name": "get_app_info",
     "description": "Returns FederCode app name, version, workspace path, system prompt, and response language.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "list_workspace_files",
     "description": "Lists files in the workspace folder (optional subdir and glob pattern).",
     "inputSchema": {"type": "object", "properties": {
         "subdir": {"type": "string", "description": "Relative subdirectory"},
         "pattern": {"type": "string", "description": "Glob pattern, e.g. *.py"},
     }}},
    {"name": "read_file",
     "description": "Reads a text file inside the workspace (optional line range).",
     "inputSchema": {"type": "object", "required": ["path"], "properties": {
         "path": {"type": "string", "description": "Relative file path"},
         "start_line": {"type": "integer", "minimum": 1},
         "end_line": {"type": "integer", "minimum": 1},
     }}},
    {"name": "search_text",
     "description": "Searches text across workspace files and returns file paths with line numbers.",
     "inputSchema": {"type": "object", "required": ["query"], "properties": {
         "query": {"type": "string", "description": "Search query"},
         "case_sensitive": {"type": "boolean", "default": False},
         "pattern": {"type": "string", "description": "Optional filename glob pattern"},
     }}},
    {"name": "propose_edit",
     "description": "Creates a unified-diff edit proposal (optionally saved as .federcode-proposal; never overwrites originals).",
     "inputSchema": {"type": "object", "required": ["path", "new_content"], "properties": {
         "path": {"type": "string", "description": "Relative file path"},
         "new_content": {"type": "string", "description": "Proposed new file content"},
         "save_proposal": {"type": "boolean", "default": False},
     }}},
]


def get_mcp_response_language() -> str:
    """Liest die KI-Antwortsprache aus FEDERCODE_AI_LANG oder der FederCode-Config."""
    env_lang = os.environ.get("FEDERCODE_AI_LANG", "").strip().lower()
    if env_lang in RESPONSE_LANGUAGE_INSTRUCTIONS:
        return env_lang
    try:
        cfg_lang = str(load_settings().get("ai_response_language", "de")).strip().lower()
        if cfg_lang in RESPONSE_LANGUAGE_INSTRUCTIONS:
            return cfg_lang
    except Exception:
        pass
    return "de"


def get_mcp_system_prompt(response_language: str | None = None) -> str:
    """Liefert den englischen MCP-System-Prompt mit gewählter Antwortsprache (DE/EN)."""
    lang = (response_language or get_mcp_response_language()).strip().lower()
    if lang not in RESPONSE_LANGUAGE_INSTRUCTIONS:
        lang = "de"
    return f"{DEFAULT_MCP_SYSTEM_PROMPT} {RESPONSE_LANGUAGE_INSTRUCTIONS[lang]}"


class MCPServer:
    """Schlanker JSON-RPC-2.0-MCP-Server mit strikter Arbeitsordner-Grenze."""

    def __init__(self, workspace: str | Path, response_language: str | None = None):
        self.workspace = Path(workspace).resolve()
        self._response_language = response_language

    def effective_language(self) -> str:
        lang = (self._response_language or get_mcp_response_language()).strip().lower()
        return lang if lang in RESPONSE_LANGUAGE_INSTRUCTIONS else "de"

    def system_prompt(self) -> str:
        return get_mcp_system_prompt(self.effective_language())

    def _safe_path(self, rel_path: str) -> Path:
        if not rel_path or not isinstance(rel_path, str):
            raise ValueError("Pfad fehlt.")
        candidate = (self.workspace / rel_path).resolve()
        try:
            candidate.relative_to(self.workspace)
        except ValueError as exc:
            raise ValueError("Zugriff außerhalb des Arbeitsordners ist nicht erlaubt.") from exc
        return candidate

    def _tool_get_app_info(self, _args: dict) -> dict:
        return {
            "app": APP_NAME, "version": VERSION, "workspace": str(self.workspace),
            "tools": [t["name"] for t in TOOLS],
            "ai_response_language": self.effective_language(),
            "system_prompt": self.system_prompt(),
        }

    def _tool_list_files(self, args: dict) -> dict:
        subdir, pattern = args.get("subdir") or "", args.get("pattern") or "*"
        root = self._safe_path(subdir) if subdir else self.workspace
        if not root.is_dir():
            raise ValueError(f"Ordner nicht gefunden: {subdir}")
        found = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != "__pycache__")
            for fname in sorted(filenames):
                if fnmatch.fnmatch(fname, pattern):
                    found.append(Path(dirpath, fname).relative_to(self.workspace).as_posix())
                    if len(found) >= MAX_LIST_FILES:
                        return {"files": found, "truncated": True}
        return {"files": found, "truncated": False}

    def _tool_read_file(self, args: dict) -> dict:
        target = self._safe_path(args.get("path", ""))
        if not target.is_file():
            raise ValueError(f"Datei nicht gefunden: {args.get('path')}")
        raw = target.read_bytes()
        lines = raw[:MAX_READ_BYTES].decode("utf-8", errors="replace").splitlines()
        start = max(1, int(args.get("start_line") or 1))
        end = int(args.get("end_line") or len(lines))
        return {
            "path": target.relative_to(self.workspace).as_posix(),
            "total_lines": len(lines), "start_line": start, "end_line": min(end, len(lines)),
            "truncated": len(raw) > MAX_READ_BYTES, "content": "\n".join(lines[start - 1 : end]),
        }

    def _tool_search_text(self, args: dict) -> dict:
        query = args.get("query") or ""
        if not query:
            raise ValueError("Suchbegriff darf nicht leer sein.")
        case_sensitive = bool(args.get("case_sensitive", False))
        pattern, needle, hits = args.get("pattern") or "*", (query if case_sensitive else query.lower()), []
        for dirpath, dirnames, filenames in os.walk(self.workspace):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != "__pycache__")
            for fname in sorted(filenames):
                if not fnmatch.fnmatch(fname, pattern):
                    continue
                fpath = Path(dirpath, fname)
                try:
                    raw = fpath.read_bytes()
                    if b"\x00" in raw[:1024] or len(raw) > MAX_READ_BYTES:
                        continue
                    text = raw.decode("utf-8", errors="replace")
                except OSError:
                    continue
                rel = fpath.relative_to(self.workspace).as_posix()
                for idx, line in enumerate(text.splitlines(), 1):
                    if needle in (line if case_sensitive else line.lower()):
                        hits.append({"path": rel, "line": idx, "text": line[:240]})
                        if len(hits) >= MAX_SEARCH_HITS:
                            return {"hits": hits, "truncated": True}
        return {"hits": hits, "truncated": False}

    def _tool_propose_edit(self, args: dict) -> dict:
        target = self._safe_path(args.get("path", ""))
        new_content = args.get("new_content")
        if not isinstance(new_content, str):
            raise ValueError("new_content muss ein Text sein.")
        old_text = target.read_text(encoding="utf-8", errors="replace") if target.is_file() else ""
        rel = target.relative_to(self.workspace).as_posix()
        diff = "".join(difflib.unified_diff(
            old_text.splitlines(keepends=True), new_content.splitlines(keepends=True),
            fromfile=f"a/{rel}", tofile=f"b/{rel}",
        ))
        saved_as = None
        if args.get("save_proposal"):
            prop_path = self._safe_path(rel + ".federcode-proposal")
            prop_path.parent.mkdir(parents=True, exist_ok=True)
            prop_path.write_text(new_content, encoding="utf-8")
            saved_as = prop_path.relative_to(self.workspace).as_posix()
        return {"path": rel, "diff": diff, "saved_proposal": saved_as}

    def call_tool(self, name: str, args: dict) -> dict:
        handlers = {
            "get_app_info": self._tool_get_app_info, "list_workspace_files": self._tool_list_files,
            "read_file": self._tool_read_file, "search_text": self._tool_search_text,
            "propose_edit": self._tool_propose_edit,
        }
        if name not in handlers:
            raise ValueError(f"Unbekanntes Tool: {name}")
        return handlers[name](args or {})

    def handle_message(self, msg: dict) -> dict | None:
        """Verarbeitet eine JSON-RPC-2.0-Nachricht und gibt die Antwort (oder None) zurück."""
        if not isinstance(msg, dict):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
        req_id, method, params = msg.get("id"), msg.get("method", ""), msg.get("params") or {}
        if method == "notifications/initialized":
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "initialize":
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}, "prompts": {}},
                "serverInfo": {"name": f"{APP_NAME}-mcp", "version": VERSION},
                "instructions": self.system_prompt(),
            }}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        if method == "prompts/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "prompts": [{"name": "federcode_system", "description": "Default FederCode MCP system prompt"}]
            }}
        if method == "prompts/get":
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "messages": [{"role": "user", "content": {"type": "text", "text": self.system_prompt()}}]
            }}
        if method == "tools/call":
            try:
                data = self.call_tool(params.get("name", ""), params.get("arguments") or {})
                return {"jsonrpc": "2.0", "id": req_id, "result": {
                    "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}],
                    "isError": False,
                }}
            except Exception as exc:
                return {"jsonrpc": "2.0", "id": req_id, "result": {
                    "content": [{"type": "text", "text": str(exc)}], "isError": True,
                }}
        if req_id is None:
            return None
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def serve_stdio(workspace: str | Path, stdin=None, stdout=None) -> None:
    """Liest zeilenweise JSON-RPC-2.0-Anfragen von stdin und schreibt Antworten nach stdout."""
    inp, out, server = stdin or sys.stdin, stdout or sys.stdout, MCPServer(workspace)
    for raw_line in inp:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            resp = server.handle_message(msg)
        if resp is not None:
            out.write(json.dumps(resp, ensure_ascii=False) + "\n")
            out.flush()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="FederCode MCP Server (stdio)")
    parser.add_argument("--workspace", default=os.environ.get("FEDERCODE_WORKSPACE", os.getcwd()),
                        help="Workspace folder for file access")
    args = parser.parse_args(argv)
    serve_stdio(args.workspace)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
