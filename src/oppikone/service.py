"""Local practice service. The kernel supplies the identity for every request."""

import json
from dataclasses import dataclass, field
from datetime import date
import math
from pathlib import Path
import pwd
import random
import secrets
import socket
import socketserver
import sqlite3
import struct
import sys
import time

import lessons
import progress
from learning import key_progress, update_keys, guided_lesson, format_words
from typing_corpus import Corpus
from typing_settings import WRITING_MODES, typing_preferences, save_typing_preferences

SOCKET_PATH = "/run/oppikone/practice.sock"
MAX_REQUEST = 256 * 1024
CURRICULUM_PATH = Path(__file__).resolve().parent / "trainer/curriculum.sqlite3"


@dataclass
class PendingLesson:
    mode: str
    target: str
    layout: str
    start: float
    book_id: int = 0
    next_position: int = 0
    next_offset: int = 0
    token: str = field(default_factory=lambda: secrets.token_hex(12))


class Practice:
    def __init__(self, path, rng=None, clock=time.monotonic, corpus_path=CURRICULUM_PATH):
        self.path = Path(path)
        self.rng = rng or random.Random()
        self.clock = clock
        self.corpus = Corpus(corpus_path)
        self.pending = {}
        self.previous_prompts = {}

    def request(self, username, message):
        with progress.database(self.path, "rw") as db:
            profile = db.execute(
                "SELECT role, autostart FROM profiles WHERE username = ?", (username,)
            ).fetchone()
            if profile is None:
                raise ValueError("Tälle käyttäjälle ei ole Kisakirjoittaja-profiilia.")
            role, autostart = profile
            action = message.get("action")
            if action == "status":
                if role == "parent":
                    autostart = db.execute(
                        "SELECT COALESCE(MIN(autostart), 1) FROM profiles WHERE role = 'child'"
                    ).fetchone()[0]
                count, passed = db.execute("""
                    SELECT COUNT(*), COALESCE(SUM(passed), 0) FROM attempts
                    WHERE username=? AND mode IN ('guided', 'words', 'sentences', 'book')
                """, (username,)).fetchone()
                latest = db.execute("""
                    SELECT accuracy, wpm FROM attempts WHERE username=?
                    AND mode IN ('guided', 'words', 'sentences', 'book') ORDER BY id DESC LIMIT 1
                """, (username,)).fetchone()
                achievements = []
                if passed:
                    achievements.append("Ensimmäinen askel")
                if passed >= 5:
                    achievements.append("Näppäintaituri")
                preferences = typing_preferences(db, username)
                seconds = db.execute("""SELECT COALESCE(SUM(duration_seconds),0) FROM attempts
                    WHERE username=? AND completed_on=?""", (username, date.today().isoformat())).fetchone()[0]
                return {"role": role, "autostart": bool(autostart), "count": count,
                        "passed": passed, "achievements": achievements, "latest": latest,
                        "daily_seconds": seconds, "typing": preferences,
                        "learning": self.learning(db, username, preferences)}
            if action == "settings":
                if role != "parent" or type(message.get("enabled")) is not bool:
                    raise ValueError("Vain vanhempi voi muuttaa käynnistysasetusta.")
                db.execute("UPDATE profiles SET autostart = ? WHERE role = 'child'",
                           (message["enabled"],))
                return {}
            if action == "typing-settings":
                return save_typing_preferences(db, username, message, self.corpus)
            if action == "books":
                layout = message.get("layout")
                if layout not in ("fi", "us"):
                    raise ValueError("Tuntematon harjoituskieli.")
                books = self.corpus.books(layout)
                positions = {book_id: (position, offset) for book_id, position, offset in db.execute(
                    "SELECT book_id,position,offset FROM typing_book_progress WHERE username=?", (username,))}
                return {"books": [{**book, "position": positions.get(book["id"], (0, 0))[0],
                                   "offset": positions.get(book["id"], (0, 0))[1]} for book in books]}
            if action == "restart-book":
                book_id = message.get("book_id")
                if type(book_id) is not int or not any(self.corpus.book(layout, book_id) for layout in ("fi", "us")):
                    raise ValueError("Tuntematon kirja.")
                db.execute("DELETE FROM typing_book_progress WHERE username=? AND book_id=?", (username, book_id))
                self.pending.pop(username, None)
                return {}
            if action == "start-typing":
                pending = self.pending_lesson(username, message.get("lesson_id"))
                pending.start = self.clock()
                return {}
            if action == "begin":
                return self.begin(db, username, message.get("mode"))
            if action == "answer":
                return self.answer(db, username, message.get("text"), message.get("samples"), message.get("lesson_id"))
            raise ValueError("Tuntematon toiminto.")

    def learning(self, db, username, preferences):
        layout = preferences["layout"]
        return key_progress(db, username, layout, self.corpus.alphabet(layout), preferences)

    def begin(self, db, username, mode):
        if mode not in WRITING_MODES:
            raise ValueError("Tuntematon harjoitus.")
        preferences = typing_preferences(db, username)
        layout = preferences["layout"]
        previous = self.previous_prompts.get((username, mode, layout))
        book_id, next_position, next_offset = 0, 0, 0
        target_words = preferences["lesson_words"]
        details = {}
        if mode == "guided":
            state = self.learning(db, username, preferences)
            target = guided_lesson(self.corpus, layout, state, preferences, self.rng)
            details["learning"] = state
        elif mode == "words":
            words = self.corpus.random_words(layout, preferences["lesson_words"], self.rng)
            target = format_words(words, preferences, self.rng)
        elif mode == "sentences":
            for _ in range(3):
                passages = self.corpus.random_passages(layout, target_words + 1, self.rng)
                selection = lessons.select_passages((text for text, _ in passages), target_words)
                target = lessons.format_typing_prompt(selection.text, preferences["punctuation"], preferences["capitals"])
                if target != previous:
                    break
            used = selection.completed + bool(selection.offset)
            sources = list({book["id"]: book for _, book in passages[:used]}.values())
            details["source"] = sources[0]
            details["sources"] = sources
        else:
            books = self.corpus.books(layout)
            book = next((book for book in books if book["id"] == preferences[f"book_{layout}"]), books[0])
            book_id = book["id"]
            row = db.execute("SELECT position,offset FROM typing_book_progress WHERE username=? AND book_id=?", (username, book_id)).fetchone()
            position, offset = row if row else (0, 0)
            details["book"] = {**book, "position": position, "offset": offset}
            if position >= book["count"]:
                self.pending.pop(username, None)
                return {"prompt": "", "finished": True, **details}
            passages = self.corpus.book_passages(book_id, position, target_words + 1)
            passages[0] = passages[0][offset:]
            selection = lessons.select_passages(passages, target_words)
            next_position = position + selection.completed
            if selection.offset:
                next_offset = selection.offset + (offset if selection.completed == 0 else 0)
            details["book"].update(end_position=next_position, end_offset=next_offset)
            target = lessons.format_typing_prompt(selection.text, preferences["punctuation"], preferences["capitals"])
        self.previous_prompts[username, mode, layout] = target
        pending = PendingLesson(mode, target, layout, self.clock(), book_id, next_position, next_offset)
        self.pending[username] = pending
        return {"prompt": target, "lesson_id": pending.token, **details}

    def pending_lesson(self, username, token):
        pending = self.pending.get(username)
        if pending is None or (token is not None and token != pending.token):
            raise ValueError("Harjoitus on vaihtunut. Avaa harjoitus uudelleen.")
        return pending

    def answer(self, db, username, text, samples=None, token=None):
        pending = self.pending_lesson(username, token)
        if not isinstance(text, str) or not text or len(text) != len(pending.target) or len(text) > 4000:
            raise ValueError("Kirjoita harjoitus loppuun.")
        elapsed = max(0, self.clock() - pending.start)
        stats, accuracy, wpm = lessons.typing_result(pending.target, text, elapsed)
        if samples is None:
            interval = max(20, elapsed * 1000 / len(text))
            samples = [(position, interval, expected == typed)
                       for position, (expected, typed) in enumerate(zip(pending.target, text))]
        else:
            if not isinstance(samples, list) or not 1 <= len(samples) <= 8000:
                raise ValueError("Virheelliset näppäintiedot.")
            for sample in samples:
                if not isinstance(sample, (tuple, list)) or len(sample) != 3:
                    raise ValueError("Virheelliset näppäintiedot.")
                position, milliseconds, hit = sample
                if (type(position) is not int or not 0 <= position < len(text) or type(hit) is not bool or
                        (milliseconds is not None and (type(milliseconds) not in (float, int)
                         or not math.isfinite(milliseconds) or not 0 <= milliseconds <= 600000))):
                    raise ValueError("Virheelliset näppäintiedot.")
            accuracy = min(accuracy, round(100 * sum(hit for _, _, hit in samples) / len(samples)))
        passed = accuracy >= 85
        update_keys(db, username, pending.layout, pending.target, samples)
        db.executemany("""
            INSERT INTO letters VALUES (?, ?, ?, ?)
            ON CONFLICT(username, letter) DO UPDATE
            SET total = total + excluded.total, hits = hits + excluded.hits
        """, [(username, char, count, hits) for char, (count, hits) in stats.items()])
        db.execute("""INSERT INTO attempts(username,mode,passed,accuracy,wpm,duration_seconds,completed_on)
            VALUES (?,?,?,?,?,?,?)""", (username, pending.mode, passed, accuracy, wpm, round(elapsed), date.today().isoformat()))
        if pending.book_id:
            db.execute("""INSERT INTO typing_book_progress(username,book_id,position,offset) VALUES (?,?,?,?)
                ON CONFLICT(username,book_id) DO UPDATE SET position=excluded.position,offset=excluded.offset""",
                (username, pending.book_id, pending.next_position, pending.next_offset))
        self.pending.pop(username)
        return {"passed": passed, "accuracy": accuracy, "wpm": wpm}


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(2)
        try:
            credentials = self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
            _, uid, _ = struct.unpack("3i", credentials)
            username = pwd.getpwuid(uid).pw_name
            line = self.rfile.readline(MAX_REQUEST + 1)
            if len(line) > MAX_REQUEST or not line.endswith(b"\n"):
                raise ValueError("Virheellinen pyyntö.")
            message = json.loads(line.decode())
            if not isinstance(message, dict):
                raise ValueError("Virheellinen pyyntö.")
            result = self.server.practice.request(username, message)
        except (ValueError, KeyError) as error:
            result = {"error": str(error) if type(error) is ValueError
                      else "Virheellinen pyyntö."}
        except sqlite3.Error:
            result = {"error": "Harjoitustietokantaa ei voitu lukea. Tarkista Oppikoneen asennus."}
        except (TimeoutError, ConnectionResetError):
            return
        try:
            self.wfile.write(json.dumps(result).encode() + b"\n")
        except (BrokenPipeError, ConnectionResetError):
            return


def main():
    path = Path(SOCKET_PATH)
    path.unlink(missing_ok=True)
    with socketserver.UnixStreamServer(str(path), Handler) as server:
        server.practice = Practice(sys.argv[1])
        path.chmod(0o666)
        server.serve_forever()


if __name__ == "__main__":
    main()
