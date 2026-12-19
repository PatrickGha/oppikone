"""Offline exercises and scoring shared by the Oppikone service."""

from collections import Counter
import unicodedata

WORDS = (
    "sana", "tasa", "asua", "ilta", "sata", "saari", "talo", "lumi", "omena",
    "kissa", "koira", "vene", "koulu", "kirja", "ranta", "metsä", "yö", "pöytä",
    "kukka", "juna", "kynä", "päivä", "puuro", "järvi", "avain", "vettä",
)
SENTENCES = (
    "Kissa nukkuu ikkunan vieressä.",
    "Aamulla järven yllä leijui sumua.",
    "Otin kynän ja kirjoitin kirjeen.",
    "Pieni vene keinui hiljaa rannassa.",
)
ENGLISH_WORDS = (
    "word", "time", "home", "lake", "tree", "sun", "moon", "cat", "dog",
    "boat", "school", "book", "rain", "forest", "night", "table", "paper",
    "flower", "train", "pencil", "day", "water", "key", "apple", "star",
)
ENGLISH_SENTENCES = (
    "The cat sleeps by the window.",
    "Mist rose over the lake in the morning.",
    "I took a pencil and wrote a letter.",
    "A small boat floated near the shore.",
)


def format_typing_prompt(text, punctuation, capitals):
    if not punctuation:
        text = "".join(char for char in text if not unicodedata.category(char).startswith("P"))
    if not capitals:
        text = text.lower()
    return text


def typing_result(target, answer, elapsed):
    hits = Counter()
    correct = 0
    for expected, typed in zip(target, answer):
        if expected == typed:
            correct += 1
            if expected.isalpha():
                hits[expected.lower()] += 1
    accuracy = round(100 * correct / max(len(target), len(answer)))
    wpm = round(correct * 60 / (5 * max(elapsed, 1)))
    return {char.lower(): (count, hits[char.lower()])
            for char, count in Counter(target.lower()).items() if char.isalpha()}, accuracy, wpm
