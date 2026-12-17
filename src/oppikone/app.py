"""Finnish Tk interface for the offline Oppikone practice service."""

import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import messagebox, ttk

from service import SOCKET_PATH
from lessons import terminal_matches

LABELS = {
    "letters": "Kirjaimet",
    "words": "Sanat",
    "sentences": "Lauseet",
    "creative": "Luova kirjoittaminen",
    "terminal": "Pääte",
}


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
        raise ValueError("Yhteys Oppikoneeseen ei onnistunut.") from None
    if "error" in result:
        raise ValueError(result["error"])
    return result


class App:
    def __init__(self, root, status):
        self.root = root
        self.mode = None
        self.hint = ""
        self.edit = False
        self.editor = None
        self.workspace = tempfile.TemporaryDirectory(prefix="oppikone-")
        self.config = Path(self.workspace.name) / "asetukset.conf"
        root.title("Oppikone")
        root.minsize(630, 400)
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        choices = ttk.Frame(frame)
        choices.pack(fill="x")
        for mode, name in LABELS.items():
            ttk.Button(choices, text=name, command=lambda mode=mode: self.begin(mode)).pack(side="left")
        self.status = ttk.Label(frame)
        self.status.pack(anchor="w", pady=8)
        self.role = status["role"]
        self.bonus = ttk.Button(frame, text="Tarinaseikkailu",
                                command=lambda: self.begin("bonus"))
        self.bonus.pack(anchor="w")
        self.show_status(status)
        if self.role == "parent":
            self.enabled = tk.BooleanVar(value=status["autostart"])
            ttk.Checkbutton(frame, text="Avaa Oppikone lasten kirjautuessa",
                            variable=self.enabled, command=self.settings).pack(anchor="w")

        self.prompt = ttk.Label(frame, wraplength=590)
        self.prompt.pack(anchor="w", pady=10)
        self.input = tk.Text(frame, height=5, width=65, wrap="word")
        self.input.pack(fill="both", expand=True)
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=10)
        ttk.Button(actions, text="Tarkista", command=self.answer).pack(side="left")
        ttk.Button(actions, text="Vihje", command=self.show_hint).pack(side="left")
        self.nano = ttk.Button(actions, text="Avaa nano", command=self.open_nano, state="disabled")
        self.nano.pack(side="left")
        ttk.Button(actions, text="Sulje", command=root.destroy).pack(side="right")
        self.feedback = ttk.Label(frame, wraplength=590)
        self.feedback.pack(anchor="w")

    def show_status(self, status):
        achievements = ", ".join(status["achievements"]) or "ei vielä saavutuksia"
        summary = f"Yrityksiä: {status['count']}\nSaavutukset: {achievements}"
        self.bonus.configure(state="normal" if status["bonus"] else "disabled")
        if status["latest"] is not None:
            accuracy, wpm = status["latest"]
            summary += f"\nViimeisin kirjoitustulos: {accuracy} % · {wpm} sanaa/min"
        self.status.configure(text=summary)

    def begin(self, mode):
        if self.editor is not None and self.editor.poll() is None:
            self.feedback.configure(text="Sulje nano ensin.")
            return
        try:
            lesson = request("begin", mode=mode)
            self.mode, self.hint, self.edit = mode, lesson["hint"], lesson["edit"]
            if self.edit:
                self.config.write_text("kieli=oletus\n", encoding="utf-8")
            self.nano.configure(state="normal" if self.edit else "disabled")
            self.prompt.configure(text=lesson["prompt"])
            self.feedback.configure(text="")
            self.input.delete("1.0", "end")
            self.input.focus_set()
        except (ValueError, OSError) as error:
            self.feedback.configure(text=str(error) if isinstance(error, ValueError)
                                    else "Harjoitustiedoston luominen ei onnistunut.")

    def show_hint(self):
        if self.hint:
            self.feedback.configure(text=f"Kokeile komentoa: {self.hint}")

    def open_nano(self):
        if self.editor is not None and self.editor.poll() is None:
            return
        if not terminal_matches("nano asetukset.conf", self.input.get("1.0", "end-1c")):
            self.feedback.configure(text="Kirjoita ensin komento nano asetukset.conf.")
            return
        try:
            self.editor = subprocess.Popen(
                ["qterminal", "--workdir", self.workspace.name, "-e", "nano", "asetukset.conf"]
            )
        except OSError:
            self.feedback.configure(text="Päätteen avaaminen ei onnistunut.")

    def answer(self):
        try:
            if self.editor is not None and self.editor.poll() is None:
                self.feedback.configure(text="Tallenna tiedosto ja sulje nano ensin.")
                return
            contents = None
            if self.edit:
                with self.config.open(encoding="utf-8") as file:
                    contents = file.read(256)
            result = request("answer", text=self.input.get("1.0", "end-1c"), file=contents)
            text = "Hyvä, harjoitus onnistui!" if result["passed"] else "Harjoittele vielä."
            if result["accuracy"] is not None:
                text += f" Tarkkuus {result['accuracy']} %, nopeus {result['wpm']} sanaa/min."
            if result["output"]:
                text += f"\n{result['output']}"
            if not result["passed"] and self.mode in ("creative", "bonus"):
                text += " Kirjoita vähintään kahdeksan sanaa."
            status = request("status")
            if status["bonus"] and self.bonus.instate(("disabled",)):
                text += " Tarinaseikkailu avautui!"
            self.feedback.configure(text=text)
            self.show_status(status)
        except (ValueError, OSError) as error:
            self.feedback.configure(text=str(error) if type(error) is ValueError
                                    else "Vastauksen tarkistaminen ei onnistunut.")

    def settings(self):
        try:
            request("settings", enabled=self.enabled.get())
        except ValueError as error:
            self.enabled.set(not self.enabled.get())
            self.feedback.configure(text=str(error))


def main():
    autostart = "--autostart" in sys.argv
    try:
        status = request("status")
    except ValueError as error:
        if not autostart:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Oppikone", str(error))
            root.destroy()
        return
    if autostart and (status["role"] != "child" or not status["autostart"]):
        return
    root = tk.Tk()
    App(root, status)
    root.mainloop()


if __name__ == "__main__":
    main()
