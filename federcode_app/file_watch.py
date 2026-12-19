# -*- coding: utf-8 -*-
"""
file_watch.py – Periodische Datei-Überwachung für extern geänderte Dateien (3.0.0).

Zweck:     Prüft im Hintergrund leichtgewichtig (os.stat mtime_ns/size per root.after),
           ob die aktuell geöffnete Datei extern verändert wurde, und stößt
           app.check_disk_change() an. Vollständig über settings["file_watch_enabled"]
           aktivier- und deaktivierbar.
Schnittstelle:
    FileWatcher(app, interval_ms=2500)
        start() / stop() / sync_with_settings() / poll_once() -> bool
Benutzt von: v3_wiring.py.
"""

import os
import tkinter as tk


class FileWatcher:
    """Leichtgewichtiger Polling-Wächter für geöffnete Dateien."""

    def __init__(self, app, interval_ms: int = 2500):
        self.app = app
        self.interval_ms = max(500, int(interval_ms))
        self._job = None

    def is_enabled(self) -> bool:
        return bool(self.app.settings.get("file_watch_enabled", True))

    def start(self):
        self.stop()
        if not self.is_enabled():
            return
        try:
            self._job = self.app.root.after(self.interval_ms, self._tick)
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
            if self._job is None:
                self.start()
        else:
            self.stop()

    def poll_once(self) -> bool:
        """Prüft einmalig auf externe Änderung; gibt True zurück, wenn eine erkannt wurde."""
        if not self.is_enabled():
            return False
        app = self.app
        if not app.path or getattr(app, "_disk_stamp", None) is None or app._asking_disk:
            return False
        try:
            st = os.stat(app.path)
            stamp = (st.st_mtime_ns, st.st_size)
        except OSError:
            return False
        if stamp != app._disk_stamp:
            app.check_disk_change()
            return True
        return False

    def _tick(self):
        self._job = None
        if not self.is_enabled():
            return
        try:
            if not self.app.root.winfo_exists():
                return
        except tk.TclError:
            return
        self.poll_once()
        self.start()
