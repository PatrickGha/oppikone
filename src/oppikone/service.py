"""Local practice service. The kernel supplies the identity for every request."""

import json
from pathlib import Path
import pwd
import random
import socket
import socketserver
import struct
import sys
import time

import lessons
import progress

SOCKET_PATH = "/run/oppikone/practice.sock"
MAX_REQUEST = 16384
WRITING_MODES = ("words", "sentences")
DEFAULT_TYPING = {"target_wpm": 20, "reset_seconds": 15, "punctuation": True,
                  "capitals": True, "theme": "dark", "mode": "words", "layout": "fi"}


def typing_preferences(db, username):
    row = db.execute("SELECT target_wpm, reset_seconds, punctuation, capitals, theme, mode, layout FROM typing_preferences WHERE username=?", (username,)).fetchone()
    if row is None:
        return DEFAULT_TYPING.copy()
    return dict(zip(DEFAULT_TYPING, (row[0], row[1], bool(row[2]), bool(row[3]), row[4], row[5], row[6])))


def save_typing_preferences(db, username, message):
    target = message.get("target_wpm")
    reset = message.get("reset_seconds")
    punctuation = message.get("punctuation")
    capitals = message.get("capitals")
    theme = message.get("theme")
    previous = typing_preferences(db, username)
    mode = message.get("mode", previous["mode"])
    layout = message.get("layout", previous["layout"])
    if (type(target) is not int or not 1 <= target <= 300 or
            type(reset) is not int or not 0 <= reset <= 600 or
            type(punctuation) is not bool or type(capitals) is not bool or
            theme not in ("dark", "light") or mode not in WRITING_MODES or layout not in ("fi", "us")):
        raise ValueError("Virheelliset kirjoitusasetukset.")
    db.execute("""INSERT INTO typing_preferences(username, target_wpm, reset_seconds, punctuation, capitals, theme, mode, layout)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(username) DO UPDATE SET target_wpm=excluded.target_wpm,
        reset_seconds=excluded.reset_seconds, punctuation=excluded.punctuation,
        capitals=excluded.capitals, theme=excluded.theme, mode=excluded.mode, layout=excluded.layout""",
        (username, target, reset, punctuation, capitals, theme, mode, layout))
    return typing_preferences(db, username)


class Practice:
    def __init__(self, path, rng=None, clock=time.monotonic):
        self.path = Path(path)
        self.rng = rng or random.Random()
        self.clock = clock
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
                    WHERE username=? AND mode IN ('words', 'sentences')
                """, (username,)).fetchone()
                latest = db.execute("""
                    SELECT accuracy, wpm FROM attempts WHERE username=?
                    AND mode IN ('words', 'sentences') ORDER BY id DESC LIMIT 1
                """, (username,)).fetchone()
                achievements = []
                if passed:
                    achievements.append("Ensimmäinen askel")
                if passed >= 5:
                    achievements.append("Näppäintaituri")
                return {"role": role, "autostart": bool(autostart), "count": count,
                        "passed": passed, "achievements": achievements, "latest": latest,
                        "typing": typing_preferences(db, username)}
            if action == "settings":
                if role != "parent" or type(message.get("enabled")) is not bool:
                    raise ValueError("Vain vanhempi voi muuttaa käynnistysasetusta.")
                db.execute("UPDATE profiles SET autostart = ? WHERE role = 'child'",
                           (message["enabled"],))
                return {}
            if action == "typing-settings":
                return save_typing_preferences(db, username, message)
            if action == "start-typing":
                pending = self.pending.get(username)
                if pending is None:
                    raise ValueError("Valitse ensin kirjoitusharjoitus.")
                self.pending[username] = (*pending[:-1], self.clock())
                return {}
            if action == "begin":
                return self.begin(db, username, message.get("mode"))
            if action == "answer":
                return self.answer(db, username, message.get("text"))
            raise ValueError("Tuntematon toiminto.")

    def begin(self, db, username, mode):
        if mode not in WRITING_MODES:
            raise ValueError("Tuntematon harjoitus.")
        preferences = typing_preferences(db, username)
        layout = preferences["layout"]
        previous = self.previous_prompts.get((username, mode, layout))
        if mode == "words":
            words = self.rng.sample(lessons.WORDS if layout == "fi" else lessons.ENGLISH_WORDS, k=5)
            target = " ".join(words)
            if target == previous:
                target = " ".join(words[1:] + words[:1])
        else:
            targets = [lessons.format_typing_prompt(text, preferences["punctuation"], preferences["capitals"])
                       for text in (lessons.SENTENCES if layout == "fi" else lessons.ENGLISH_SENTENCES)]
            target = self.rng.choice([text for text in targets if text != previous] or targets)
        self.previous_prompts[username, mode, layout] = target
        self.pending[username] = (mode, target, self.clock())
        return {"prompt": target}

    def answer(self, db, username, text):
        if not isinstance(text, str) or not text or len(text) > 4000:
            raise ValueError("Kirjoita vastaus (1–4000 merkkiä).")
        if username not in self.pending:
            raise ValueError("Valitse ensin harjoitus.")
        mode, target, start = self.pending[username]
        stats, accuracy, wpm = lessons.typing_result(target, text, self.clock() - start)
        passed = accuracy >= 85
        db.executemany("""
            INSERT INTO letters VALUES (?, ?, ?, ?)
            ON CONFLICT(username, letter) DO UPDATE
            SET total = total + excluded.total, hits = hits + excluded.hits
        """, [(username, char, count, hits) for char, (count, hits) in stats.items()])
        db.execute("""
            INSERT INTO attempts(username, mode, passed, accuracy, wpm)
            VALUES (?, ?, ?, ?, ?)
        """, (username, mode, passed, accuracy, wpm))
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
