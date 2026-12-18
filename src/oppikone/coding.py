"""A small offline visual introduction to programming for young learners."""

from dataclasses import dataclass


SIZE = 5
CELL = 66
COMMANDS = {
    "→": ("Oikealle", (1, 0)),
    "↓": ("Alas", (0, 1)),
    "←": ("Vasemmalle", (-1, 0)),
    "↑": ("Ylös", (0, -1)),
}


@dataclass(frozen=True)
class Level:
    start: tuple
    goal: tuple
    walls: tuple = ()


LEVELS = (
    Level((0, 2), (3, 2)),
    Level((0, 0), (3, 2)),
    Level((0, 2), (4, 2), ((2, 1), (2, 2), (2, 3))),
    Level((0, 4), (4, 0), ((1, 1), (1, 2), (1, 3), (3, 2), (3, 3), (3, 4))),
    Level((4, 4), (0, 0), ((0, 2), (1, 2), (2, 2), (3, 2), (3, 1))),
)


def move(level, position, command):
    dx, dy = COMMANDS[command][1]
    target = position[0] + dx, position[1] + dy
    if not all(0 <= coordinate < SIZE for coordinate in target) or target in level.walls:
        return None
    return target


class CodingGame:
    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk

        self.root = root
        self.level_index = 0
        self.program = []
        self.position = LEVELS[0].start
        self.running = False
        self.controls = []

        root.title("Koodipolku")
        root.minsize(630, 440)
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        self.title = ttk.Label(frame, font=("Sans", 18, "bold"))
        self.title.pack(anchor="w")
        ttk.Label(frame, text="Valitse nuolia ja käynnistä ohjelma. Ohjaa robotti tähden luo.",
                  wraplength=590).pack(anchor="w", pady=(4, 12))

        content = ttk.Frame(frame)
        content.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(content, width=SIZE * CELL, height=SIZE * CELL,
                                highlightthickness=0, background="#f1f5f9")
        self.canvas.pack(side="left", anchor="n")
        commands = ttk.Frame(content, padding=(14, 0, 0, 0))
        commands.pack(side="left", fill="both", expand=True)
        ttk.Label(commands, text="Ohjelmasi", font=("Sans", 13, "bold")).pack(anchor="w")
        self.sequence = tk.Listbox(commands, height=6, font=("Sans", 12),
                                   exportselection=False)
        self.sequence.pack(fill="both", expand=True, pady=(4, 8))
        arrows = ttk.Frame(commands)
        arrows.pack(fill="x")
        for index, (symbol, (label, _)) in enumerate(COMMANDS.items()):
            button = ttk.Button(arrows, text=f"{symbol} {label}",
                                command=lambda symbol=symbol: self.add(symbol))
            button.grid(row=index // 2, column=index % 2, sticky="ew", padx=2, pady=2)
            arrows.columnconfigure(index % 2, weight=1)
            self.controls.append(button)
        actions = ttk.Frame(commands)
        actions.pack(fill="x", pady=6)
        for label, callback in (("Peruuta viimeinen", self.undo), ("Tyhjennä", self.clear)):
            button = ttk.Button(actions, text=label, command=callback)
            button.pack(side="left", fill="x", expand=True)
            self.controls.append(button)
        self.run_button = ttk.Button(commands, text="▶ Käynnistä ohjelma", command=self.run)
        self.run_button.pack(fill="x", pady=(4, 2))
        self.controls.append(self.run_button)
        self.next_button = ttk.Button(commands, text="Seuraava tehtävä →", command=self.next_level)
        self.next_button.pack(fill="x")
        self.feedback = ttk.Label(frame, wraplength=590, font=("Sans", 12))
        self.feedback.pack(anchor="w", pady=(10, 0))
        self.load_level()

    @property
    def level(self):
        return LEVELS[self.level_index]

    def load_level(self):
        self.title.configure(text=f"Koodipolku · Tehtävä {self.level_index + 1}/{len(LEVELS)}")
        self.clear()

    def draw(self):
        self.canvas.delete("all")
        for y in range(SIZE):
            for x in range(SIZE):
                left, top = x * CELL, y * CELL
                fill = "#64748b" if (x, y) in self.level.walls else "#e2e8f0"
                self.canvas.create_rectangle(left + 1, top + 1, left + CELL - 1,
                                             top + CELL - 1, fill=fill, outline="")
        gx, gy = self.level.goal
        self.canvas.create_text(gx * CELL + CELL / 2, gy * CELL + CELL / 2,
                                text="★", font=("Sans", 32, "bold"), fill="#a16207")
        x, y = self.position
        left, top = x * CELL, y * CELL
        self.canvas.create_oval(left + 9, top + 9, left + CELL - 9, top + CELL - 9,
                                fill="#2563eb", outline="#1e40af", width=2)
        for offset in (24, 42):
            self.canvas.create_oval(left + offset - 3, top + 24, left + offset + 3,
                                    top + 30, fill="white", outline="")
        self.canvas.create_arc(left + 22, top + 31, left + 44, top + 44,
                               start=180, extent=180, style="arc", outline="white", width=2)

    def add(self, symbol):
        if len(self.program) >= 24:
            self.feedback.configure(text="Ohjelmassa voi olla enintään 24 komentoa.")
            return
        self.program.append(symbol)
        self.sequence.insert("end", f"{symbol}   {COMMANDS[symbol][0]}")
        self.sequence.see("end")
        self.next_button.configure(state="disabled")
        self.run_button.configure(state="normal")

    def undo(self):
        if self.program:
            self.program.pop()
            self.sequence.delete("end")
        self.run_button.configure(state="normal" if self.program else "disabled")
        self.next_button.configure(state="disabled")

    def clear(self):
        self.program.clear()
        self.sequence.delete(0, "end")
        self.position = self.level.start
        self.run_button.configure(state="disabled")
        self.next_button.configure(state="disabled")
        self.feedback.configure(text="Lisää nuolikomentoja ohjelmaan.")
        self.draw()

    def run(self):
        if self.running or not self.program:
            return
        self.running = True
        self.position = self.level.start
        for button in self.controls:
            button.configure(state="disabled")
        self.next_button.configure(state="disabled")
        self.feedback.configure(text="Robotti seuraa ohjelmaasi.")
        self.draw()
        self.root.after(350, self.step, 0)

    def step(self, index):
        if index == len(self.program):
            self.finish(self.position == self.level.goal)
            return
        self.sequence.selection_clear(0, "end")
        self.sequence.selection_set(index)
        self.sequence.see(index)
        target = move(self.level, self.position, self.program[index])
        if target is None:
            self.finish(False, "Robotti törmäsi esteeseen. Muuta nuolia ja kokeile uudelleen.")
            return
        self.position = target
        self.draw()
        self.root.after(350, self.step, index + 1)

    def finish(self, success, message=""):
        self.running = False
        self.sequence.selection_clear(0, "end")
        for button in self.controls:
            button.configure(state="normal")
        if success:
            last = self.level_index == len(LEVELS) - 1
            self.feedback.configure(text="Hienoa! Kaikki tehtävät on suoritettu!" if last else
                                    "Hienoa! Robotti löysi tähden.")
            self.next_button.configure(text="Aloita alusta" if last else "Seuraava tehtävä →",
                                       state="normal")
        else:
            self.feedback.configure(text=message or "Melkein! Lisää tai muuta nuolia.")

    def next_level(self):
        self.level_index = (self.level_index + 1) % len(LEVELS)
        self.next_button.configure(text="Seuraava tehtävä →")
        self.load_level()


def main():
    import tkinter as tk

    root = tk.Tk()
    CodingGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
