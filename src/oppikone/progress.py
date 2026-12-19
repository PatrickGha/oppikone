"""Provision and maintain the local Oppikone progress database."""

import argparse
from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3
import tempfile

SCHEMA_VERSION = 8


def connect(path, mode):
    db = sqlite3.connect(f"{path.resolve().as_uri()}?mode={mode}", uri=True)
    db.execute("PRAGMA foreign_keys = ON")
    return db


@contextmanager
def database(path, mode):
    with closing(connect(path, mode)) as db, db:
        yield db


def initialize(path, profiles):
    with database(path, "rwc") as db:
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            db.execute("""
                CREATE TABLE profiles (
                    username TEXT PRIMARY KEY,
                    role TEXT NOT NULL CHECK (role IN ('child', 'parent'))
                )
            """)
            db.execute("""
                CREATE TABLE completions (
                    username TEXT NOT NULL REFERENCES profiles(username),
                    challenge TEXT NOT NULL,
                    completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (username, challenge)
                )
            """)
        elif version not in (1, 2, 3, 4, 5, 6, 7, SCHEMA_VERSION):
            raise ValueError(f"Edistymistietokannan versiota ei tueta: {version}")

        if 0 < version < SCHEMA_VERSION:
            backup_database(path, "progress-before-upgrade-")

        if version < 2:
            db.execute("ALTER TABLE profiles ADD COLUMN autostart INTEGER NOT NULL DEFAULT 1")
            db.execute("""
                CREATE TABLE letters (
                    username TEXT NOT NULL REFERENCES profiles(username),
                    letter TEXT NOT NULL,
                    total INTEGER NOT NULL,
                    hits INTEGER NOT NULL,
                    PRIMARY KEY (username, letter)
                )
            """)
            db.execute("""
                CREATE TABLE attempts (
                    id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL REFERENCES profiles(username),
                    mode TEXT NOT NULL,
                    passed INTEGER NOT NULL,
                    accuracy INTEGER,
                    wpm INTEGER
                )
            """)
            db.execute("CREATE INDEX attempts_profile ON attempts(username, mode)")
        elif version == 2:
            db.execute("ALTER TABLE attempts DROP COLUMN expires")

        if version < 4:
            db.execute("""
                CREATE TABLE IF NOT EXISTS typing_preferences (
                    username TEXT PRIMARY KEY REFERENCES profiles(username),
                    target_wpm INTEGER NOT NULL,
                    reset_seconds INTEGER NOT NULL,
                    punctuation INTEGER NOT NULL,
                    capitals INTEGER NOT NULL,
                    theme TEXT NOT NULL,
                    mode TEXT NOT NULL DEFAULT 'words' CHECK (mode IN ('words', 'sentences'))
                )
            """)
        elif version == 4:
            db.execute("ALTER TABLE typing_preferences ADD COLUMN mode TEXT NOT NULL DEFAULT 'words' CHECK (mode IN ('words', 'sentences'))")
        if version < 6:
            columns = {row[1] for row in db.execute("PRAGMA table_info(typing_preferences)")}
            if "layout" not in columns:
                db.execute("ALTER TABLE typing_preferences ADD COLUMN layout TEXT NOT NULL DEFAULT 'fi' CHECK (layout IN ('fi', 'us'))")
        if version < 7:
            columns = {row[1] for row in db.execute("PRAGMA table_info(typing_preferences)")}
            if "extra" not in columns:
                db.execute("ALTER TABLE typing_preferences RENAME TO old_typing_preferences")
                db.execute("""CREATE TABLE typing_preferences (
                    username TEXT PRIMARY KEY REFERENCES profiles(username),
                    target_wpm INTEGER NOT NULL, reset_seconds INTEGER NOT NULL,
                    punctuation INTEGER NOT NULL, capitals INTEGER NOT NULL, theme TEXT NOT NULL,
                    mode TEXT NOT NULL CHECK(mode IN ('guided','words','sentences','book')),
                    layout TEXT NOT NULL CHECK(layout IN ('fi','us')), extra TEXT NOT NULL DEFAULT '{}'
                )""")
                db.execute("""INSERT INTO typing_preferences(username,target_wpm,reset_seconds,punctuation,capitals,theme,mode,layout)
                    SELECT username,target_wpm,reset_seconds,punctuation,capitals,theme,mode,layout FROM old_typing_preferences""")
                db.execute("DROP TABLE old_typing_preferences")
            attempt_columns = {row[1] for row in db.execute("PRAGMA table_info(attempts)")}
            if "duration_seconds" not in attempt_columns:
                db.execute("ALTER TABLE attempts ADD COLUMN duration_seconds INTEGER NOT NULL DEFAULT 0")
                db.execute("ALTER TABLE attempts ADD COLUMN completed_on TEXT")
            db.execute("""CREATE TABLE IF NOT EXISTS typing_key_stats (
                username TEXT NOT NULL REFERENCES profiles(username), layout TEXT NOT NULL,
                letter TEXT NOT NULL, samples INTEGER NOT NULL, mean_ms REAL NOT NULL,
                accuracy REAL NOT NULL, best_ms REAL, PRIMARY KEY(username,layout,letter)
            ) WITHOUT ROWID""")
            db.execute("""CREATE TABLE IF NOT EXISTS typing_book_progress (
                username TEXT NOT NULL REFERENCES profiles(username), book_id INTEGER NOT NULL,
                position INTEGER NOT NULL CHECK(position >= 0), PRIMARY KEY(username,book_id)
            ) WITHOUT ROWID""")
        if version < 8:
            columns = {row[1] for row in db.execute("PRAGMA table_info(typing_book_progress)")}
            if "offset" not in columns:
                db.execute("ALTER TABLE typing_book_progress ADD COLUMN offset INTEGER NOT NULL DEFAULT 0 CHECK(offset >= 0)")
        if version < SCHEMA_VERSION:
            db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

        db.executemany(
            "INSERT INTO profiles(username, role) VALUES (?, ?) ON CONFLICT(username) DO NOTHING",
            profiles,
        )
        for username, role in profiles:
            actual = db.execute(
                "SELECT role FROM profiles WHERE username = ?", (username,)
            ).fetchone()[0]
            if actual != role:
                raise ValueError(f"Käyttäjän {username} rooli ei täsmää")


def backup_database(path, prefix):
    # The caller holds the writer reservation while a second connection reads.
    with tempfile.NamedTemporaryFile(
        prefix=prefix, suffix=".sqlite3", dir=path.parent, delete=False,
    ) as backup:
        backup_path = Path(backup.name)
    try:
        with closing(connect(path, "ro")) as source:
            with closing(connect(backup_path, "rw")) as target:
                source.backup(target)
        with backup_path.open("rb") as file:
            os.fsync(file.fileno())
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except BaseException:
        backup_path.unlink()
        raise
    return backup_path


def reset(path, username):
    with database(path, "rw") as db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            raise ValueError("Edistymistietokannan versiota ei tueta")
        if db.execute(
            "SELECT 1 FROM profiles WHERE username = ?", (username,)
        ).fetchone() is None:
            raise ValueError(f"Tuntematon Oppikone-profiili: {username}")
        backup_path = backup_database(path, "progress-before-reset-")
        for table in ("completions", "attempts", "letters", "typing_key_stats", "typing_book_progress"):
            db.execute(f"DELETE FROM {table} WHERE username = ?", (username,))
    print(f"Käyttäjän {username} edistyminen on nollattu. Varmuuskopio: {backup_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state_directory", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("profiles", nargs="+")
    clear = commands.add_parser("reset")
    clear.add_argument("username")
    args = parser.parse_args()
    path = args.state_directory / "progress.sqlite3"
    os.umask(0o077)
    try:
        if args.command == "init":
            initialize(path, [tuple(profile.split("=", 1)) for profile in args.profiles])
        else:
            reset(path, args.username)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"Oppikoneen edistyminen: {error}\n")


if __name__ == "__main__":
    main()
