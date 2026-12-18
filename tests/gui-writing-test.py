"""Run with a graphical Tk display and PYTHONPATH=src/oppikone."""
from pathlib import Path
import random
import tempfile
import tkinter as tk
from tkinter import ttk

import app
import progress
from service import Practice


with tempfile.TemporaryDirectory() as temporary:
    path = Path(temporary) / "progress.sqlite3"
    progress.initialize(path, [("test", "child")])
    practice = Practice(path, random.Random(12))
    app.request = lambda action, **fields: practice.request("test", {"action": action, **fields})
    settings = app.request("status")["typing"]
    app.request("typing-settings", **{**settings, "reset_seconds": 1})
    root = tk.Tk()
    root.withdraw()
    writing = app.App(root, app.request("status"))
    assert root.title() == "Kisakirjoittaja"
    assert writing.input.cget("background") == "#111820"
    target = writing.target
    writing.input.insert("1.0", "a")
    root.update()
    assert writing.started and writing.reset_timer is not None
    waited = tk.BooleanVar(root, False)
    root.after(1200, lambda: waited.set(True))
    root.wait_variable(waited)
    assert writing.target == target and writing.input.get("1.0", "end-1c") == ""
    assert not writing.started
    writing.show_settings()
    body = writing.settings_window.winfo_children()[0]
    target_field = body.grid_slaves(row=1, column=1)[0]
    reset_field = body.grid_slaves(row=2, column=1)[0]
    target_field.set("30")
    reset_field.set("0")
    for widget in body.winfo_children():
        if isinstance(widget, ttk.Checkbutton):
            widget.invoke()
        if isinstance(widget, ttk.Radiobutton) and widget.cget("value") == "light":
            widget.invoke()
        if isinstance(widget, ttk.Button) and widget.cget("text") == "Tallenna":
            widget.invoke()
    assert writing.input.cget("background") == "#ffffff"
    assert app.request("status")["typing"] == {
        "target_wpm": 30, "reset_seconds": 0, "punctuation": False,
        "capitals": False, "theme": "light",
    }
    writing.begin("sentences")
    assert writing.target == writing.target.lower() and "." not in writing.target
    writing.input.insert("1.0", writing.target)
    root.update()
    assert writing.started and writing.reset_timer is None
    writing.answer()
    assert not writing.active and app.request("status")["count"] == 1
    assert "100 %" in writing.feedback.cget("text")
    writing.close()
    print("Kisakirjoittaja GUI theme, typing, idle reset and settings verified")
