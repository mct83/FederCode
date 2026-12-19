# -*- coding: utf-8 -*-
"""
test_watch_backup.py – Tests für Datei-Überwachung & Auto-Backup inkl. Ein/Aus-Schalter (3.0.0).

Zweck:     Prüft, dass beide Features einzeln aktivier-/deaktivierbar sind, externe
           Änderungen erkannt werden und ungespeicherte Tabs sauber gesichert/wiederhergestellt werden.
Schnittstelle: unittest.TestCase / GuiTestCase
"""

import os
import tempfile
import unittest
from unittest import mock

from federcode_app.auto_backup import (
    AutoBackupManager, clear_backups, list_recovery_backups, write_backup_snapshot,
)
from tests.gui_base import GuiTestCase


class TestAutoBackupUnit(unittest.TestCase):
    def test_snapshot_list_and_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_backup_snapshot([{"path": None, "content": "Ungespeichert 123"}], tmp)
            found = list_recovery_backups(tmp)
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0]["content"], "Ungespeichert 123")
            self.assertGreaterEqual(clear_backups(tmp), 1)
            self.assertEqual(list_recovery_backups(tmp), [])


class TestWatchAndBackupGui(GuiTestCase):
    def test_file_watch_respects_toggle(self):
        p = self.write("watch.txt", b"Alt")
        self.app.open_path(p, ask=False)
        with open(p, "wb") as f:
            f.write(b"Extern geaendert!")
        os.utime(p, (os.path.getatime(p) + 5, os.path.getmtime(p) + 5))

        # Deaktiviert -> keine Erkennung / Nachfrage
        self.app.settings["file_watch_enabled"] = False
        self.assertFalse(self.app.file_watcher.poll_once())

        # Aktiviert -> erkennt Änderung und ruft check_disk_change auf
        self.app.settings["file_watch_enabled"] = True
        with mock.patch("federcode_app.file_actions.messagebox.askyesno", return_value=True):
            self.assertTrue(self.app.file_watcher.poll_once())
        self.assertEqual(self.content(), "Extern geaendert!")

    def test_auto_backup_snapshot_and_toggle(self):
        with tempfile.TemporaryDirectory() as tmp:
            mgr = AutoBackupManager(self.app, directory=tmp)
            self.app.text.delete("1.0", "end"); self.app.text.insert("1.0", "Wichtiger Entwurf")
            self.app.set_dirty(True)

            self.app.settings["auto_backup_enabled"] = False
            self.assertEqual(mgr.snapshot_now(), 0)
            self.assertEqual(list_recovery_backups(tmp), [])

            self.app.settings["auto_backup_enabled"] = True
            self.assertEqual(mgr.snapshot_now(), 1)
            self.assertEqual(list_recovery_backups(tmp)[0]["content"], "Wichtiger Entwurf")
            mgr.cleanup_on_exit()
            self.assertEqual(list_recovery_backups(tmp), [])


if __name__ == "__main__":
    unittest.main()
