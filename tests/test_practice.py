import json
from contextlib import closing
import os
from pathlib import Path
import pwd
import random
import shutil
import socket
import socketserver
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest

import lessons
import progress
from service import Handler, Practice
from learning import key_progress


PROFILES = [("lapsi1", "child"), ("lapsi2", "child"),
            ("vanhempi1", "parent"), ("vanhempi2", "parent")]


class PracticeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus_dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.corpus_dir.cleanup)
        cls.corpus_path = Path(cls.corpus_dir.name) / "curriculum.sqlite3"
        builder = Path(__file__).resolve().parents[1] / "trainer/build_curriculum.py"
        subprocess.run([sys.executable, str(builder), str(cls.corpus_path)], check=True)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "progress.sqlite3"
        self.now = 1000
        self.practice = Practice(self.path, random.Random(12), lambda: self.now, self.corpus_path)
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
        self.practice = Practice(self.path, corpus_path=self.corpus_path)
        self.assertEqual(self.call("lapsi1", "status")["count"], 1)

    def test_typing_settings_and_restart_timing(self):
        settings = self.call("lapsi1", "status")["typing"]
        self.assertEqual(settings["reset_seconds"], 15)
        preferences = {**settings, "target_wpm": 25, "reset_seconds": 10,
                       "punctuation": False, "capitals": False, "theme": "light", "mode": "sentences", "layout": "fi"}
        self.assertEqual(self.call("lapsi1", "typing-settings", **preferences), preferences)
        self.assertNotEqual(self.call("lapsi2", "status")["typing"], preferences)
        self.practice = Practice(self.path, random.Random(12), lambda: self.now, self.corpus_path)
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

    def test_obsolete_practice_modes_are_unavailable(self):
        for mode in ("letters", "terminal", "creative", "bonus"):
            with self.assertRaises(ValueError):
                self.call("lapsi1", "begin", mode=mode)
        for _ in range(5):
            lesson = self.call("lapsi1", "begin", mode="sentences")
            self.assertTrue(self.call("lapsi1", "answer", text=lesson["prompt"])["passed"])
        self.assertIn("Näppäintaituri", self.call("lapsi1", "status")["achievements"])
        self.assertEqual(self.call("lapsi2", "status")["count"], 0)

    def test_version_six_preferences_and_progress_are_migrated(self):
        previous = self.call("lapsi1", "typing-settings", mode="sentences", target_wpm=35, layout="us")
        with progress.database(self.path, "rw") as db:
            db.execute("ALTER TABLE typing_preferences RENAME TO new_preferences")
            db.execute("""CREATE TABLE typing_preferences(username TEXT PRIMARY KEY REFERENCES profiles(username),
                target_wpm INTEGER NOT NULL, reset_seconds INTEGER NOT NULL, punctuation INTEGER NOT NULL,
                capitals INTEGER NOT NULL, theme TEXT NOT NULL, mode TEXT CHECK(mode IN ('words','sentences')), layout TEXT)""")
            db.execute("INSERT INTO typing_preferences SELECT username,target_wpm,reset_seconds,punctuation,capitals,theme,mode,layout FROM new_preferences")
            db.execute("DROP TABLE new_preferences")
            db.execute("ALTER TABLE attempts DROP COLUMN duration_seconds")
            db.execute("ALTER TABLE attempts DROP COLUMN completed_on")
            db.execute("DROP TABLE typing_key_stats")
            db.execute("DROP TABLE typing_book_progress")
            db.execute("PRAGMA user_version=6")
        progress.initialize(self.path, PROFILES)
        self.assertEqual(self.call("lapsi1", "status")["typing"], previous)
        self.call("lapsi1", "typing-settings", mode="guided")
        self.assertEqual(self.call("lapsi1", "status")["typing"]["mode"], "guided")

    def test_book_corpus_and_independent_reading_positions(self):
        for layout, count in (("fi", 37), ("us", 44)):
            books = self.call("lapsi1", "books", layout=layout)["books"]
            self.assertEqual(len(books), count)
            self.assertTrue(all(book["count"] > 0 and book["source"].startswith("https://") for book in books))
        books = self.call("lapsi1", "books", layout="fi")["books"]
        book = next(book for book in books if book["title"] == "Hamlet")
        self.call("lapsi1", "typing-settings", mode="book", book_fi=book["id"], lesson_words=1)
        first = self.call("lapsi1", "begin", mode="book")
        self.assertEqual(first["book"]["position"], 0)
        with progress.database(self.corpus_path, "ro") as db:
            first_text, second_text = [row[0] for row in db.execute("SELECT text FROM typing_passages WHERE book_id=? ORDER BY position LIMIT 2", (book["id"],))]
        self.assertEqual(first["prompt"], first_text)
        with self.assertRaises(ValueError):
            self.call("lapsi1", "answer", text=first_text[:1])
        renewed = self.call("lapsi1", "begin", mode="book")
        with self.assertRaises(ValueError):
            self.call("lapsi1", "answer", text=first_text, lesson_id=first["lesson_id"])
        self.call("lapsi1", "answer", text=first_text, lesson_id=renewed["lesson_id"])
        self.practice = Practice(self.path, corpus_path=self.corpus_path)
        second = self.call("lapsi1", "begin", mode="book")
        self.assertEqual((second["prompt"], second["book"]["position"]), (second_text, 1))
        self.call("lapsi2", "typing-settings", mode="book", book_fi=book["id"], lesson_words=1)
        self.assertEqual(self.call("lapsi2", "begin", mode="book")["prompt"], first_text)
        self.call("lapsi1", "restart-book", book_id=book["id"])
        self.assertEqual(self.call("lapsi1", "begin", mode="book")["prompt"], first_text)
        with progress.database(self.path, "rw") as db:
            db.execute("INSERT INTO typing_book_progress(username,book_id,position) VALUES (?,?,?)", ("lapsi1", book["id"], book["count"] - 1))
        self.call("lapsi1", "typing-settings", lesson_words=30)
        last = self.call("lapsi1", "begin", mode="book")
        self.call("lapsi1", "answer", text=last["prompt"])
        self.assertTrue(self.call("lapsi1", "begin", mode="book")["finished"])

    def test_random_words_and_sentences_come_from_books(self):
        for layout in ("fi", "us"):
            self.call("lapsi1", "typing-settings", layout=layout, capital_percent=0, punctuation_percent=0, lesson_words=20)
            words = self.call("lapsi1", "begin", mode="words")["prompt"].split()
            rng_state = self.practice.rng.getstate()
            passages = self.practice.corpus.random_passages(layout, 21, self.practice.rng)
            self.practice.rng.setstate(rng_state)
            selection = lessons.select_passages((text for text, _ in passages), 20)
            sentence = self.call("lapsi1", "begin", mode="sentences")
            self.assertEqual(sentence["prompt"], selection.text)
            used = selection.completed + bool(selection.offset)
            self.assertEqual({source["id"] for source in sentence["sources"]}, {book["id"] for _, book in passages[:used]})
            with progress.database(self.corpus_path, "ro") as db:
                for word in words:
                    self.assertIsNotNone(db.execute("SELECT 1 FROM typing_words WHERE language=? AND word=?", (layout, word)).fetchone())

    def test_book_word_target_and_clause_resume(self):
        corpus_path = self.path.with_name("test-corpus.sqlite3")
        shutil.copyfile(self.corpus_path, corpus_path)
        book_id = 999999
        short_passages = ["One two three four five.", "One two three four five six seven eight.",
                          "One two three four.", "One two three four five."]
        clauses = ["One two three four five six seven eight nine,",
                   "Ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen;",
                   "Nineteen twenty twentyone twentytwo twentythree twentyfour twentyfive twentysix twentyseven twentyeight."]
        long_passage = " ".join(clauses)
        passages = [*short_passages, long_passage, "And the book ends here."]
        with progress.database(corpus_path, "rw") as db:
            db.execute("INSERT INTO typing_books VALUES (?,?,?,?,?,?,?)", (book_id, "us", "Test", "Test", "", "https://example.com", len(passages)))
            db.executemany("INSERT INTO typing_passages VALUES (?,?,?)", ((book_id, i, passage) for i, passage in enumerate(passages)))
        self.practice = Practice(self.path, corpus_path=corpus_path)
        self.call("lapsi1", "typing-settings", mode="book", layout="us", book_us=book_id, lesson_words=18)
        self.assertEqual(self.call("lapsi1", "begin", mode="book")["prompt"], " ".join(short_passages[:3]))
        self.call("lapsi1", "typing-settings", lesson_words=20)
        first = self.call("lapsi1", "begin", mode="book")
        self.assertEqual(first["prompt"], " ".join(short_passages))
        self.call("lapsi1", "answer", text=first["prompt"], lesson_id=first["lesson_id"])
        self.call("lapsi1", "typing-settings", lesson_words=9)
        second = self.call("lapsi1", "begin", mode="book")
        self.assertEqual(second["prompt"], clauses[0])
        self.assertEqual(self.call("lapsi1", "begin", mode="book")["prompt"], clauses[0])
        self.call("lapsi1", "answer", text=second["prompt"])
        self.practice = Practice(self.path, corpus_path=corpus_path)
        self.call("lapsi1", "typing-settings", punctuation=False)
        third = self.call("lapsi1", "begin", mode="book")
        self.assertEqual(third["prompt"], clauses[1].removesuffix(";"))
        self.assertEqual(third["book"]["position"], 4)
        self.call("lapsi1", "answer", text=third["prompt"])
        self.call("lapsi1", "typing-settings", lesson_words=10, punctuation=True)
        fourth = self.call("lapsi1", "begin", mode="book")
        self.assertEqual(fourth["prompt"], clauses[2])
        self.call("lapsi1", "answer", text=fourth["prompt"])
        self.assertEqual(self.call("lapsi1", "begin", mode="book")["prompt"], passages[5])

    def test_version_seven_book_position_migrates(self):
        with progress.database(self.path, "rw") as db:
            db.execute("INSERT INTO typing_book_progress(username,book_id,position) VALUES (?,?,?)", ("lapsi1", 15632, 9))
            db.execute("ALTER TABLE typing_book_progress DROP COLUMN offset")
            db.execute("PRAGMA user_version=7")
        progress.initialize(self.path, PROFILES)
        with progress.database(self.path, "ro") as db:
            self.assertEqual(db.execute("SELECT position,offset FROM typing_book_progress WHERE username='lapsi1'").fetchone(), (9, 0))

    def test_guided_progress_unlocks_letters_and_tracks_errors(self):
        first = self.call("lapsi1", "begin", mode="guided")
        included = {key["letter"] for key in first["learning"]["keys"] if key["included"]}
        self.assertEqual(len(included), 6)
        self.assertTrue(set(first["prompt"].replace(" ", "")) <= included)
        for _ in range(35):
            lesson = self.call("lapsi1", "begin", mode="guided")
            prompt = lesson["prompt"]
            self.now += len(prompt) * .1
            self.call("lapsi1", "answer", text=prompt, samples=[[i, 100, True] for i in range(len(prompt))])
            if sum(key["included"] for key in self.call("lapsi1", "status")["learning"]["keys"]) > 6:
                break
        state = self.call("lapsi1", "status")
        self.assertGreater(sum(key["included"] for key in state["learning"]["keys"]), 6)
        self.assertGreater(state["daily_seconds"], 0)
        self.assertEqual(sum(key["included"] for key in self.call("lapsi2", "status")["learning"]["keys"]), 6)
        # Correcting an error with Backspace still counts that physical error.
        prompt = self.call("lapsi1", "begin", mode="guided")["prompt"]
        self.now += 10
        result = self.call("lapsi1", "answer", text=prompt, samples=[[0, 100, False]] + [[i, 100, True] for i in range(len(prompt))])
        self.assertLess(result["accuracy"], 100)
        self.call("lapsi1", "typing-settings", layout="us")
        self.assertEqual(sum(key["samples"] for key in self.call("lapsi1", "status")["learning"]["keys"]), 0)

    def test_recover_keys_and_target_speed_change(self):
        alphabet = self.practice.corpus.alphabet("fi")
        preferences = self.call("lapsi1", "status")["typing"]
        with progress.database(self.path, "rw") as db:
            db.executemany("INSERT INTO typing_key_stats VALUES (?,?,?,?,?,?,?)",
                           (("lapsi1", "fi", letter, 10, 400, 1, 400) for letter in alphabet[:6]))
            db.execute("UPDATE typing_key_stats SET mean_ms=1000 WHERE username=? AND letter=?", ("lapsi1", alphabet[0]))
            relaxed = key_progress(db, "lapsi1", "fi", alphabet, {**preferences, "recover_keys": False})
            strict = key_progress(db, "lapsi1", "fi", alphabet, {**preferences, "recover_keys": True})
            faster = key_progress(db, "lapsi1", "fi", alphabet, {**preferences, "target_wpm": 40})
            home = key_progress(db, "lapsi2", "fi", alphabet, {**preferences, "home_row": True})
        self.assertEqual(relaxed["focus"], alphabet[6])
        self.assertEqual(strict["focus"], alphabet[0])
        self.assertEqual(sum(key["included"] for key in relaxed["keys"]), 7)
        self.assertEqual(sum(key["included"] for key in strict["keys"]), 6)
        self.assertEqual(sum(key["included"] for key in faster["keys"]), 6)
        self.assertTrue(all(key["letter"] in "asdfghjklöä" for key in home["keys"] if key["included"]))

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
            self.assertEqual(db.execute("SELECT id, username, mode, passed, accuracy, wpm FROM attempts").fetchall(), prior)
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
    def test_nearest_complete_passages(self):
        passages = ["One two three four five.", "One two three four five six seven eight.",
                    "One two three four.", "One two three four five."]
        self.assertEqual(lessons.select_passages(passages, 20).words, 22)
        self.assertEqual(lessons.select_passages(passages, 18).words, 17)
        self.assertEqual(lessons.select_passages(passages, 18).completed, 3)
        self.assertEqual(lessons.word_count("One -- two, three."), 3)

    def test_clause_boundaries_only_when_more_than_four_words_off(self):
        passage = "One two three four, five six seven eight."
        self.assertEqual(lessons.select_passages([passage], 4).text, passage)
        long = "One two three four; five six seven eight nine ten eleven twelve."
        result = lessons.select_passages([long], 4)
        self.assertEqual((result.text, result.words, result.completed, result.offset), ("One two three four;", 4, 0, len("One two three four;")))
        self.assertEqual(lessons.select_passages([long[result.offset:]], 8).text, "five six seven eight nine ten eleven twelve.")
        first = "One two three four five."
        long_next = "One two three four five six seven eight, nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty."
        result = lessons.select_passages([first, long_next], 13)
        self.assertEqual((result.words, result.completed), (13, 1))
        self.assertEqual(result.text, first + " One two three four five six seven eight,")

    def test_typing_metrics(self):
        hits, accuracy, wpm = lessons.typing_result("aä ö", "aä o", 12)
        self.assertEqual((accuracy, wpm, hits["ä"], hits["ö"]), (75, 3, (1, 1), (1, 0)))

    def test_schema_upgrade_preserves_legacy_progress(self):
        with tempfile.TemporaryDirectory() as state:
            path = Path(state) / "progress.sqlite3"
            with closing(sqlite3.connect(path)) as db, db:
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
