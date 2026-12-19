"""Run with a graphical Tk display and PYTHONPATH=src/oppikone."""
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace

import app
import progress
from service import Practice
from typing_keyboard import expected_keys


def key(char="", keysym=None, keycode=10):
    return SimpleNamespace(char=char, keysym=keysym or char, keycode=keycode)


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


def wait(root, milliseconds):
    waited = tk.BooleanVar(root, False)
    root.after(milliseconds, lambda: waited.set(True))
    root.wait_variable(waited)


with tempfile.TemporaryDirectory() as temporary:
    path = Path(temporary) / "progress.sqlite3"
    progress.initialize(path, [("test", "child")])
    corpus = Path(temporary) / "curriculum.sqlite3"
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "trainer/build_curriculum.py"), str(corpus)], check=True)
    practice = Practice(path, random.Random(12), corpus_path=corpus)
    app.request = lambda action, **fields: practice.request("test", {"action": action, **fields})
    settings = app.request("status")["typing"]
    app.request("typing-settings", **{**settings, "reset_seconds": 0})
    root = tk.Tk()
    writing = app.App(root, app.request("status"))
    root.update()
    assert root.title() == "Kisakirjoittaja"
    assert writing.view.winfo_height() >= 3 * writing.typing_font.metrics("linespace"), "Typing area is too short"
    assert writing.view.cget("background") == "#333333"
    assert writing.mode == "guided" and writing.key_row.winfo_manager() == "pack"
    target = writing.target
    assert writing.view.get("1.0", "end-1c") == target
    assert expected_keys("Ä") == {"ä", "Shift_L"}
    assert expected_keys("!") == {"1", "Shift_R"}
    assert expected_keys(" ") == {"space"}
    assert len(writing.keyboard.rectangles) > 40
    root.geometry("560x360")
    root.update()
    small = writing.keyboard.coords(writing.keyboard.rectangles["a"][0])
    assert writing.view.winfo_height() >= writing.typing_font.metrics("linespace"), "Typing area is clipped at minimum window size"
    root.geometry("1024x700")
    root.update()
    large = writing.keyboard.coords(writing.keyboard.rectangles["a"][0])
    assert large[2] - large[0] > small[2] - small[0], "Keyboard did not scale with window"

    # The hint is shown after 3.5 seconds with no typing.
    wait(root, 3600)
    assert writing.keyboard.hinted == expected_keys(target[0])
    writing.view.focus_force()
    root.update()
    writing.view.event_generate("<KeyPress>", keysym={"ä": "adiaeresis", "ö": "odiaeresis", "å": "aring"}.get(target[0], target[0]))
    root.update()
    assert writing.started and writing.typed == target[0]
    assert "correct" in writing.view.tag_names("1.0")
    assert not writing.keyboard.hinted
    wrong = "x" if target[1] != "x" else "z"
    writing.on_key(key(wrong, keycode=11))
    assert writing.view.get("1.1", "1.2") == wrong
    assert "wrong" in writing.view.tag_names("1.1")
    assert wrong in writing.keyboard.pressed
    writing.on_release(key(wrong, keycode=11))
    wait(root, 180)
    assert wrong not in writing.keyboard.pressed
    writing.on_key(key(keysym="BackSpace", keycode=12))
    assert writing.view.get("1.1", "1.2") == target[1]
    assert "wrong" not in writing.view.tag_names("1.1")

    writing.preferences["reset_seconds"] = 1
    writing.arm_timer()
    wait(root, 1200)
    assert writing.target == target and writing.typed == ""
    assert writing.view.get("1.0", "end-1c") == target and not writing.started
    assert app.request("status")["count"] == 0

    writing.show_settings()
    widgets = list(descendants(writing.settings_window))
    for widget in widgets:
        if isinstance(widget, ttk.Label) and widget.cget("text") == "Tavoitenopeus (sanaa/min)":
            widget.master.grid_slaves(row=5, column=1)[0].set("30")
        if isinstance(widget, ttk.Label) and widget.cget("text") == "Tauon aikaraja (sekuntia, 0 = pois)":
            widget.master.grid_slaves(row=0, column=1)[0].set("0")
        if isinstance(widget, ttk.Checkbutton) and widget.cget("text") in ("Välimerkit", "Isot kirjaimet"):
            widget.invoke()
        if isinstance(widget, ttk.Radiobutton) and widget.cget("value") in ("light", "sentences", "us"):
            widget.invoke()
    next(widget for widget in widgets if isinstance(widget, ttk.Button) and widget.cget("text") == "Tallenna").invoke()
    assert writing.view.cget("background") == "#f4f0f0"
    assert app.request("status")["typing"] == {
        **settings, "target_wpm": 30, "reset_seconds": 0, "punctuation": False,
        "capitals": False, "theme": "light", "mode": "sentences", "layout": "us",
    }
    assert writing.mode == "sentences"
    assert writing.keyboard.layout == "us" and "ä" not in writing.keyboard.rectangles
    assert expected_keys("@", "us") == {"2", "Shift_R"}
    assert expected_keys("?", "us") == {"/", "Shift_L"}
    assert expected_keys("@", "fi") == {"2", "ISO_Level3_Shift"}
    assert writing.target.isascii()
    target = writing.target
    assert target == target.lower() and "." not in target
    for char in target:
        writing.on_key(key(char))
    assert app.request("status")["count"] == 1
    assert writing.active and writing.typed == "" and writing.target != target
    assert "100 %" in writing.feedback.cget("text")
    assert writing.reset_timer is None
    # An inaccurate exercise also completes automatically at the final character.
    for _ in writing.target:
        writing.on_key(key(" ", keysym="space"))
    assert app.request("status")["count"] == 2
    assert writing.typed == "" and writing.active
    assert writing.reset_timer is None
    writing.show_settings()
    widgets = list(descendants(writing.settings_window))
    next(widget for widget in widgets if isinstance(widget, ttk.Radiobutton) and widget.cget("value") == "book").invoke()
    combo = next(widget for widget in widgets if isinstance(widget, ttk.Combobox))
    combo.current(1)
    combo.event_generate("<<ComboboxSelected>>")
    root.update()
    next(widget for widget in widgets if isinstance(widget, ttk.Button) and widget.cget("text") == "Tallenna").invoke()
    assert writing.mode == "book"
    selected = app.request("status")["typing"]["book_us"]
    assert selected != 0
    before = writing.target
    pending = practice.pending["test"]
    expected_cursor = (pending.next_position, pending.next_offset)
    for char in before:
        writing.on_key(key(char))
    book = next(book for book in app.request("books", layout="us")["books"] if book["id"] == selected)
    assert (book["position"], book["offset"]) == expected_cursor and writing.target != before
    writing.close()
    print("Kisakirjoittaja single-field typing, keyboard hints, idle resets and automatic completion verified")
