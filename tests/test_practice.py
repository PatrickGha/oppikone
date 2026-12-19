import json
import os
from pathlib import Path
import pwd
import random
import socket
import socketserver
import sqlite3
import tempfile
import threading
import unittest

import lessons
import progress
from service import Handler, Practice


PROFILES = [("lapsi1", "child"), ("lapsi2", "child"),
            ("vanhempi1", "parent"), ("vanhempi2", "parent")]


class PracticeTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "progress.sqlite3"
        self.now = 1000
        self.practice = Practice(self.path, random.Random(12), lambda: self.now)
        progress.initialize(self.path, PROFILES)

    def call(self, username, action, **values):
        return self.practice.request(username, {"action": action, **values})

    def test_scoring_and_achievements_persist_for_both_roles(self):
        for name in ("lapsi1", "vanhempi1"):
            lesson = self.call(name, "begin", mode="words")
            self.now += 30
            result = self.call(name, "answer", text=lesson["prompt"])
            self.assertEqual(result["accuracy"], 100)
            self.assertEqual(result["wpm"], round(len(lesson["prompt"]) / 2.5))
            with self.assertRaises(ValueError):
                self.call(name, "answer", text=lesson["prompt"])
            status = self.call(name, "status")
            self.assertEqual(status["achievements"], ["Ensimmäinen askel"])
            self.assertNotIn("minutes", status)
        self.assertEqual(self.call("lapsi2", "status")["count"], 0)
        self.assertEqual(self.call("vanhempi2", "status")["count"], 0)
        self.practice = Practice(self.path)
        self.assertEqual(self.call("lapsi1", "status")["count"], 1)

    def test_typing_settings_and_restart_timing(self):
        settings = self.call("lapsi1", "status")["typing"]
        self.assertEqual(settings["reset_seconds"], 15)
        preferences = {"target_wpm": 25, "reset_seconds": 10,
                       "punctuation": False, "capitals": False, "theme": "light", "mode": "sentences", "layout": "fi"}
        self.assertEqual(self.call("lapsi1", "typing-settings", **preferences), preferences)
        self.assertNotEqual(self.call("lapsi2", "status")["typing"], preferences)
        self.practice = Practice(self.path, random.Random(12), lambda: self.now)
        self.assertEqual(self.call("lapsi1", "status")["typing"], preferences)
        lesson = self.call("lapsi1", "begin", mode="sentences")
        self.assertEqual(lesson["prompt"], lesson["prompt"].lower())
        self.assertNotIn(".", lesson["prompt"])
        self.now += 60
        self.call("lapsi1", "start-typing")
        self.now += 15
        self.call("lapsi1", "start-typing")  # First keystroke after an idle reset.
        self.now += 10
        result = self.call("lapsi1", "answer", text=lesson["prompt"])
        self.assertEqual(result["wpm"], round(len(lesson["prompt"]) * 60 / 50))
        self.assertEqual(self.call("lapsi1", "status")["count"], 1)
        with self.assertRaises(ValueError):
            self.call("lapsi1", "typing-settings", **{**preferences, "reset_seconds": -1})

    def test_v4_typing_preferences_gain_default_mode(self):
        preferences = self.call("lapsi1", "status")["typing"]
        self.call("lapsi1", "typing-settings", **{**preferences, "target_wpm": 35})
        with progress.database(self.path, "rw") as db:
            db.execute("ALTER TABLE typing_preferences DROP COLUMN mode")
            db.execute("PRAGMA user_version = 4")
        progress.initialize(self.path, PROFILES)
        self.assertEqual(self.call("lapsi1", "status")["typing"]["mode"], "words")
        self.assertEqual(self.call("lapsi1", "status")["typing"]["target_wpm"], 35)

    def test_basic_keyboard_layouts_and_upgrade(self):
        preferences = self.call("lapsi1", "status")["typing"]
        self.assertEqual(preferences["layout"], "fi")
        self.call("lapsi1", "typing-settings", **{**preferences, "layout": "us"})
        for mode in ("words", "sentences"):
            prompt = self.call("lapsi1", "begin", mode=mode)["prompt"]
            self.assertTrue(prompt.isascii())
        self.assertEqual(self.call("lapsi1", "status")["typing"]["layout"], "us")
        with self.assertRaises(ValueError):
            self.call("lapsi1", "typing-settings", **{**preferences, "layout": "dvorak"})
        with progress.database(self.path, "rw") as db:
            db.execute("ALTER TABLE typing_preferences DROP COLUMN layout")
            db.execute("PRAGMA user_version=5")
        progress.initialize(self.path, PROFILES)
        self.assertEqual(self.call("lapsi1", "status")["typing"], preferences)

    def test_only_word_and_sentence_practice_is_available(self):
        for mode in ("letters", "terminal", "creative", "bonus"):
            with self.assertRaises(ValueError):
                self.call("lapsi1", "begin", mode=mode)
        for _ in range(5):
            lesson = self.call("lapsi1", "begin", mode="sentences")
            self.assertTrue(self.call("lapsi1", "answer", text=lesson["prompt"])["passed"])
        self.assertIn("Näppäintaituri", self.call("lapsi1", "status")["achievements"])
        self.assertEqual(self.call("lapsi2", "status")["count"], 0)

    def test_v2_upgrade_preserves_learning_and_drops_network_reward(self):
        self.call("vanhempi1", "settings", enabled=False)
        lesson = self.call("lapsi1", "begin", mode="sentences")
        self.call("lapsi1", "answer", text=lesson["prompt"])
        with progress.database(self.path, "rw") as db:
            db.execute("ALTER TABLE attempts ADD COLUMN expires INTEGER NOT NULL DEFAULT 0")
            db.execute("UPDATE attempts SET expires = 2000")
            db.execute("PRAGMA user_version = 2")
            prior = db.execute("SELECT id, username, mode, passed, accuracy, wpm FROM attempts").fetchall()
            letters = db.execute("SELECT * FROM letters").fetchall()
        progress.initialize(self.path, PROFILES)
        progress.initialize(self.path, PROFILES)
        with progress.database(self.path, "ro") as db:
            self.assertEqual(db.execute("SELECT * FROM attempts").fetchall(), prior)
            self.assertEqual(db.execute("SELECT * FROM letters").fetchall(), letters)
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], progress.SCHEMA_VERSION)
        self.assertFalse(self.call("lapsi1", "status")["autostart"])
        self.assertEqual(self.call("lapsi1", "status")["achievements"], ["Ensimmäinen askel"])
        backup, = self.path.parent.glob("progress-before-upgrade-*")
        with progress.database(backup, "ro") as db:
            self.assertEqual(db.execute("SELECT expires FROM attempts").fetchone(), (2000,))

    def test_parent_can_disable_child_autostart(self):
        self.assertTrue(self.call("lapsi1", "status")["autostart"])
        with self.assertRaises(ValueError):
            self.call("lapsi1", "settings", enabled=False)
        self.call("vanhempi1", "settings", enabled=False)
        progress.initialize(self.path, PROFILES)
        for username in ("lapsi1", "lapsi2", "vanhempi2"):
            self.assertFalse(self.call(username, "status")["autostart"])

    def test_targeted_reset_and_legacy_attempts(self):
        for username in ("lapsi1", "lapsi2"):
            lesson = self.call(username, "begin", mode="words")
            self.call(username, "answer", text=lesson["prompt"])
        with progress.database(self.path, "rw") as db:
            db.execute("INSERT INTO attempts(username, mode, passed) VALUES ('lapsi1', 'terminal', 1)")
        self.assertEqual(self.call("lapsi1", "status")["count"], 1)
        progress.reset(self.path, "lapsi1")
        self.assertEqual(self.call("lapsi1", "status")["count"], 0)
        self.assertEqual(self.call("lapsi2", "status")["count"], 1)
        backup, = self.path.parent.glob("progress-before-reset-*")
        with progress.database(backup, "ro") as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 3)

    def test_socket_uses_peer_identity(self):
        username = pwd.getpwuid(os.getuid()).pw_name
        progress.initialize(self.path, [(username, "child")])
        address = str(self.path.parent / "practice.sock")
        with socketserver.UnixStreamServer(address, Handler) as server:
            server.practice = self.practice
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            try:
                with socket.socket(socket.AF_UNIX) as client:
                    client.settimeout(3)
                    client.connect(address)
                    client.sendall(b'{"action":"status","username":"vanhempi1"}\n')
                    with client.makefile() as response:
                        self.assertEqual(json.load(response)["role"], "child")
            finally:
                thread.join(3)
            self.assertFalse(thread.is_alive())


class LessonsTest(unittest.TestCase):
    def test_typing_metrics(self):
        hits, accuracy, wpm = lessons.typing_result("aä ö", "aä o", 12)
        self.assertEqual((accuracy, wpm, hits["ä"], hits["ö"]), (75, 3, (1, 1), (1, 0)))

    def test_schema_upgrade_preserves_legacy_progress(self):
        with tempfile.TemporaryDirectory() as state:
            path = Path(state) / "progress.sqlite3"
            with sqlite3.connect(path) as db:
                db.executescript("""
                    CREATE TABLE profiles (username TEXT PRIMARY KEY, role TEXT NOT NULL);
                    CREATE TABLE completions (username TEXT, challenge TEXT);
                    INSERT INTO profiles VALUES ('lapsi1', 'child');
                    INSERT INTO completions VALUES ('lapsi1', 'old');
                    PRAGMA user_version=1;
                """)
            progress.initialize(path, PROFILES)
            progress.initialize(path, PROFILES)
            with progress.database(path, "ro") as db:
                self.assertEqual(db.execute("SELECT * FROM completions").fetchall(),
                                 [("lapsi1", "old")])
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], progress.SCHEMA_VERSION)
            backup, = path.parent.glob("progress-before-upgrade-*")
            with progress.database(backup, "ro") as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
