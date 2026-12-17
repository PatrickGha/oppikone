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
MODES = ("letters", "words", "sentences", "creative", "terminal", "bonus")


def achievement_status(db, username):
    completed = dict(db.execute(
        "SELECT mode, COUNT(*) FROM attempts WHERE username = ? AND passed GROUP BY mode",
        (username,),
    ))
    total = sum(completed.values())
    earned = []
    if total:
        earned.append("Ensimmäinen askel")
    if sum(completed.get(mode, 0) for mode in ("letters", "words", "sentences")) >= 5:
        earned.append("Näppäintaituri")
    if completed.get("terminal", 0) >= 5:
        earned.append("Päätepolun tutkija")
    if total >= 5:
        earned.append("Tarinaseikkailu")
    return earned, total >= 5


class Practice:
    def __init__(self, path, rng=None, clock=time.monotonic):
        self.path = Path(path)
        self.rng = rng or random.Random()
        self.clock = clock
        self.pending = {}

    def request(self, username, message):
        with progress.database(self.path, "rw") as db:
            profile = db.execute(
                "SELECT role, autostart FROM profiles WHERE username = ?", (username,)
            ).fetchone()
            if profile is None:
                raise ValueError("Tälle käyttäjälle ei ole Oppikone-profiilia.")
            role, autostart = profile
            action = message.get("action")
            if action == "status":
                count = db.execute(
                    "SELECT COUNT(*) FROM attempts WHERE username = ?",
                    (username,),
                ).fetchone()[0]
                if role == "parent":
                    autostart = db.execute(
                        "SELECT COALESCE(MIN(autostart), 1) FROM profiles WHERE role = 'child'"
                    ).fetchone()[0]
                latest = db.execute("""
                    SELECT accuracy, wpm FROM attempts
                    WHERE username = ? AND accuracy IS NOT NULL ORDER BY id DESC LIMIT 1
                """, (username,)).fetchone()
                achievements, bonus = achievement_status(db, username)
                return {"role": role, "autostart": bool(autostart), "count": count,
                        "achievements": achievements, "bonus": bonus, "latest": latest}
            if action == "settings":
                if role != "parent" or type(message.get("enabled")) is not bool:
                    raise ValueError("Vain vanhempi voi muuttaa käynnistysasetusta.")
                db.execute("UPDATE profiles SET autostart = ? WHERE role = 'child'",
                           (message["enabled"],))
                return {}
            if action == "begin":
                return self.begin(db, username, message.get("mode"))
            if action == "answer":
                return self.answer(db, username, message.get("text"), message.get("file"))
            raise ValueError("Tuntematon toiminto.")

    def begin(self, db, username, mode):
        if mode not in MODES:
            raise ValueError("Tuntematon harjoitus.")
        if mode == "bonus" and not achievement_status(db, username)[1]:
            raise ValueError("Tarinaseikkailu avautuu viidennen onnistuneen harjoituksen jälkeen.")
        hint = ""
        output = setting = ""
        if mode == "letters":
            stats = {char: (total, hits) for char, total, hits in db.execute(
                "SELECT letter, total, hits FROM letters WHERE username = ?", (username,)
            )}
            target = prompt = lessons.typing_prompt(stats, self.rng)
        elif mode == "terminal":
            completed = db.execute(
                "SELECT COUNT(*) FROM attempts WHERE username = ? AND mode = 'terminal' AND passed",
                (username,),
            ).fetchone()[0]
            exercise = lessons.terminal_exercise(completed, self.rng)
            prompt, target, hint, output, setting = (exercise[key] for key in
                                                     ("prompt", "expected", "hint", "output", "setting"))
        else:
            samples = {"words": lessons.WORDS, "sentences": lessons.SENTENCES,
                       "creative": lessons.CREATIVE, "bonus": lessons.BONUS_STORIES}
            target = prompt = (" ".join(self.rng.sample(samples[mode], k=5))
                               if mode == "words" else self.rng.choice(samples[mode]))
        self.pending[username] = (mode, target, output, setting, self.clock())
        return {"prompt": prompt, "hint": hint, "edit": bool(setting)}

    def answer(self, db, username, text, file_contents):
        if not isinstance(text, str) or not text.strip() or len(text) > 4000:
            raise ValueError("Kirjoita vastaus (1–4000 merkkiä).")
        if username not in self.pending:
            raise ValueError("Valitse ensin harjoitus.")
        mode, target, output, setting, start = self.pending[username]
        now = self.clock()
        accuracy = wpm = None
        if mode == "terminal":
            passed = lessons.terminal_matches(target, text)
            if setting:
                passed = passed and isinstance(file_contents, str) and file_contents.strip() == setting
        elif mode in ("creative", "bonus"):
            passed = len(text.split()) >= 8
        else:
            stats, accuracy, wpm = lessons.typing_result(target, text, now - start)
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
        if passed or mode not in ("terminal", "creative", "bonus"):
            self.pending.pop(username)
        return {"passed": passed, "accuracy": accuracy, "wpm": wpm,
                "output": output if passed else ""}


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
