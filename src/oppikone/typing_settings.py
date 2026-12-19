"""Per-profile writing preferences and validation."""
import json
import math

WRITING_MODES = ("guided", "words", "sentences", "book")
CORE = {"target_wpm": 20, "reset_seconds": 15, "punctuation": True,
        "capitals": True, "theme": "dark", "mode": "guided", "layout": "fi"}
EXTRA = {"recover_keys": False, "home_row": False, "natural_words": True,
         "unlock_letters": 6, "repeat_words": 1, "lesson_words": 12,
         "capital_percent": 0, "punctuation_percent": 0, "daily_goal": 15,
         "stop_on_error": False, "forgive_errors": False, "space_skips": False,
         "whitespace": "none", "cursor": "underline", "font_size": 20,
         "show_keyboard": True, "finger_colors": True, "key_hints": True,
         "hint_seconds": 3.5, "speed_unit": "wpm", "sound": "none",
         "book_fi": 0, "book_us": 0}
DEFAULT_TYPING = {**CORE, **EXTRA}
INTEGER_RANGES = {"target_wpm": (1, 300), "reset_seconds": (0, 600),
                  "unlock_letters": (6, 29), "repeat_words": (1, 5), "lesson_words": (3, 30),
                  "capital_percent": (0, 100), "punctuation_percent": (0, 100),
                  "daily_goal": (0, 180), "font_size": (14, 36),
                  "book_fi": (0, 1_000_000), "book_us": (0, 1_000_000)}
CHOICES = {"theme": ("dark", "light"), "mode": WRITING_MODES, "layout": ("fi", "us"),
           "whitespace": ("none", "dot", "bar"), "cursor": ("underline", "block", "box"),
           "speed_unit": ("wpm", "cpm"), "sound": ("none", "errors", "keys", "all")}


def typing_preferences(db, username):
    row = db.execute("SELECT target_wpm,reset_seconds,punctuation,capitals,theme,mode,layout,extra FROM typing_preferences WHERE username=?", (username,)).fetchone()
    if row is None:
        return DEFAULT_TYPING.copy()
    core = dict(zip(CORE, (row[0], row[1], bool(row[2]), bool(row[3]), row[4], row[5], row[6])))
    stored = json.loads(row[7])
    return {**DEFAULT_TYPING, **core, **{key: stored[key] for key in EXTRA if key in stored}}


def save_typing_preferences(db, username, message, corpus):
    previous = typing_preferences(db, username)
    values = {key: message.get(key, previous[key]) for key in DEFAULT_TYPING}
    for key, value in values.items():
        if key in INTEGER_RANGES:
            low, high = INTEGER_RANGES[key]
            valid = type(value) is int and low <= value <= high
        elif key in CHOICES:
            valid = value in CHOICES[key]
        elif key == "hint_seconds":
            valid = type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 30
        else:
            valid = type(value) is bool
        if not valid:
            raise ValueError("Virheelliset kirjoitusasetukset.")
    for layout in ("fi", "us"):
        book_id = values[f"book_{layout}"]
        if book_id and corpus.book(layout, book_id) is None:
            raise ValueError("Tuntematon kirja.")
    extras = json.dumps({key: values[key] for key in EXTRA}, ensure_ascii=False, separators=(",", ":"))
    db.execute("""INSERT INTO typing_preferences(username,target_wpm,reset_seconds,punctuation,capitals,theme,mode,layout,extra)
        VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(username) DO UPDATE SET
        target_wpm=excluded.target_wpm,reset_seconds=excluded.reset_seconds,punctuation=excluded.punctuation,
        capitals=excluded.capitals,theme=excluded.theme,mode=excluded.mode,layout=excluded.layout,extra=excluded.extra""",
        (username, *(values[key] for key in CORE), extras))
    return values
