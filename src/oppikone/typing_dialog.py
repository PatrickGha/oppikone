"""Compact, tabbed Kisakirjoittaja settings dialog."""
import tkinter as tk
from tkinter import messagebox, ttk

from typing_settings import DEFAULT_TYPING, INTEGER_RANGES

MODE_LABELS = {"guided": "Ohjattu", "words": "Sanat", "sentences": "Lauseet", "book": "Kirja"}
KEYBOARD_LABELS = {"fi": "Suomi (QWERTY)", "us": "Englanti – Yhdysvallat (QWERTY)"}


class SettingsDialog:
    def __init__(self, app, request):
        self.app = app
        self.request = request
        self.window = tk.Toplevel(app.root)
        app.settings_window = self.window
        self.window.title("Asetukset – Kisakirjoittaja")
        self.window.transient(app.root)
        self.window.resizable(False, False)
        self.values = {key: (tk.BooleanVar(self.window, value) if type(value) is bool
                             else tk.StringVar(self.window, str(value)))
                       for key, value in app.preferences.items()}
        self.autostart = tk.BooleanVar(self.window, app.autostart)
        self.restart = tk.BooleanVar(self.window, False)
        self.book_ids = {layout: app.preferences[f"book_{layout}"] for layout in KEYBOARD_LABELS}
        self.catalogs = {layout: request("books", layout=layout)["books"] for layout in KEYBOARD_LABELS}
        self.current_layout = app.preferences["layout"]
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True, padx=12, pady=(12, 0))
        self.general(self.tab(notebook, "Harjoitukset"))
        self.guided(self.tab(notebook, "Ohjattu"))
        self.typing(self.tab(notebook, "Kirjoitus"))
        self.keyboard(self.tab(notebook, "Näppäimistö"))
        self.appearance(self.tab(notebook, "Ulkoasu"))
        footer = ttk.Frame(self.window, padding=12)
        footer.pack(fill="x")
        ttk.Button(footer, text="Peruuta", command=self.dismiss).pack(side="left")
        ttk.Button(footer, text="Tallenna", style="Accent.TButton", command=self.save).pack(side="right")
        self.values["layout"].trace_add("write", self.layout_changed)
        self.values["mode"].trace_add("write", self.mode_changed)
        self.refresh_books()
        self.mode_changed()
        self.window.protocol("WM_DELETE_WINDOW", self.dismiss)
        self.window.grab_set()

    def tab(self, notebook, name):
        panel = ttk.Frame(notebook, padding=16)
        panel.columnconfigure(0, weight=1)
        notebook.add(panel, text=name)
        return panel

    def check(self, panel, row, key, label):
        ttk.Checkbutton(panel, text=label, variable=self.values[key]).grid(row=row, column=0, columnspan=2, sticky="w", pady=3)

    def spin(self, panel, row, key, label, increment=1):
        low, high = INTEGER_RANGES.get(key, (0, 30))
        ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 10))
        ttk.Spinbox(panel, from_=low, to=high, increment=increment,
                    textvariable=self.values[key], width=8).grid(row=row, column=1, sticky="e")

    def choice(self, panel, row, key, label, choices):
        ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 10))
        group = ttk.Frame(panel)
        group.grid(row=row, column=1, sticky="w")
        for value, name in choices.items():
            ttk.Radiobutton(group, text=name, variable=self.values[key], value=value).pack(anchor="w")

    def general(self, panel):
        modes = ttk.Frame(panel)
        modes.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        for value, label in MODE_LABELS.items():
            ttk.Radiobutton(modes, text=label, variable=self.values["mode"], value=value).pack(side="left", padx=(0, 7))
        self.book_label = ttk.Label(panel, text="Valitse kirja")
        self.book_label.grid(row=1, column=0, columnspan=2, sticky="w")
        self.book_combo = ttk.Combobox(panel, state="readonly", width=49)
        self.book_combo.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(3, 5))
        self.book_combo.bind("<<ComboboxSelected>>", lambda event: self.select_book())
        self.book_info = ttk.Label(panel, style="Muted.TLabel", wraplength=480)
        self.book_info.grid(row=3, column=0, columnspan=2, sticky="w")
        self.restart_check = ttk.Checkbutton(panel, text="Aloita valittu kirja alusta tallennettaessa", variable=self.restart)
        self.restart_check.grid(row=4, column=0, columnspan=2, sticky="w", pady=(2, 8))
        self.spin(panel, 5, "target_wpm", "Tavoitenopeus (sanaa/min)")
        self.spin(panel, 6, "daily_goal", "Päivätavoite (min, 0 = pois)")
        self.spin(panel, 7, "lesson_words", "Sanoja tehtävässä (tavoite)")
        self.spin(panel, 8, "repeat_words", "Toista sana (sanat ja ohjattu)")
        self.check(panel, 9, "punctuation", "Välimerkit")
        self.check(panel, 10, "capitals", "Isot kirjaimet")

    def guided(self, panel):
        ttk.Label(panel, text="Harjoittelu alkaa kuudella kirjaimella. Uusia kirjaimia avautuu, kun tavoitenopeus saavutetaan.",
                  wraplength=480).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        self.check(panel, 1, "recover_keys", "Vaadi tavoitenopeus myös aiemmin opituilta kirjaimilta")
        self.check(panel, 2, "home_row", "Aloita näppäimistön kotiriviltä")
        self.check(panel, 3, "natural_words", "Suosi oikeita sanoja")
        self.spin(panel, 4, "unlock_letters", "Avaa vähintään näin monta kirjainta")
        ttk.Label(panel, text="Sana- ja ohjattujen tehtävien isot kirjaimet ja välimerkit", font="TkHeadingFont", wraplength=480).grid(row=5, column=0, columnspan=2, sticky="w", pady=(14, 2))
        self.spin(panel, 6, "capital_percent", "Isojen alkukirjainten osuus (%)")
        self.spin(panel, 7, "punctuation_percent", "Välimerkkien osuus (%)")

    def typing(self, panel):
        self.spin(panel, 0, "reset_seconds", "Tauon aikaraja (sekuntia, 0 = pois)")
        self.check(panel, 1, "stop_on_error", "Pysäytä kohdistin virheeseen")
        self.check(panel, 2, "forgive_errors", "Korjaa väärin kirjoitettu merkki automaattisesti")
        self.check(panel, 3, "space_skips", "Välilyönti ohittaa loput sanasta")
        self.choice(panel, 4, "speed_unit", "Nopeuden yksikkö", {"wpm": "Sanaa/min", "cpm": "Merkkiä/min"})
        self.choice(panel, 5, "sound", "Merkkiääni", {"none": "Pois", "errors": "Virheistä", "keys": "Oikeista näppäimistä", "all": "Kaikista näppäimistä"})

    def keyboard(self, panel):
        self.choice(panel, 0, "layout", "Näppäimistö ja harjoituskieli", KEYBOARD_LABELS)
        ttk.Label(panel, text="Valitse sama asettelu kuin järjestelmässä.", style="Muted.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 10))
        self.check(panel, 2, "show_keyboard", "Näytä näppäimistö")
        self.check(panel, 3, "finger_colors", "Näytä sormien värit")
        self.check(panel, 4, "key_hints", "Korosta seuraavaa näppäintä")
        self.spin(panel, 5, "hint_seconds", "Vihjeen viive (sekuntia)", .5)

    def appearance(self, panel):
        self.choice(panel, 0, "theme", "Teema", {"dark": "Tumma", "light": "Vaalea"})
        self.spin(panel, 1, "font_size", "Kirjoitettavan tekstin koko")
        self.choice(panel, 2, "whitespace", "Välilyöntien näyttö", {"none": "Tavallinen", "dot": "Piste ·", "bar": "Palkki │"})
        self.choice(panel, 3, "cursor", "Kohdistin", {"underline": "Alleviivaus", "block": "Täytetty", "box": "Kehys"})
        if self.app.role == "parent":
            ttk.Checkbutton(panel, text="Avaa Kisakirjoittaja lasten kirjautuessa", variable=self.autostart).grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def refresh_books(self):
        books = self.catalogs[self.current_layout]
        self.book_combo.configure(values=[book["title"] for book in books])
        index = next((index for index, book in enumerate(books) if book["id"] == self.book_ids[self.current_layout]), 0)
        self.book_combo.current(index)
        self.select_book()

    def select_book(self):
        index = self.book_combo.current()
        if index < 0:
            return
        book = self.catalogs[self.current_layout][index]
        self.book_ids[self.current_layout] = book["id"]
        credit = f" · {book['translator']}" if book["translator"] else ""
        self.book_info.configure(text=f"{book['author']}{credit}\n{book['position']}/{book['count']} kohtaa kirjoitettu · {book['source']}")
        self.restart.set(False)

    def layout_changed(self, *_):
        self.current_layout = self.values["layout"].get()
        self.refresh_books()

    def mode_changed(self, *_):
        state = self.values["mode"].get() == "book"
        for widget in (self.book_label, self.book_combo, self.book_info, self.restart_check):
            if state:
                widget.grid()
            else:
                widget.grid_remove()
                self.restart.set(False)

    def dismiss(self):
        self.window.destroy()
        self.app.settings_closed()

    def save(self):
        try:
            values = {}
            for key, default in DEFAULT_TYPING.items():
                value = self.values[key].get()
                values[key] = int(value) if type(default) is int else (float(value) if type(default) is float else value)
            if values["mode"] == "book":
                values[f"book_{values['layout']}"] = self.book_ids[values["layout"]]
            updated = self.request("typing-settings", **values)
            restarted = self.restart.get() and updated["mode"] == "book"
            if restarted:
                self.request("restart-book", book_id=updated[f"book_{updated['layout']}"])
            if self.app.role == "parent" and self.autostart.get() != self.app.autostart:
                self.request("settings", enabled=self.autostart.get())
                self.app.autostart = self.autostart.get()
        except (ValueError, tk.TclError) as error:
            messagebox.showerror("Asetukset", str(error), parent=self.window)
            return
        self.window.destroy()
        self.app.settings_saved(updated, restarted)
