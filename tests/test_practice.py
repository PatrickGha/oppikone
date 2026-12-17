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

    def test_bonus_story_is_local_to_profile_and_optional(self):
        self.assertIn(self.call("lapsi1", "begin", mode="creative")["prompt"], lessons.CREATIVE)
        with self.assertRaises(ValueError):
            self.call("lapsi1", "begin", mode="bonus")
        for _ in range(5):
            lesson = self.call("lapsi1", "begin", mode="sentences")
            self.assertTrue(self.call("lapsi1", "answer", text=lesson["prompt"])["passed"])
        self.assertIn("Näppäintaituri", self.call("lapsi1", "status")["achievements"])
        self.assertIn(self.call("lapsi1", "begin", mode="bonus")["prompt"], lessons.BONUS_STORIES)
        self.assertFalse(self.call("lapsi2", "status")["bonus"])
        progress.reset(self.path, "lapsi1")
        self.assertFalse(self.call("lapsi1", "status")["bonus"])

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
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 3)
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

    def test_terminal_repetition_review_and_configuration_edit(self):
        modes = []
        nano = False
        for _ in range(13):
            lesson = self.call("lapsi1", "begin", mode="terminal")
            command = lesson["hint"]
            modes.append(command.split()[0])
            self.assertFalse(self.call("lapsi1", "answer", text=command + "; ls")["passed"])
            if lesson["edit"]:
                nano = True
                self.assertFalse(self.call("lapsi1", "answer", text=command, file="kieli=oletus")["passed"])
                setting = lesson["prompt"].split("riviksi ")[1].split(".")[0]
                result = self.call("lapsi1", "answer", text=command, file=setting + "\n")
            else:
                result = self.call("lapsi1", "answer", text=command)
            self.assertTrue(result["passed"])
        self.assertEqual(modes[:4], ["pwd", "ls", "pwd", "cd"])
        self.assertIn(modes[4], modes[:4])
        self.assertTrue(nano)
        self.assertEqual(self.call("lapsi2", "begin", mode="terminal")["hint"], "pwd")

    def test_creative_writing_and_targeted_reset(self):
        self.call("lapsi1", "begin", mode="creative")
        self.assertFalse(self.call("lapsi1", "answer", text="Olipa kerran.")["passed"])
        self.assertTrue(self.call("lapsi1", "answer",
                                  text="Olipa kerran pieni kissa joka asui suuressa talossa.")["passed"])
        self.call("lapsi2", "begin", mode="terminal")
        self.call("lapsi2", "answer", text="pwd")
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
    def test_letter_adaptation_and_metrics(self):
        first = set(lessons.LETTER_GROUPS[0])
        self.assertEqual(set(lessons.typing_prompt({}, random.Random(4))) - {" "}, first)
        stats = {letter: (10, 10) for letter in first}
        self.assertTrue(set(lessons.typing_prompt(stats, random.Random(4))) & set("eno"))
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
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 3)
            backup, = path.parent.glob("progress-before-upgrade-*")
            with progress.database(backup, "ro") as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
