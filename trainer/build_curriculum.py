"""Build the offline curriculum from small, reusable exercise series."""
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path
import re
import sqlite3
from string import Template
import sys

from build_books import import_books

BASE_URL = "https://ohjelmointi-26.mooc.fi"
CREDITS = (
    "Ohjelmoinnin perusteet ja jatkokurssi 2026, Helsingin yliopisto.\n"
    "Erkki Kaila, Antti Laaksonen, Matti Luukkainen ja Arto Hellas (ent. Vihavainen).\n"
    "Agile Education Research -tutkimusryhmä.\n"
    "Koodipajan tehtävät ja selitykset on mukautettu kurssin aiheista.\n"
    "CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/\n"
    "https://programming-26.mooc.fi/credits/"
)


def tab_indent(code):
    """Use one tab for each four-space indentation level in generated code."""
    return re.sub(r"(?m)^(?: {4})+", lambda match: "\t" * (len(match.group()) // 4), code)


@dataclass
class Exercise:
    id: int
    section_id: int
    position: int
    title: str
    task: str
    hint: str
    starter: str
    expected: str
    requirements: str
    material: str
    input: str
    solution: str
    files: dict = field(default_factory=dict)
    expected_files: dict = field(default_factory=dict)


class Curriculum:
    def __init__(self):
        self.sections = []
        self.exercises = []
        self.section_id = None
        self.position = 0

    def section(self, part, number, slug, title, material):
        self.section_id = part * 100 + number
        self.position = 0
        self.sections.append((self.section_id, part, number, title,
                              f"{BASE_URL}/osa-{part}/{number}-{slug}", material.strip()))

    def add(self, title, task, hint, starter, solution, expected, requirements,
            *, material="", input="", files=None, expected_files=None, legacy_id=None):
        self.position += 1
        id = legacy_id or self.section_id * 1000 + self.position
        self.exercises.append(Exercise(id, self.section_id, self.position, title, task, hint,
                                       tab_indent(starter), str(expected), requirements.replace(" ", "\n"),
                                       material, input, tab_indent(solution), files or {}, expected_files or {}))

    def series(self, title, task, hint, starter, solution, requirements, keys, cases,
               *, material="", input="", files=None, expected_files=None):
        """Each case supplies concrete values and independently calculated output."""
        for case in cases:
            values = dict(zip(keys.split(), case[:-1], strict=True))

            def render(text):
                return Template(text).substitute(values)

            self.add(render(title), render(task), render(hint), render(starter),
                     render(solution), case[-1], requirements, material=render(material),
                     input=render(input), files={k: render(v) for k, v in (files or {}).items()},
                     expected_files={k: render(v) for k, v in (expected_files or {}).items()})

    def write(self, destination):
        with closing(sqlite3.connect(destination)) as db, db:
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript(Path(__file__).with_name("curriculum.sql").read_text())
            db.execute("INSERT INTO attribution VALUES (?)", (CREDITS,))
            import_books(db)
            db.executemany("INSERT INTO sections VALUES (?,?,?,?,?,?)", self.sections)
            for e in self.exercises:
                db.execute("INSERT INTO exercises VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                           (e.id, e.section_id, e.position, "python", e.title, e.task,
                            e.hint, e.starter, e.expected, e.requirements, e.material, e.input))
                for name in e.files.keys() | e.expected_files.keys():
                    db.execute("INSERT INTO exercise_files VALUES (?,?,?,?)",
                               (e.id, name, e.files.get(name, ""), e.expected_files.get(name)))


def load():
    from curriculum_data import populate
    curriculum = Curriculum()
    populate(curriculum)
    return curriculum


if __name__ == "__main__":
    load().write(sys.argv[1])
