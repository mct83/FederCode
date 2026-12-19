# -*- coding: utf-8 -*-
"""
code_folding.py – Optionales Code-Folding für Python und JSON (3.3.0).

Zweck:     Berechnet faltbare Blöcke anhand von Einrückungsebenen (Python: def, class,
           if/elif/else, for, while, try/except/finally, with, match/case) sowie
           geschweiften/eckigen Klammern (JSON: {...}, [...]). Blendet Zeilen per
           Tkinter-Tag (elide=True) aus, sodass der echte Dokumenttext beim Speichern
           100 % unverändert bleibt.
Schnittstelle:
    find_foldable_blocks(text, lang) -> dict[int, int]  (1-basierte Start- -> Endzeile)
    CodeFoldingManager(app):
        .toggle_fold(line=None) -> bool
        .fold_line(line) -> bool
        .unfold_line(line) -> bool
        .unfold_all() -> int
        .folded_lines() -> set[int]
        .on_gutter_double_click(event)
        .sync_with_settings()
Benutzt von: v33_wiring.py, tests/test_v33_features.py.
"""

import re
import tkinter as tk

from .i18n import tr

_PY_BLOCK_RE = re.compile(
    r"^\s*(?:async\s+)?(?:def|class|if|elif|else|for|while|try|except|finally|with|match|case)\b.*:\s*(?:#.*)?$"
)
_FOLD_PREFIX = "fc_fold_"
_FOLD_MARK_TAG = "fc_fold_head"


def _find_python_blocks(lines: list[str]) -> dict[int, int]:
    blocks: dict[int, int] = {}
    total = len(lines)
    for i, line in enumerate(lines):
        if not _PY_BLOCK_RE.match(line):
            continue
        base_indent = len(line) - len(line.lstrip(" \t"))
        end = i
        for j in range(i + 1, total):
            raw = lines[j]
            stripped = raw.strip()
            if not stripped:
                continue
            indent = len(raw) - len(raw.lstrip(" \t"))
            if indent <= base_indent:
                break
            end = j
        if end > i:
            blocks[i + 1] = end + 1
    return blocks


def _find_json_blocks(lines: list[str]) -> dict[int, int]:
    blocks: dict[int, int] = {}
    stack: list[tuple[str, int]] = []
    in_str = False
    esc = False
    for lineno, line in enumerate(lines, 1):
        for ch in line:
            if esc:
                esc = False
                continue
            if ch == "\\" and in_str:
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch in "{[":
                stack.append((ch, lineno))
            elif ch in "}]" and stack:
                opener, start_ln = stack[-1]
                if (opener == "{" and ch == "}") or (opener == "[" and ch == "]"):
                    stack.pop()
                    if lineno > start_ln and start_ln not in blocks:
                        blocks[start_ln] = lineno
    return blocks


def find_foldable_blocks(text: str, lang: str = "python") -> dict[int, int]:
    """Ermittelt faltbare Blöcke (Startzeile -> Endzeile, 1-basiert) für Python/JSON."""
    lines = (text or "").splitlines()
    if not lines:
        return {}
    lg = (lang or "").lower()
    if lg == "python":
        return _find_python_blocks(lines)
    if lg == "json":
        return _find_json_blocks(lines)
    first = next((ln.strip() for ln in lines if ln.strip()), "")
    if first.startswith(("{", "[")):
        return _find_json_blocks(lines)
    return _find_python_blocks(lines)


class CodeFoldingManager:
    """Verwaltet gefaltete Code-Blöcke über Tk-Elide-Tags (Dokument bleibt unverändert)."""

    def __init__(self, app):
        self.app = app
        self._folded: dict[int, int] = {}
        self._blocks_cache: tuple[int, str, dict[int, int]] | None = None
        self._apply_theme()

    def _apply_theme(self):
        c = self.app.c
        self.app.text.tag_configure(
            _FOLD_MARK_TAG,
            background=c.get("active_line", c["panel_bg"]),
            underline=True,
        )

    def sync_with_settings(self):
        self._apply_theme()
        if not self.app.settings.get("code_folding_enabled", True):
            self.unfold_all()
        self._blocks_cache = None
        self.app.editor.schedule_gutter()

    def folded_lines(self) -> set[int]:
        return set(self._folded.keys())

    def _blocks(self) -> dict[int, int]:
        ver = getattr(self.app, "version", 0)
        lang = getattr(self.app, "lang", "plain")
        if self._blocks_cache and self._blocks_cache[0] == ver and self._blocks_cache[1] == lang:
            return self._blocks_cache[2]
        text = self.app.text.get("1.0", "end-1c")
        blocks = find_foldable_blocks(text, lang)
        self._blocks_cache = (ver, lang, blocks)
        return blocks

    def gutter_markers(self) -> dict[int, bool]:
        """Liefert {zeile: ist_gefaltet} für klickbare Pfeile (▾/▸) bei Python & JSON."""
        if not self.app.settings.get("code_folding_enabled", True):
            return {}
        if not self.app.settings.get("code_folding_arrows", True):
            return {}
        lang = getattr(self.app, "lang", "plain")
        if lang not in ("python", "json"):
            return {}
        blocks = self._blocks()
        return {ln: (ln in self._folded) for ln in blocks}

    def on_gutter_arrow_click(self, line: int) -> bool:
        """Schaltet den Block per Einzelklick auf einen Pfeil im Zeilennummern-Rand um."""
        if line in self.gutter_markers():
            self.toggle_fold(line)
            return True
        return False

    def _enclosing_start(self, line: int, blocks: dict[int, int]) -> int | None:
        if line in blocks:
            return line
        candidates = [st for st, en in blocks.items() if st <= line <= en]
        return max(candidates) if candidates else None

    def fold_line(self, line: int) -> bool:
        if not self.app.settings.get("code_folding_enabled", True):
            return False
        blocks = self._blocks()
        start = self._enclosing_start(line, blocks)
        if start is None or start in self._folded:
            return False
        end = blocks[start]
        tag = f"{_FOLD_PREFIX}{start}"
        self.app.text.tag_configure(tag, elide=True)
        self.app.text.tag_add(tag, f"{start + 1}.0", f"{end + 1}.0")
        self.app.text.tag_add(_FOLD_MARK_TAG, f"{start}.0", f"{start}.end")
        self._folded[start] = end
        self.app.editor.schedule_gutter()
        return True

    def unfold_line(self, line: int) -> bool:
        target = None
        if line in self._folded:
            target = line
        else:
            for st, en in self._folded.items():
                if st <= line <= en:
                    target = st
                    break
        if target is None:
            return False
        tag = f"{_FOLD_PREFIX}{target}"
        self.app.text.tag_delete(tag)
        self.app.text.tag_remove(_FOLD_MARK_TAG, f"{target}.0", f"{target}.end")
        self._folded.pop(target, None)
        self.app.editor.schedule_gutter()
        return True

    def toggle_fold(self, line: int | None = None) -> bool:
        if not self.app.settings.get("code_folding_enabled", True):
            self.app.statusbar.show_message(tr("Code-Folding ist in den Einstellungen deaktiviert"))
            return False
        if line is None:
            line = int(self.app.text.index("insert").split(".")[0])
        if line in self._folded:
            self.unfold_line(line)
            self.app.statusbar.show_message(tr("Block in Zeile {n} entfaltet", n=line))
            return True
        if self.fold_line(line):
            self.app.statusbar.show_message(tr("Block in Zeile {n} gefaltet", n=line))
            return True
        self.app.statusbar.show_message(tr("Kein faltbarer Block an dieser Zeile"))
        return False

    def unfold_all(self) -> int:
        count = len(self._folded)
        for st in list(self._folded.keys()):
            self.app.text.tag_delete(f"{_FOLD_PREFIX}{st}")
        self.app.text.tag_remove(_FOLD_MARK_TAG, "1.0", "end")
        self._folded.clear()
        self.app.editor.schedule_gutter()
        return count

    def on_gutter_double_click(self, event):
        if not self.app.settings.get("code_folding_enabled", True):
            return None
        try:
            idx = self.app.text.index(f"@0,{event.y}")
            line = int(idx.split(".")[0])
        except (tk.TclError, ValueError):
            return None
        self.toggle_fold(line)
        return "break"
