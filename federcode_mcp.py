#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
federcode_mcp.py – Eigenständiger MCP-Server (JSON-RPC 2.0 über stdio) für FederCode 3.0.0.

Zweck:     Ermöglicht Grok Bot, Claude, Hermes Agent, Strata und anderen MCP-Clients
           sicheren Zugriff auf Dateien im gewählten Arbeitsordner (Lesen, Suchen,
           Auflisten und sichere Änderungs-Vorschläge ohne stilles Überschreiben).
           100 % Python-Standardbibliothek.
Schnittstelle:
    CLI: python federcode_mcp.py --workspace <ordner>
    Klasse MCPServer(workspace) mit handle_message(msg: dict) -> dict | None
"""

import argparse
import difflib
import fnmatch
import json
import os
import sys
from pathlib import Path

from federcode_app import APP_NAME, VERSION

PROTOCOL_VERSION = "2024-11-05"
MAX_READ_BYTES = 512_000
MAX_LIST_FILES = 200
MAX_SEARCH_HITS = 100

TOOLS = [
    {
        "name": "get_app_info",
        "description": "Gibt Name, Version und Arbeitsordner von FederCode zurück.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "list_workspace_files",
        "description": "Listet Dateien im Arbeitsordner auf (optional Unterordner & Muster).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "subdir": {"type": "string", "description": "Relativer Unterordner"},
                "pattern": {"type": "string", "description": "Glob-Muster, z. B. *.py"},
            },
        },
    },
    {
        "name": "read_file",
        "description": "Liest eine Textdatei im Arbeitsordner (optional Zeilenbereich).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relativer Dateipfad"},
                "start_line": {"type": "integer", "minimum": 1},
                "end_line": {"type": "integer", "minimum": 1},
            },
            "required": ["path"],
        },
    },
    {
        "name": "search_text",
        "description": "Sucht einen Text im Arbeitsordner und liefert Datei + Zeilennummer.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Suchbegriff"},
                "case_sensitive": {"type": "boolean", "default": False},
                "pattern": {"type": "string", "description": "Optionales Dateimuster"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "propose_edit",
        "description": "Erstellt einen Unified-Diff-Vorschlag für eine Datei (optional als .federcode-proposal speichern, überschreibt nie das Original).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relativer Dateipfad"},
                "new_content": {"type": "string", "description": "Vorgeschlagener neuer Inhalt"},
                "save_proposal": {"type": "boolean", "default": False},
            },
            "required": ["path", "new_content"],
        },
    },
]


class MCPServer:
    """Schlanker JSON-RPC-2.0-MCP-Server mit strikter Arbeitsordner-Grenze."""

    def __init__(self, workspace: str | Path):
        self.workspace = Path(workspace).resolve()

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
            "app": APP_NAME,
            "version": VERSION,
            "workspace": str(self.workspace),
            "tools": [t["name"] for t in TOOLS],
        }

    def _tool_list_files(self, args: dict) -> dict:
        subdir = args.get("subdir") or ""
        pattern = args.get("pattern") or "*"
        root = self._safe_path(subdir) if subdir else self.workspace
        if not root.is_dir():
            raise ValueError(f"Ordner nicht gefunden: {subdir}")
        found = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != "__pycache__")
            for fname in sorted(filenames):
                if fnmatch.fnmatch(fname, pattern):
                    rel = Path(dirpath, fname).relative_to(self.workspace).as_posix()
                    found.append(rel)
                    if len(found) >= MAX_LIST_FILES:
                        return {"files": found, "truncated": True}
        return {"files": found, "truncated": False}

    def _tool_read_file(self, args: dict) -> dict:
        target = self._safe_path(args.get("path", ""))
        if not target.is_file():
            raise ValueError(f"Datei nicht gefunden: {args.get('path')}")
        raw = target.read_bytes()
        truncated = len(raw) > MAX_READ_BYTES
        text = raw[:MAX_READ_BYTES].decode("utf-8", errors="replace")
        lines = text.splitlines()
        start = max(1, int(args.get("start_line") or 1))
        end = int(args.get("end_line") or len(lines))
        slice_lines = lines[start - 1 : end]
        return {
            "path": target.relative_to(self.workspace).as_posix(),
            "total_lines": len(lines),
            "start_line": start,
            "end_line": min(end, len(lines)),
            "truncated": truncated,
            "content": "\n".join(slice_lines),
        }

    def _tool_search_text(self, args: dict) -> dict:
        query = args.get("query") or ""
        if not query:
            raise ValueError("Suchbegriff darf nicht leer sein.")
        case_sensitive = bool(args.get("case_sensitive", False))
        pattern = args.get("pattern") or "*"
        needle = query if case_sensitive else query.lower()
        hits = []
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
                    hay = line if case_sensitive else line.lower()
                    if needle in hay:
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
            old_text.splitlines(keepends=True),
            new_content.splitlines(keepends=True),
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
            "get_app_info": self._tool_get_app_info,
            "list_workspace_files": self._tool_list_files,
            "read_file": self._tool_read_file,
            "search_text": self._tool_search_text,
            "propose_edit": self._tool_propose_edit,
        }
        if name not in handlers:
            raise ValueError(f"Unbekanntes Tool: {name}")
        return handlers[name](args or {})

    def handle_message(self, msg: dict) -> dict | None:
        """Verarbeitet eine JSON-RPC-2.0-Nachricht und gibt die Antwort (oder None) zurück."""
        if not isinstance(msg, dict):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
        req_id = msg.get("id")
        method = msg.get("method", "")
        params = msg.get("params") or {}

        if method == "notifications/initialized":
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": f"{APP_NAME}-mcp", "version": VERSION},
                },
            }
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        if method == "tools/call":
            try:
                data = self.call_tool(params.get("name", ""), params.get("arguments") or {})
                text = json.dumps(data, ensure_ascii=False, indent=2)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": text}], "isError": False},
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True},
                }
        if req_id is None:
            return None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }


def serve_stdio(workspace: str | Path, stdin=None, stdout=None) -> None:
    """Liest zeilenweise JSON-RPC-2.0-Anfragen von stdin und schreibt Antworten nach stdout."""
    inp = stdin or sys.stdin
    out = stdout or sys.stdout
    server = MCPServer(workspace)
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
    parser = argparse.ArgumentParser(description="FederCode MCP-Server (stdio)")
    parser.add_argument(
        "--workspace",
        default=os.environ.get("FEDERCODE_WORKSPACE", os.getcwd()),
        help="Arbeitsordner für Dateizugriffe",
    )
    args = parser.parse_args(argv)
    serve_stdio(args.workspace)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
