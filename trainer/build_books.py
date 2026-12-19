"""Import the bundled public-domain writing corpus into the shared curriculum."""
from collections import Counter
import gzip
import json
from pathlib import Path
import re

ALPHABET = "abcdefghijklmnopqrstuvwxyzåäö"
LETTER_MASK = {letter: 1 << index for index, letter in enumerate(ALPHABET)}


def import_books(db):
    with gzip.open(Path(__file__).with_name("books") / "shakespeare.json.gz", "rt", encoding="utf-8") as source:
        books = json.load(source)
    words = {language: Counter() for language in ("fi", "us")}
    for book in books:
        passages = book["sentences"]
        language = book["language"]
        db.execute("INSERT INTO typing_books VALUES (?,?,?,?,?,?,?)", (
            book["id"], language, book["title"], "William Shakespeare (1564–1616)",
            book["translator"], book["source"], len(passages)))
        db.executemany("INSERT INTO typing_passages VALUES (?,?,?)",
                       ((book["id"], position, text) for position, text in enumerate(passages)))
        letters = "a-zåäö" if language == "fi" else "a-z"
        pattern = rf"[{letters}]+(?:['\-][{letters}]+)*"
        for passage in passages:
            words[language].update(re.findall(pattern, passage.lower()))
    for language, counts in words.items():
        letters = Counter()
        transitions = Counter()
        rows = []
        for position, (word, count) in enumerate(sorted(counts.items())):
            plain = "".join(letter for letter in word if letter in LETTER_MASK)
            mask = sum(LETTER_MASK[letter] for letter in set(plain))
            rows.append((language, position, word, mask, count))
            for char in plain:
                letters[char] += count
            for pair in zip("^" + plain, plain + "$"):
                transitions[pair] += count
        db.executemany("INSERT INTO typing_words VALUES (?,?,?,?,?)", rows)
        db.executemany("INSERT INTO typing_alphabet VALUES (?,?,?)",
                       ((language, letter, count) for letter, count in letters.items()))
        db.executemany("INSERT INTO typing_bigrams VALUES (?,?,?,?)",
                       ((language, previous, following, count) for (previous, following), count in transitions.items()))
