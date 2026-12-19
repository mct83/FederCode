# -*- coding: utf-8 -*-
"""
auto_backup.py – Automatisches Crash-Backup ungespeicherter Tabs & Wiederherstellung (3.0.0).

Zweck:     Sichert ungespeicherte Änderungen periodisch in einem Backup-Ordner im
           Benutzerprofil, räumt beim sauberen Beenden/Speichern auf und bietet beim
           nächsten Start eine Wiederherstellung an, falls Absturz-Backups existieren.
           Über settings["auto_backup_enabled"] einzeln aktivier-/deaktivierbar.
Schnittstelle:
    backup_dir() -> Path
    write_backup_snapshot(entries, directory=None) -> list[Path]
    list_recovery_backups(directory=None) -> list[dict]
    clear_backups(directory=None) -> int
    AutoBackupManager(app, directory=None)
Benutzt von: v3_wiring.py, app.py.
"""

import json
import os
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from . import APP_NAME
from .i18n import tr
from .platform_keys import config_dir


def backup_dir() -> Path:
    return config_dir() / APP_NAME / "backups"


def write_backup_snapshot(entries: list[dict], directory: Path | str | None = None) -> list[Path]:
    """Schreibt genau die übergebenen ungespeicherten Tab-Einträge atomar ins Backup-Verzeichnis."""
    root = Path(directory) if directory is not None else backup_dir()
    root.mkdir(parents=True, exist_ok=True)
    # Alte Snapshot-Dateien entfernen, damit nur der aktuelle Stand liegt
    for old in root.glob("tab_*.json"):
        try:
            old.unlink()
        except OSError:
            pass
    written = []
    now = int(time.time())
    for idx, item in enumerate(entries):
        target = root / f"tab_{idx}.json"
        tmp = target.with_suffix(".tmp")
        payload = {
            "tab_index": idx,
            "path": item.get("path"),
            "content": item.get("content", ""),
            "encoding": item.get("encoding", "utf-8"),
            "newline": item.get("newline", "CRLF"),
            "timestamp": now,
        }
        try:
            tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, target)
            written.append(target)
        except OSError:
            pass
    return written


def list_recovery_backups(directory: Path | str | None = None) -> list[dict]:
    """Liest vorhandene Absturz-Backups aus dem Backup-Ordner."""
    root = Path(directory) if directory is not None else backup_dir()
    if not root.is_dir():
        return []
    found = []
    for path in sorted(root.glob("tab_*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("content"), str):
                found.append(data)
        except (OSError, ValueError):
            continue
    return found


def clear_backups(directory: Path | str | None = None) -> int:
    """Löscht alle temporären Auto-Backup-Dateien (nach sauberem Beenden/Speichern)."""
    root = Path(directory) if directory is not None else backup_dir()
    if not root.is_dir():
        return 0
    removed = 0
    for path in list(root.glob("tab_*.json")) + list(root.glob("tab_*.tmp")):
        try:
            path.unlink()
            removed += 1
        except OSError:
            pass
    return removed


class AutoBackupManager:
    """Periodisches Auto-Backup für ungespeicherte Tabs mit Crash-Wiederherstellung."""

    def __init__(self, app, directory: Path | str | None = None):
        self.app = app
        self.directory = Path(directory) if directory is not None else None
        self._job = None

    def is_enabled(self) -> bool:
        return bool(self.app.settings.get("auto_backup_enabled", True))

    def _interval_ms(self) -> int:
        sec = int(self.app.settings.get("auto_backup_interval", 30))
        return max(10, min(600, sec)) * 1000

    def start(self):
        self.stop()
        if not self.is_enabled():
            return
        try:
            self._job = self.app.root.after(self._interval_ms(), self._tick)
        except tk.TclError:
            self._job = None

    def stop(self):
        if self._job is not None:
            try:
                self.app.root.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None

    def sync_with_settings(self):
        if self.is_enabled():
            self.start()
        else:
            self.stop()
            clear_backups(self.directory)

    def snapshot_now(self) -> int:
        """Sichert alle derzeit ungespeicherten (dirty) Tabs; gibt Anzahl zurück."""
        if not self.is_enabled():
            return 0
        app = self.app
        dirty_entries = []
        if hasattr(app, "_tabs") and app._tabs:
            app._save_active_to_tab()
            for tab in app._tabs:
                if tab.get("dirty") and tab.get("content", ""):
                    dirty_entries.append({
                        "path": tab.get("path"),
                        "content": tab.get("content", ""),
                        "encoding": tab.get("encoding", "utf-8"),
                        "newline": tab.get("newline", "CRLF"),
                    })
        elif app.dirty:
            content = app.text.get("1.0", "end-1c")
            if content:
                dirty_entries.append({
                    "path": app.path, "content": content,
                    "encoding": app.encoding, "newline": app.newline,
                })
        if dirty_entries:
            write_backup_snapshot(dirty_entries, self.directory)
        else:
            clear_backups(self.directory)
        return len(dirty_entries)

    def offer_recovery(self) -> bool:
        """Bietet beim Start Wiederherstellung an, falls Absturz-Backups vorliegen."""
        if not self.is_enabled():
            return False
        backups = list_recovery_backups(self.directory)
        if not backups:
            return False
        answer = messagebox.askyesno(
            tr("Auto-Backup wiederherstellen"),
            tr("Es wurden {n} ungespeicherte Sicherung(en) aus einer früheren Sitzung gefunden.\n"
               "Möchtest du sie wiederherstellen?", n=len(backups)),
            parent=self.app.root,
        )
        if answer:
            for idx, item in enumerate(backups):
                if idx > 0 or self.app.dirty or self.app.text.get("1.0", "end-1c"):
                    self.app.new_tab()
                self.app.text.delete("1.0", "end")
                self.app.text.insert("1.0", item["content"])
                self.app.encoding = item.get("encoding", "utf-8")
                self.app.newline = item.get("newline", "CRLF")
                self.app.set_dirty(True)
            self.app.statusbar.show_message(tr("Auto-Backup wiederhergestellt."))
        clear_backups(self.directory)
        return answer

    def cleanup_on_exit(self):
        self.stop()
        clear_backups(self.directory)

    def _tick(self):
        self._job = None
        if not self.is_enabled():
            return
        try:
            if not self.app.root.winfo_exists():
                return
        except tk.TclError:
            return
        self.snapshot_now()
        self.start()
