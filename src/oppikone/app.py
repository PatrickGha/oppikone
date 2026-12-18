"""Finnish typing practice interface for Kisakirjoittaja."""

import json
from pathlib import Path
import socket
import sys
import tkinter as tk
from tkinter import font, messagebox, ttk

from service import SOCKET_PATH

LABELS = {"words": "Sanat", "sentences": "Lauseet"}


def request(action, **fields):
    try:
        with socket.socket(socket.AF_UNIX) as connection:
            connection.settimeout(3)
            connection.connect(SOCKET_PATH)
            payload = json.dumps({"action": action, **fields}, ensure_ascii=False)
            connection.sendall((payload + "\n").encode())
            with connection.makefile() as response:
                result = json.loads(response.readline())
    except (OSError, ValueError):
        raise ValueError("Yhteys Kisakirjoittajaan ei onnistunut.") from None
    if "error" in result:
        raise ValueError(result["error"])
    return result


def load_theme(root):
    source = Path(__file__).resolve().parent
    theme = source / "trainer/theme.tcl"
    if not theme.is_file():
        theme = source.parents[1] / "trainer/theme.tcl"
    root.tk.call("source", str(theme))


class App:
    def __init__(self, root, status):
        self.root = root
        self.preferences = status["typing"]
        self.role = status["role"]
        self.autostart = status["autostart"]
        self.mode = "words"
        self.active = False
        self.started = False
        self.reset_timer = None
        self.settings_window = None
        root.title("Kisakirjoittaja")
        root.geometry("840x520")
        root.minsize(560, 360)
        load_theme(root)
        self.apply_theme()
        self.typing_font = font.Font(root=root, family=font.nametofont("TkFixedFont").actual("family"), size=16)

        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        bar = ttk.Frame(frame)
        bar.pack(fill="x", pady=(0, 10))
        ttk.Label(bar, text="Kisakirjoittaja", font="TkHeadingFont").pack(side="left", padx=(0, 16))
        for mode, name in LABELS.items():
            ttk.Button(bar, text=name, command=lambda mode=mode: self.begin(mode)).pack(side="left", padx=3)
        self.goal = ttk.Label(bar, style="Muted.TLabel")
        self.goal.pack(side="right", padx=4)

        ttk.Label(frame, text="Kirjoita tämä teksti", font="TkHeadingFont").pack(anchor="w", pady=(4, 5))
        self.prompt = tk.Text(frame, height=3, width=40, wrap="word", font=self.typing_font,
                              state="disabled", cursor="arrow", takefocus=False)
        self.prompt.pack(fill="both", expand=True, pady=(0, 12))
        ttk.Label(frame, text="Kirjoitus", font="TkHeadingFont").pack(anchor="w", pady=(0, 5))
        self.input = tk.Text(frame, height=3, width=40, wrap="word", font=self.typing_font,
                             undo=True, state="disabled")
        self.input.pack(fill="both", expand=True)
        self.input.bind("<<Modified>>", self.on_edit)
        self.input.bind("<Return>", self.submit_key)

        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=10)
        self.check = ttk.Button(actions, text="Tarkista", style="Accent.TButton", command=self.answer)
        self.check.pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Uusi harjoitus", command=lambda: self.begin(self.mode)).pack(side="left")
        self.feedback = ttk.Label(frame, wraplength=600)
        self.feedback.pack(anchor="w", pady=(0, 8))
        footer = ttk.Frame(frame)
        footer.pack(fill="x", side="bottom")
        self.status = ttk.Label(footer, style="Muted.TLabel", wraplength=600)
        self.status.pack(side="left", fill="x", expand=True)
        ttk.Button(footer, text="⚙", style="Settings.TButton", width=2, command=self.show_settings).pack(side="right", anchor="s")
        frame.bind("<Configure>", lambda event: self.resize_labels(event.width))
        self.apply_theme()
        self.show_status(status)
        self.begin(self.mode)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def apply_theme(self):
        values = tuple(map(str, self.root.tk.splitlist(
            self.root.tk.call("oppikoneTheme", self.preferences["theme"]))))
        colors = dict(zip(values[::2], values[1::2], strict=True))
        self.colors = colors
        for widget in (getattr(self, "prompt", None), getattr(self, "input", None)):
            if widget is not None:
                widget.configure(background=colors["text"], foreground=colors["fg"],
                                 insertbackground=colors["fg"], selectbackground=colors["selection"],
                                 selectforeground="#ffffff")
        if hasattr(self, "prompt"):
            self.prompt.tag_configure("correct", foreground=colors["success"])
            self.prompt.tag_configure("wrong", foreground=colors["number"], underline=True)

    def resize_labels(self, width):
        self.feedback.configure(wraplength=max(200, width - 32))
        self.status.configure(wraplength=max(120, width - 80))

    def show_status(self, status):
        self.goal.configure(text=f"Tavoite {self.preferences['target_wpm']} sanaa/min")
        summary = f"Harjoituksia: {status['count']} · onnistuneet: {status['passed']}"
        if status["latest"] is not None:
            accuracy, wpm = status["latest"]
            summary += f"\nViimeisin: {accuracy} % · {wpm} sanaa/min"
        if status["achievements"]:
            summary += "\n" + ", ".join(status["achievements"])
        self.status.configure(text=summary)

    def cancel_timer(self):
        if self.reset_timer is not None:
            self.root.after_cancel(self.reset_timer)
            self.reset_timer = None

    def arm_timer(self):
        self.cancel_timer()
        seconds = self.preferences["reset_seconds"]
        if self.active and self.started and seconds:
            self.reset_timer = self.root.after(seconds * 1000, self.reset_attempt)

    def clear_entry(self):
        self.cancel_timer()
        self.started = False
        self.input.configure(state="normal")
        self.input.delete("1.0", "end")
        self.input.edit_reset()
        self.input.edit_modified(False)
        self.update_highlight("")

    def begin(self, mode):
        try:
            lesson = request("begin", mode=mode)
        except ValueError as error:
            self.feedback.configure(text=str(error))
            return
        self.mode = mode
        self.target = lesson["prompt"]
        self.active = True
        self.prompt.configure(state="normal")
        self.prompt.delete("1.0", "end")
        self.prompt.insert("1.0", self.target)
        self.prompt.configure(state="disabled")
        self.clear_entry()
        self.feedback.configure(text="", style="TLabel")
        self.check.configure(state="normal")
        self.input.focus_set()

    def update_highlight(self, answer):
        self.prompt.tag_remove("correct", "1.0", "end")
        self.prompt.tag_remove("wrong", "1.0", "end")
        for index, (expected, typed) in enumerate(zip(self.target, answer)):
            tag = "correct" if expected == typed else "wrong"
            self.prompt.tag_add(tag, f"1.0 + {index} chars", f"1.0 + {index + 1} chars")

    def on_edit(self, _event=None):
        if not self.input.edit_modified():
            return
        self.input.edit_modified(False)
        if not self.active:
            return
        answer = self.input.get("1.0", "end-1c")
        self.update_highlight(answer)
        if answer and not self.started:
            try:
                request("start-typing")
            except ValueError as error:
                self.feedback.configure(text=str(error))
                return
            self.started = True
        self.arm_timer()

    def reset_attempt(self):
        self.reset_timer = None
        if not self.active:
            return
        self.clear_entry()
        self.feedback.configure(text="Tauko oli liian pitkä. Kirjoita sama teksti uudelleen.", style="Muted.TLabel")
        self.input.focus_set()

    def submit_key(self, _event):
        self.answer()
        return "break"

    def answer(self):
        if not self.active or not self.started:
            return
        try:
            result = request("answer", text=self.input.get("1.0", "end-1c"))
        except ValueError as error:
            self.feedback.configure(text=str(error))
            return
        self.cancel_timer()
        self.active = False
        self.input.configure(state="disabled")
        self.check.configure(state="disabled")
        wpm = result["wpm"]
        goal = "Tavoite saavutettu!" if wpm >= self.preferences["target_wpm"] else "Jatka harjoittelua."
        message = f"Tarkkuus {result['accuracy']} % · {wpm} sanaa/min. {goal}"
        self.feedback.configure(text=message, style="Success.TLabel" if result["passed"] else "TLabel")
        try:
            self.show_status(request("status"))
        except ValueError as error:
            self.feedback.configure(text=f"{message} {error}")

    def show_settings(self):
        if self.settings_window is not None:
            self.settings_window.lift()
            return
        self.cancel_timer()
        window = self.settings_window = tk.Toplevel(self.root)
        window.title("Asetukset")
        window.transient(self.root)
        window.resizable(False, False)
        body = ttk.Frame(window, padding=18)
        body.pack(fill="both", expand=True)
        target = tk.StringVar(value=self.preferences["target_wpm"])
        reset = tk.StringVar(value=self.preferences["reset_seconds"])
        punctuation = tk.BooleanVar(value=self.preferences["punctuation"])
        capitals = tk.BooleanVar(value=self.preferences["capitals"])
        theme = tk.StringVar(value=self.preferences["theme"])
        autostart = tk.BooleanVar(value=self.autostart)
        ttk.Label(body, text="Kirjoitus", font="TkHeadingFont").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ttk.Label(body, text="Tavoitenopeus (sanaa/min)").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Spinbox(body, from_=1, to=300, textvariable=target, width=7).grid(row=1, column=1, padx=8)
        ttk.Label(body, text="Tauon aikaraja (sekuntia, 0 = pois)").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Spinbox(body, from_=0, to=600, textvariable=reset, width=7).grid(row=2, column=1, padx=8)
        ttk.Checkbutton(body, text="Välimerkit", variable=punctuation).grid(row=3, column=0, columnspan=2, sticky="w")
        ttk.Checkbutton(body, text="Isot kirjaimet", variable=capitals).grid(row=4, column=0, columnspan=2, sticky="w")
        ttk.Label(body, text="Ulkoasu", font="TkHeadingFont").grid(row=5, column=0, sticky="w", pady=(12, 4))
        ttk.Radiobutton(body, text="Tumma", variable=theme, value="dark").grid(row=6, column=0, sticky="w")
        ttk.Radiobutton(body, text="Vaalea", variable=theme, value="light").grid(row=7, column=0, sticky="w")
        if self.role == "parent":
            ttk.Checkbutton(body, text="Avaa Kisakirjoittaja lasten kirjautuessa", variable=autostart).grid(row=8, column=0, columnspan=2, sticky="w", pady=(10, 0))

        def dismiss():
            self.settings_window = None
            window.destroy()
            self.arm_timer()
            if self.active:
                self.input.focus_set()

        def save():
            try:
                updated = request("typing-settings", target_wpm=int(target.get()), reset_seconds=int(reset.get()),
                                  punctuation=punctuation.get(), capitals=capitals.get(), theme=theme.get())
                if self.role == "parent" and autostart.get() != self.autostart:
                    request("settings", enabled=autostart.get())
                    self.autostart = autostart.get()
            except ValueError as error:
                messagebox.showerror("Asetukset", str(error), parent=window)
                return
            changes_prompt = any(updated[key] != self.preferences[key] for key in ("punctuation", "capitals"))
            self.preferences = updated
            self.apply_theme()
            self.goal.configure(text=f"Tavoite {updated['target_wpm']} sanaa/min")
            dismiss()
            if changes_prompt:
                self.begin(self.mode)

        ttk.Button(body, text="Tallenna", style="Accent.TButton", command=save).grid(row=9, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        window.protocol("WM_DELETE_WINDOW", dismiss)
        window.grab_set()

    def close(self):
        self.cancel_timer()
        self.root.destroy()


def main():
    autostart = "--autostart" in sys.argv
    try:
        status = request("status")
    except ValueError as error:
        if not autostart:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Kisakirjoittaja", str(error))
            root.destroy()
        return
    if autostart and (status["role"] != "child" or not status["autostart"]):
        return
    root = tk.Tk()
    App(root, status)
    root.mainloop()


if __name__ == "__main__":
    main()
