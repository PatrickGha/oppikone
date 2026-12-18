"""Resizable Finnish keyboard with finger colors and typing feedback."""

from dataclasses import dataclass
import tkinter as tk
from tkinter import font


@dataclass(frozen=True)
class Key:
    id: str
    label: str
    finger: str
    width: float = 1
    hand: str = "left"
    char: str = ""
    shifted: str = ""
    altgr: str = ""


def letter(char, finger, hand):
    return Key(char, char.upper(), finger, hand=hand, char=char, shifted=char.upper())


def symbol(char, shifted, finger, hand, altgr=""):
    return Key(char, char, finger, hand=hand, char=char, shifted=shifted, altgr=altgr)


KEY_ROWS = (
    (symbol("§", "½", "pinky", "left"), symbol("1", "!", "pinky", "left"),
     symbol("2", '"', "ring", "left", "@"), symbol("3", "#", "middle", "left", "£"),
     symbol("4", "¤", "index", "left", "$"), symbol("5", "%", "index", "left", "€"),
     symbol("6", "&", "index", "right"), symbol("7", "/", "index", "right", "{"),
     symbol("8", "(", "middle", "right", "["), symbol("9", ")", "ring", "right", "]"),
     symbol("0", "=", "pinky", "right", "}"), symbol("+", "?", "pinky", "right", "\\"),
     symbol("´", "`", "pinky", "right"), Key("BackSpace", "⌫", "pinky", 2, "right")),
    (Key("Tab", "Tab", "pinky", 1.5), letter("q", "pinky", "left"), letter("w", "ring", "left"),
     letter("e", "middle", "left"), letter("r", "index", "left"), letter("t", "index", "left"),
     letter("y", "index", "right"), letter("u", "index", "right"), letter("i", "middle", "right"),
     letter("o", "ring", "right"), letter("p", "pinky", "right"), letter("å", "pinky", "right"),
     symbol("¨", "^", "pinky", "right", "~"), Key("Return", "", "pinky", 1.5, "right")),
    (Key("Caps_Lock", "Caps", "pinky", 1.75), letter("a", "pinky", "left"), letter("s", "ring", "left"),
     letter("d", "middle", "left"), letter("f", "index", "left"), letter("g", "index", "left"),
     letter("h", "index", "right"), letter("j", "index", "right"), letter("k", "middle", "right"),
     letter("l", "ring", "right"), letter("ö", "pinky", "right"), letter("ä", "pinky", "right"),
     symbol("'", "*", "pinky", "right"), Key("Return", "↵", "pinky", 1.25, "right")),
    (Key("Shift_L", "Shift", "pinky", 1.3), symbol("<", ">", "pinky", "left", "|"),
     letter("z", "pinky", "left"), letter("x", "ring", "left"), letter("c", "middle", "left"),
     letter("v", "index", "left"), letter("b", "index", "left"), letter("n", "index", "right"),
     letter("m", "index", "right"), symbol(",", ";", "middle", "right"),
     symbol(".", ":", "ring", "right"), symbol("-", "_", "pinky", "right"),
     Key("Shift_R", "Shift", "pinky", 2.7, "right")),
    (Key("Control_L", "Ctrl", "pinky", 1.3), Key("Alt_L", "Alt", "thumb", 1.3),
     Key("space", "Välilyönti", "thumb", 8.6, char=" "),
     Key("ISO_Level3_Shift", "AltGr", "thumb", 1.3, "right"),
     Key("Control_R", "Ctrl", "pinky", 1.5, "right")),
)
KEYS = {key.id: key for row in KEY_ROWS for key in row}
CHAR_KEYS = {char: key for key in KEYS.values() for char in (key.char, key.shifted, key.altgr) if char}
FINGERS = (("pinky", "Pikkusormi"), ("ring", "Nimetön"), ("middle", "Keskisormi"),
           ("index", "Etusormi"), ("thumb", "Peukalo"))
FINGER_COLORS = {
    "dark": ("#594776", "#375a7b", "#326766", "#456746", "#4d5867"),
    "light": ("#e2d4ef", "#cfe2f3", "#cce8e5", "#d9ead4", "#e0e5ec"),
}


def expected_keys(char):
    key = CHAR_KEYS.get(char)
    if key is None:
        return set()
    result = {key.id}
    if char == key.shifted and key.shifted:
        result.add("Shift_R" if key.hand == "left" else "Shift_L")
    elif char == key.altgr and key.altgr:
        result.add("ISO_Level3_Shift")
    return result


def event_key(event):
    # Key releases can have an empty char, so use the keysym as a fallback.
    if event.keysym in KEYS:
        return event.keysym
    key = CHAR_KEYS.get(event.char)
    if key is not None:
        return key.id
    aliases = {"adiaeresis": "ä", "Adiaeresis": "ä", "odiaeresis": "ö",
               "Odiaeresis": "ö", "aring": "å", "Aring": "å", "Alt_R": "ISO_Level3_Shift"}
    return aliases.get(event.keysym, event.keysym.lower() if event.keysym.lower() in KEYS else None)


class TypingKeyboard(tk.Canvas):
    def __init__(self, parent, colors, theme):
        super().__init__(parent, height=180, highlightthickness=0, borderwidth=0, takefocus=False)
        self.pressed = set()
        self.hinted = set()
        self.release_timers = {}
        self.physical_keys = {}
        self.rectangles = {}
        self.font_family = font.nametofont("TkDefaultFont").actual("family")
        self.set_palette(colors, theme)
        self.bind("<Configure>", lambda event: self.redraw())

    def set_palette(self, colors, theme):
        self.colors = colors
        self.finger_colors = dict(zip((finger for finger, _ in FINGERS), FINGER_COLORS[theme]))
        self.configure(background=colors["bg"])
        self.redraw()

    def key_style(self, key):
        fill = self.finger_colors[key.finger]
        if key.id in self.pressed:
            return {"fill": self.colors["selection"], "outline": self.colors["fg"], "width": 3}
        if key.id in self.hinted:
            return {"fill": fill, "outline": self.colors["success"], "width": 3}
        return {"fill": fill, "outline": self.colors["border"], "width": 1}

    def update_keys(self, ids):
        for id in ids:
            if id in self.rectangles:
                for rectangle in self.rectangles[id]:
                    self.itemconfigure(rectangle, **self.key_style(KEYS[id]))

    def hint(self, char=None):
        previous = self.hinted
        self.hinted = expected_keys(char)
        self.update_keys(previous | self.hinted)

    def press(self, event):
        id = event_key(event)
        if id is None:
            return
        self.physical_keys[event.keycode] = id
        timer = self.release_timers.pop(id, None)
        if timer is not None:
            self.after_cancel(timer)
        self.pressed.add(id)
        self.update_keys({id})

    def release(self, event):
        id = self.physical_keys.pop(event.keycode, None) or event_key(event)
        if id is None or id not in self.pressed:
            return
        previous = self.release_timers.pop(id, None)
        if previous is not None:
            self.after_cancel(previous)
        self.release_timers[id] = self.after(140, lambda: self.release_key(id))

    def release_key(self, id):
        self.release_timers.pop(id, None)
        self.pressed.discard(id)
        self.update_keys({id})

    def clear_pressed(self):
        for timer in self.release_timers.values():
            self.after_cancel(timer)
        self.release_timers.clear()
        self.physical_keys.clear()
        previous = self.pressed.copy()
        self.pressed.clear()
        self.update_keys(previous)

    def redraw(self):
        self.delete("all")
        self.rectangles.clear()
        width, height = self.winfo_width(), self.winfo_height()
        if width < 10 or height < 10:
            return
        max_row = max(sum(key.width for key in row) for row in KEY_ROWS)
        unit = min((width - 10) / max_row, (height - 8) / 5.75)
        gap = max(2, unit * .075)
        key_font = (self.font_family, -max(9, round(unit * .37)), "bold")
        small_font = (self.font_family, -max(8, round(unit * .23)))
        top = (height - unit * 5.75) / 2
        for row_number, row in enumerate(KEY_ROWS):
            x = (width - unit * sum(key.width for key in row)) / 2
            y = top + row_number * unit
            for key in row:
                right = x + unit * key.width
                rect = self.create_rectangle(x + gap / 2, y + gap / 2,
                                             right - gap / 2, y + unit - gap / 2,
                                             **self.key_style(key))
                self.rectangles.setdefault(key.id, []).append(rect)
                self.create_text((x + right) / 2, y + unit * .56, text=key.label,
                                 fill=self.colors["fg"], font=key_font)
                if key.shifted and not key.char.isalpha():
                    self.create_text(right - gap - 3, y + gap + 2, anchor="ne",
                                     text=key.shifted, fill=self.colors["fg"], font=small_font)
                if key.altgr:
                    self.create_text(right - gap - 3, y + unit - gap - 2, anchor="se",
                                     text=key.altgr, fill=self.colors["fg"], font=small_font)
                x = right
        # A compact legend makes the colors meaningful for both hands.
        legend_y = top + unit * 5.37
        legend_width = min(width - 10, max_row * unit)
        for index, (finger, label) in enumerate(FINGERS):
            x = (width - legend_width) / 2 + index * legend_width / len(FINGERS)
            size = max(8, unit * .24)
            self.create_rectangle(x + 3, legend_y - size / 2, x + 3 + size, legend_y + size / 2,
                                  fill=self.finger_colors[finger], outline=self.colors["border"])
            self.create_text(x + size + 8, legend_y, anchor="w", text=label,
                             font=small_font, fill=self.colors["fg"])
