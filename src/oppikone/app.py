"""Finnish typing practice interface for Kisakirjoittaja."""

import json
from pathlib import Path
import socket
import sys
import tkinter as tk
from tkinter import font, messagebox, ttk

from service import SOCKET_PATH
from typing_keyboard import TypingKeyboard

LABELS = {"words": "Sanat", "sentences": "Lauseet"}
KEYBOARD_LABELS = {"fi": "Suomi (QWERTY)", "us": "Englanti – Yhdysvallat (QWERTY)"}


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
        self.mode = self.preferences["mode"]
        self.active = False
        self.started = False
        self.reset_timer = None
        self.hint_timer = None
        self.settings_window = None
        self.target = ""
        self.typed = ""
        root.title("Kisakirjoittaja")
        root.geometry("840x520")
        root.minsize(560, 360)
        load_theme(root)
        self.apply_theme()
        self.typing_font = font.Font(root=root, family=font.nametofont("TkFixedFont").actual("family"), size=20)

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)
        bar = ttk.Frame(frame)
        bar.pack(fill="x", pady=(0, 5))
        ttk.Label(bar, text="Kisakirjoittaja", font="TkHeadingFont").pack(side="left", padx=(0, 12))
        self.goal = ttk.Label(bar, style="Muted.TLabel")
        self.goal.pack(side="right", padx=4)
        self.status = ttk.Label(frame, style="Muted.TLabel", wraplength=600)
        self.status.pack(anchor="w", pady=(0, 4))
        self.feedback = ttk.Label(frame, wraplength=600)
        self.feedback.pack(anchor="w", pady=(0, 5))

        footer = ttk.Frame(frame)
        footer.pack(fill="x", side="bottom")
        ttk.Button(footer, text="⚙", style="Settings.TButton", width=2,
                   command=self.show_settings).pack(side="right", anchor="s")
        self.keyboard = TypingKeyboard(frame, self.colors, self.preferences["theme"], self.preferences["layout"])
        self.keyboard.pack(side="bottom", fill="x", pady=(6, 2))
        self.keyboard.bind("<Button-1>", lambda event: self.view.focus_set())
        self.view = tk.Text(frame, height=3, width=40, wrap="word", font=self.typing_font,
                            state="disabled", cursor="arrow", takefocus=True,
                            padx=12, pady=14, spacing1=5, spacing3=5)
        self.view.pack(fill="both", expand=True)
        self.view.bind("<KeyPress>", self.on_key)
        self.view.bind("<KeyRelease>", self.on_release)
        self.view.bind("<FocusOut>", lambda event: self.keyboard.clear_pressed())
        self.view.bind("<Button-1>", self.focus_view)
        frame.bind("<Configure>", self.resize)
        self.apply_theme()
        self.show_status(status)
        self.begin(self.mode)
        if status["latest"] is not None:
            accuracy, wpm = status["latest"]
            self.feedback.configure(text=f"Viimeisin: {accuracy} % · {wpm} sanaa/min")
        root.protocol("WM_DELETE_WINDOW", self.close)

    def apply_theme(self):
        values = tuple(map(str, self.root.tk.splitlist(
            self.root.tk.call("oppikoneTheme", self.preferences["theme"]))))
        colors = dict(zip(values[::2], values[1::2], strict=True))
        self.colors = colors
        if hasattr(self, "view"):
            self.view.configure(background=colors["bg"], foreground=colors["fg"],
                                insertbackground=colors["fg"], selectbackground=colors["selection"],
                                selectforeground="#ffffff")
            self.view.tag_configure("correct", foreground=colors["success"])
            self.view.tag_configure("wrong", foreground=colors["wrong"])
            self.view.tag_configure("current", underline=True)
            self.keyboard.set_layout(self.preferences["layout"])
            self.keyboard.set_palette(colors, self.preferences["theme"])

    def resize(self, event):
        self.feedback.configure(wraplength=max(200, event.width - 24))
        self.status.configure(wraplength=max(200, event.width - 24))
        height = max(105, min(round(event.width * .37), round(event.height * .45)))
        if int(self.keyboard.cget("height")) != height:
            self.keyboard.configure(height=height)

    def show_status(self, status):
        self.goal.configure(text=f"Tavoite {self.preferences['target_wpm']} sanaa/min")
        summary = f"Harjoituksia: {status['count']} · onnistuneet: {status['passed']}"
        if status["achievements"]:
            summary += " · " + ", ".join(status["achievements"])
        self.status.configure(text=summary)

    def cancel_timer(self):
        if self.reset_timer is not None:
            self.root.after_cancel(self.reset_timer)
            self.reset_timer = None

    def cancel_hint(self):
        if self.hint_timer is not None:
            self.root.after_cancel(self.hint_timer)
            self.hint_timer = None
        self.keyboard.hint()

    def arm_hint(self):
        self.cancel_hint()
        if self.active and len(self.typed) < len(self.target):
            self.hint_timer = self.root.after(3500, self.show_hint)

    def show_hint(self):
        self.hint_timer = None
        if self.active and len(self.typed) < len(self.target):
            self.keyboard.hint(self.target[len(self.typed)])

    def arm_timer(self):
        self.cancel_timer()
        seconds = self.preferences["reset_seconds"]
        if self.active and self.started and seconds:
            self.reset_timer = self.root.after(seconds * 1000, self.reset_attempt)

    def focus_view(self, _event=None):
        self.view.focus_set()
        return "break"

    def render_text(self):
        self.view.configure(state="normal")
        self.view.delete("1.0", "end")
        for expected, typed in zip(self.target, self.typed):
            tag = "correct" if expected == typed else "wrong"
            visible = "␣" if tag == "wrong" and typed == " " else typed
            self.view.insert("end", visible, tag)
        remaining = self.target[len(self.typed):]
        if remaining:
            self.view.insert("end", remaining[0], "current")
            self.view.insert("end", remaining[1:])
        self.view.configure(state="disabled")

    def clear_entry(self):
        self.cancel_timer()
        self.started = False
        self.typed = ""
        self.render_text()
        self.arm_hint()

    def begin(self, mode, keep_feedback=False):
        try:
            lesson = request("begin", mode=mode)
        except ValueError as error:
            self.feedback.configure(text=str(error))
            return
        self.mode = mode
        self.target = lesson["prompt"]
        self.active = True
        self.clear_entry()
        if not keep_feedback:
            self.feedback.configure(text="", style="TLabel")
        self.focus_view()

    def on_key(self, event):
        if self.settings_window is not None:
            return "break"
        self.keyboard.press(event)
        if not self.active:
            return "break"
        if event.keysym == "BackSpace":
            self.typed = self.typed[:-1]
        elif event.char and event.char.isprintable() and len(self.typed) < len(self.target):
            if not self.started:
                try:
                    request("start-typing")
                except ValueError as error:
                    self.feedback.configure(text=str(error))
                    return "break"
                self.started = True
            self.typed += event.char[:len(self.target) - len(self.typed)]
        else:
            return "break"
        self.render_text()
        if len(self.typed) >= len(self.target) and self.started:
            self.complete()
        else:
            self.arm_timer()
            self.arm_hint()
        return "break"

    def on_release(self, event):
        self.keyboard.release(event)
        return "break"

    def reset_attempt(self):
        self.reset_timer = None
        if not self.active:
            return
        self.clear_entry()
        self.feedback.configure(text="Tauko oli liian pitkä. Kirjoita sama teksti uudelleen.", style="Muted.TLabel")
        self.focus_view()

    def complete(self):
        self.cancel_timer()
        self.cancel_hint()
        try:
            result = request("answer", text=self.typed)
        except ValueError as error:
            self.feedback.configure(text=str(error))
            return
        self.active = False
        wpm = result["wpm"]
        goal = "Tavoite saavutettu!" if wpm >= self.preferences["target_wpm"] else "Jatka harjoittelua."
        message = f"Tarkkuus {result['accuracy']} % · {wpm} sanaa/min. {goal}"
        self.feedback.configure(text=message, style="Success.TLabel" if result["passed"] else "TLabel")
        try:
            self.show_status(request("status"))
        except ValueError as error:
            self.feedback.configure(text=f"{message} {error}")
        self.begin(self.mode, keep_feedback=True)

    def show_settings(self):
        if self.settings_window is not None:
            self.settings_window.lift()
            return
        self.cancel_timer()
        self.cancel_hint()
        self.keyboard.clear_pressed()
        window = self.settings_window = tk.Toplevel(self.root)
        window.title("Asetukset")
        window.transient(self.root)
        window.resizable(False, False)
        body = ttk.Frame(window, padding=18)
        body.pack(fill="both", expand=True)
        mode = tk.StringVar(value=self.preferences["mode"])
        layout = tk.StringVar(value=self.preferences["layout"])
        target = tk.StringVar(value=self.preferences["target_wpm"])
        reset = tk.StringVar(value=self.preferences["reset_seconds"])
        punctuation = tk.BooleanVar(value=self.preferences["punctuation"])
        capitals = tk.BooleanVar(value=self.preferences["capitals"])
        theme = tk.StringVar(value=self.preferences["theme"])
        autostart = tk.BooleanVar(value=self.autostart)
        ttk.Label(body, text="Kirjoitus", font="TkHeadingFont").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ttk.Label(body, text="Harjoitustyyppi").grid(row=1, column=0, sticky="w", pady=4)
        for row, (value, label) in enumerate(LABELS.items(), start=1):
            ttk.Radiobutton(body, text=label, variable=mode, value=value).grid(row=row, column=1, sticky="w")
        ttk.Label(body, text="Tavoitenopeus (sanaa/min)").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Spinbox(body, from_=1, to=300, textvariable=target, width=7).grid(row=3, column=1, padx=8)
        ttk.Label(body, text="Tauon aikaraja (sekuntia, 0 = pois)").grid(row=4, column=0, sticky="w", pady=4)
        ttk.Spinbox(body, from_=0, to=600, textvariable=reset, width=7).grid(row=4, column=1, padx=8)
        ttk.Checkbutton(body, text="Välimerkit", variable=punctuation).grid(row=5, column=0, columnspan=2, sticky="w")
        ttk.Checkbutton(body, text="Isot kirjaimet", variable=capitals).grid(row=6, column=0, columnspan=2, sticky="w")
        ttk.Label(body, text="Näppäimistö ja harjoituskieli", font="TkHeadingFont").grid(row=7, column=0, columnspan=2, sticky="w", pady=(12, 4))
        for row, (value, label) in enumerate(KEYBOARD_LABELS.items(), start=8):
            ttk.Radiobutton(body, text=label, variable=layout, value=value).grid(row=row, column=0, columnspan=2, sticky="w")
        ttk.Label(body, text="Valitse sama asettelu kuin järjestelmässä.", style="Muted.TLabel").grid(row=10, column=0, columnspan=2, sticky="w")
        ttk.Label(body, text="Ulkoasu", font="TkHeadingFont").grid(row=11, column=0, sticky="w", pady=(12, 4))
        ttk.Radiobutton(body, text="Tumma", variable=theme, value="dark").grid(row=12, column=0, sticky="w")
        ttk.Radiobutton(body, text="Vaalea", variable=theme, value="light").grid(row=13, column=0, sticky="w")
        if self.role == "parent":
            ttk.Checkbutton(body, text="Avaa Kisakirjoittaja lasten kirjautuessa", variable=autostart).grid(row=14, column=0, columnspan=2, sticky="w", pady=(10, 0))

        def dismiss():
            self.settings_window = None
            window.destroy()
            self.arm_timer()
            self.arm_hint()
            if self.active:
                self.focus_view()

        def save():
            try:
                updated = request("typing-settings", target_wpm=int(target.get()), reset_seconds=int(reset.get()),
                                  punctuation=punctuation.get(), capitals=capitals.get(), theme=theme.get(),
                                  mode=mode.get(), layout=layout.get())
                if self.role == "parent" and autostart.get() != self.autostart:
                    request("settings", enabled=autostart.get())
                    self.autostart = autostart.get()
            except ValueError as error:
                messagebox.showerror("Asetukset", str(error), parent=window)
                return
            changes_prompt = any(updated[key] != self.preferences[key] for key in ("punctuation", "capitals", "mode", "layout"))
            self.preferences = updated
            self.apply_theme()
            self.goal.configure(text=f"Tavoite {updated['target_wpm']} sanaa/min")
            dismiss()
            if changes_prompt:
                self.begin(updated["mode"])

        ttk.Button(body, text="Tallenna", style="Accent.TButton", command=save).grid(row=15, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        window.protocol("WM_DELETE_WINDOW", dismiss)
        window.grab_set()

    def close(self):
        self.cancel_timer()
        self.cancel_hint()
        self.keyboard.clear_pressed()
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
