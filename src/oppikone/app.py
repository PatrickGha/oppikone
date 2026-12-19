"""Finnish typing practice interface for Kisakirjoittaja."""

import json
from itertools import groupby
from pathlib import Path
import socket
import sys
import time
import tkinter as tk
from tkinter import font, messagebox, ttk

from service import SOCKET_PATH
from typing_keyboard import TypingKeyboard
from typing_dialog import SettingsDialog, MODE_LABELS
import lessons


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
        self.samples = []
        self.last_key_time = None
        self.learning_state = status["learning"]
        self.lesson_summary = ""
        root.title("Kisakirjoittaja")
        root.geometry("840x580")
        root.minsize(560, 360)
        load_theme(root)
        self.apply_theme()
        self.typing_font = font.Font(root=root, family=font.nametofont("TkFixedFont").actual("family"), size=self.preferences["font_size"])

        frame = ttk.Frame(root, padding=14)
        frame.pack(fill="both", expand=True)
        bar = ttk.Frame(frame)
        bar.pack(fill="x", pady=(0, 5))
        ttk.Label(bar, text="Kisakirjoittaja", font="TkHeadingFont").pack(side="left", padx=(0, 12))
        self.goal = ttk.Label(bar, style="Muted.TLabel")
        self.goal.pack(side="right", padx=4)
        self.daily = ttk.Progressbar(bar, length=85, mode="determinate")
        self.daily.pack(side="right", padx=6)
        self.status = ttk.Label(frame, style="Muted.TLabel", wraplength=600)
        self.status.pack(anchor="w", pady=(0, 4))
        self.lesson_label = ttk.Label(frame, style="Muted.TLabel", wraplength=600)
        self.lesson_label.pack(anchor="w", pady=(0, 3))
        self.key_row = tk.Canvas(frame, height=28, highlightthickness=0, borderwidth=0, takefocus=False)
        self.key_row.bind("<Configure>", lambda event: self.draw_learning())
        self.key_row.bind("<Motion>", self.inspect_key)
        self.key_row.bind("<Leave>", lambda event: self.lesson_label.configure(text=self.lesson_summary))
        self.feedback = ttk.Label(frame, wraplength=600)
        self.feedback.pack(anchor="w", pady=(0, 5))

        self.settings_button = ttk.Button(frame, text="⚙", style="Settings.TButton", width=2,
                                          command=self.show_settings)
        self.settings_button.place(relx=1, rely=1, anchor="se")
        self.keyboard = TypingKeyboard(frame, self.colors, self.preferences["theme"], self.preferences["layout"])
        self.keyboard.pack(side="bottom", fill="x", pady=(6, 2))
        self.keyboard.bind("<Button-1>", lambda event: self.view.focus_set())
        self.view = tk.Text(frame, height=3, width=40, wrap="word", font=self.typing_font,
                            state="disabled", cursor="arrow", takefocus=True,
                            padx=12, pady=5, spacing1=3, spacing3=3)
        self.view.pack(fill="both", expand=True)
        self.view.bind("<KeyPress>", self.on_key)
        self.view.bind("<KeyRelease>", self.on_release)
        self.view.bind("<FocusOut>", lambda event: self.keyboard.clear_pressed())
        self.view.bind("<Button-1>", self.focus_view)
        frame.bind("<Configure>", self.resize)
        self.apply_theme()
        self.show_status(status)
        root.update_idletasks()
        self.begin(self.mode)
        if status["latest"] is not None:
            accuracy, wpm = status["latest"]
            self.feedback.configure(text=f"Viimeisin: {accuracy} % · {self.speed_label(wpm)}")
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
            cursor = self.preferences["cursor"]
            self.view.tag_configure("current", underline=cursor == "underline",
                                    background=colors["selection"] if cursor == "block" else colors["bg"],
                                    foreground="#ffffff" if cursor == "block" else colors["fg"],
                                    relief="solid" if cursor == "box" else "flat", borderwidth=1 if cursor == "box" else 0)
            self.typing_font.configure(size=self.preferences["font_size"])
            self.keyboard.set_layout(self.preferences["layout"])
            self.keyboard.set_palette(colors, self.preferences["theme"], self.preferences["finger_colors"])
            if self.preferences["show_keyboard"]:
                if not self.keyboard.winfo_manager():
                    self.keyboard.pack(side="bottom", fill="x", pady=(6, 2), before=self.view)
                self.view.pack_configure(pady=(0, 0))
            else:
                self.keyboard.pack_forget()
                self.view.pack_configure(pady=(0, 44))
            self.settings_button.lift()
            self.key_row.configure(background=colors["bg"])
            self.draw_learning()

    def resize(self, event):
        self.feedback.configure(wraplength=max(200, event.width - 24))
        self.status.configure(wraplength=max(200, event.width - 24))
        self.lesson_label.configure(wraplength=max(200, event.width - 24))
        height = max(85, min(round(event.width * .30), round(event.height * .31)))
        if int(self.keyboard.cget("height")) != height:
            self.keyboard.configure(height=height)

    def speed_label(self, wpm):
        return f"{round(wpm * 5)} merkkiä/min" if self.preferences["speed_unit"] == "cpm" else f"{round(wpm)} sanaa/min"

    def show_status(self, status):
        self.goal.configure(text=f"Tavoite {self.speed_label(self.preferences['target_wpm'])}")
        daily_goal = self.preferences["daily_goal"]
        seconds = status["daily_seconds"]
        summary = f"Harjoituksia: {status['count']} · onnistuneet: {status['passed']}"
        if daily_goal:
            self.daily.configure(maximum=daily_goal * 60, value=min(seconds, daily_goal * 60))
            if not self.daily.winfo_manager():
                self.daily.pack(side="right", padx=6)
            summary += f" · Tänään {seconds // 60}/{daily_goal} min"
        else:
            self.daily.pack_forget()
        if status["achievements"]:
            summary += " · " + ", ".join(status["achievements"])
        self.status.configure(text=summary)
        self.learning_state = status["learning"]
        self.draw_learning()

    def draw_learning(self):
        self.key_row.delete("all")
        keys = self.learning_state["keys"]
        width = self.key_row.winfo_width()
        if width < 10 or not keys:
            return
        cell = min(25, width / len(keys))
        start = (width - cell * len(keys)) / 2
        for index, key in enumerate(keys):
            if not key["included"]:
                fill, foreground = self.colors["button"], self.colors["disabled"]
            elif key["confidence"] >= 1:
                fill, foreground = "#45844d", "#ffffff"
            elif key["confidence"] >= .6:
                fill, foreground = "#9b791d", "#ffffff"
            elif key["samples"] >= 5:
                fill, foreground = "#934c4c", "#ffffff"
            else:
                fill, foreground = self.colors["border"], self.colors["fg"]
            x = start + cell * index
            focus = key["letter"] == self.learning_state["focus"]
            self.key_row.create_rectangle(x + 1, 3, x + cell - 1, 25, fill=fill,
                                          outline="#4ba0f2" if focus else self.colors["bg"], width=2 if focus else 1)
            self.key_row.create_text(x + cell / 2, 14, text=key["letter"].upper(), fill=foreground,
                                     font=(font.nametofont("TkDefaultFont").actual("family"), -max(9, min(13, int(cell * .73)))))

    def show_lesson(self, lesson):
        if self.mode == "guided":
            self.learning_state = lesson["learning"]
            included = sum(key["included"] for key in self.learning_state["keys"])
            focus = self.learning_state["focus"]
            detail = f"Ohjattu · {included}/{len(self.learning_state['keys'])} kirjainta käytössä"
            if focus:
                key = next(key for key in self.learning_state["keys"] if key["letter"] == focus)
                speed = self.speed_label(key["wpm"]) if key["samples"] >= 5 else "kerätään näppäintietoja"
                detail += f" · Harjoittele: {focus.upper()} ({speed})"
            self.key_row.pack(fill="x", before=self.feedback, pady=(0, 3))
            self.draw_learning()
        else:
            self.key_row.pack_forget()
            book = lesson.get("book") or lesson.get("source")
            if book:
                titles = ", ".join(source["title"] for source in lesson.get("sources", [book]))
                detail = f"{titles} · William Shakespeare"
                if book["translator"]:
                    detail += " · suom. Paavo Cajander"
                if "position" in book:
                    start = min(book["position"] + 1, book["count"])
                    end = book.get("end_position", start) + bool(book.get("end_offset"))
                    end = min(max(start, end), book["count"])
                    detail += f" · {start}–{end}/{book['count']}" if end > start else f" · {start}/{book['count']}"
                detail += f" · {lessons.word_count(lesson['prompt'])} sanaa"
            else:
                detail = f"{MODE_LABELS[self.mode]} · William Shakespeare"
        if self.mode == "words" and self.preferences["layout"] == "fi":
            detail += " · suom. Paavo Cajander"
        self.lesson_summary = detail
        self.lesson_label.configure(text=detail)

    def inspect_key(self, event):
        keys = self.learning_state["keys"]
        width = self.key_row.winfo_width()
        cell = min(25, width / len(keys))
        start = (width - cell * len(keys)) / 2
        if not start <= event.x < start + cell * len(keys):
            self.lesson_label.configure(text=self.lesson_summary)
            return
        key = keys[int((event.x - start) / cell)]
        detail = f"{key['letter'].upper()} · "
        if not key["included"]:
            detail += "Avautuu edistymisen myötä"
        elif key["samples"] < 5:
            detail += f"Mittauksia {key['samples']}/5"
        else:
            detail += f"{self.speed_label(key['wpm'])} · Tarkkuus {key['accuracy']} %"
        self.lesson_label.configure(text=detail)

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
        if (self.active and len(self.typed) < len(self.target) and self.preferences["key_hints"]
                and self.preferences["show_keyboard"]):
            self.hint_timer = self.root.after(round(self.preferences["hint_seconds"] * 1000), self.show_hint)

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
        whitespace = {"none": " ", "dot": "·", "bar": "│"}[self.preferences["whitespace"]]
        for correct, pairs in groupby(zip(self.target, self.typed), key=lambda pair: pair[0] == pair[1]):
            visible = "".join(typed for _, typed in pairs)
            self.view.insert("end", visible.replace(" ", whitespace if correct else "␣"), "correct" if correct else "wrong")
        remaining = self.target[len(self.typed):].replace(" ", whitespace)
        if remaining:
            self.view.insert("end", remaining[0], "current")
            self.view.insert("end", remaining[1:])
        self.view.see(f"1.0+{len(self.typed)} chars")
        self.view.configure(state="disabled")

    def clear_entry(self):
        self.cancel_timer()
        self.started = False
        self.typed = ""
        self.samples = []
        self.last_key_time = None
        self.render_text()
        self.arm_hint()

    def begin(self, mode, keep_feedback=False):
        try:
            lesson = request("begin", mode=mode)
        except ValueError as error:
            self.active = False
            self.feedback.configure(text=str(error))
            return
        self.mode = mode
        self.target = lesson["prompt"]
        self.lesson_id = lesson.get("lesson_id")
        self.active = not lesson.get("finished", False)
        self.clear_entry()
        self.show_lesson(lesson)
        if not self.active:
            self.feedback.configure(text="Kirja valmis! Valitse uusi kirja tai aloita kirja alusta asetuksista.", style="Success.TLabel")
        elif not keep_feedback:
            self.feedback.configure(text="", style="TLabel")
        self.focus_view()

    def record_key(self, position, milliseconds, hit):
        if len(self.samples) < 8000:
            self.samples.append([position, milliseconds, hit])

    def type_character(self, char):
        position = len(self.typed)
        expected = self.target[position]
        now = time.monotonic()
        interval = None if self.last_key_time is None else min(600000, round((now - self.last_key_time) * 1000))
        self.last_key_time = now
        hit = char == expected
        self.record_key(position, interval, hit)
        sound = self.preferences["sound"]
        if sound == "all" or (sound == "errors" and not hit) or (sound == "keys" and hit):
            self.root.bell()
        if not hit and char == " " and self.preferences["space_skips"]:
            next_space = self.target.find(" ", position)
            end = len(self.target) if next_space < 0 else next_space + 1
            for skipped in range(position + 1, end):
                self.record_key(skipped, None, self.target[skipped] == " ")
            self.typed += " " * (end - position)
        elif not hit and self.preferences["stop_on_error"]:
            return
        elif not hit and self.preferences["forgive_errors"]:
            self.typed += expected
        else:
            self.typed += char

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
                    request("start-typing", lesson_id=self.lesson_id)
                except ValueError as error:
                    self.feedback.configure(text=str(error))
                    return "break"
                self.started = True
            for char in event.char[:len(self.target) - len(self.typed)]:
                if len(self.typed) < len(self.target):
                    self.type_character(char)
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
            result = request("answer", text=self.typed, samples=self.samples, lesson_id=self.lesson_id)
        except ValueError as error:
            self.feedback.configure(text=str(error))
            return
        self.active = False
        wpm = result["wpm"]
        goal = "Tavoite saavutettu!" if wpm >= self.preferences["target_wpm"] else "Jatka harjoittelua."
        message = f"Tarkkuus {result['accuracy']} % · {self.speed_label(wpm)}. {goal}"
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
        self.last_key_time = None
        try:
            SettingsDialog(self, request)
        except ValueError as error:
            if self.settings_window is not None:
                self.settings_window.destroy()
            self.settings_closed()
            messagebox.showerror("Asetukset", str(error), parent=self.root)

    def settings_closed(self):
        self.settings_window = None
        self.arm_timer()
        self.arm_hint()
        if self.active:
            self.focus_view()

    def settings_saved(self, updated, restarted=False):
        prompt_keys = ("mode", "layout", "punctuation", "capitals", "book_fi", "book_us",
                       "target_wpm", "recover_keys", "home_row", "natural_words", "unlock_letters",
                       "lesson_words", "repeat_words", "capital_percent", "punctuation_percent")
        changes_prompt = restarted or any(updated[key] != self.preferences[key] for key in prompt_keys)
        self.preferences = updated
        self.apply_theme()
        self.render_text()
        self.settings_closed()
        try:
            self.show_status(request("status"))
        except ValueError as error:
            self.feedback.configure(text=str(error))
        if changes_prompt:
            self.begin(updated["mode"])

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
