"""Read the installed Shakespeare corpus from the Koodipaja curriculum."""
from pathlib import Path

import progress

ALPHABET = "abcdefghijklmnopqrstuvwxyzåäö"
LETTER_MASK = {letter: 1 << index for index, letter in enumerate(ALPHABET)}


class Corpus:
    def __init__(self, path):
        self.path = Path(path)

    def books(self, language):
        with progress.database(self.path, "ro") as db:
            return [dict(zip(("id", "title", "author", "translator", "source", "count"), row))
                    for row in db.execute("""SELECT id,title,author,translator,source_url,passage_count
                        FROM typing_books WHERE language=? ORDER BY title COLLATE NOCASE""", (language,))]

    def book(self, language, book_id):
        return next((book for book in self.books(language) if book["id"] == book_id), None)

    def book_passages(self, book_id, position, limit):
        with progress.database(self.path, "ro") as db:
            return [row[0] for row in db.execute("""SELECT text FROM typing_passages
                        WHERE book_id=? AND position>=? ORDER BY position LIMIT ?""",
                        (book_id, position, limit))]

    def random_passages(self, language, limit, rng):
        books = self.books(language)
        selected = rng.choices(books, weights=[book["count"] for book in books], k=limit)
        with progress.database(self.path, "ro") as db:
            return [(db.execute("SELECT text FROM typing_passages WHERE book_id=? AND position=?",
                                (book["id"], rng.randrange(book["count"]))).fetchone()[0], book)
                    for book in selected]

    def random_words(self, language, count, rng):
        with progress.database(self.path, "ro") as db:
            size = db.execute("SELECT count(*) FROM typing_words WHERE language=?", (language,)).fetchone()[0]
            return [db.execute("SELECT word FROM typing_words WHERE language=? AND position=?",
                               (language, position)).fetchone()[0]
                    for position in rng.sample(range(size), min(count, size))]

    def alphabet(self, language):
        with progress.database(self.path, "ro") as db:
            frequencies = dict(db.execute("SELECT letter,frequency FROM typing_alphabet WHERE language=?", (language,)))
        letters = ALPHABET if language == "fi" else ALPHABET[:26]
        return sorted(letters, key=lambda letter: -frequencies.get(letter, 0))

    def guided_words(self, language, letters, focus):
        allowed = sum(LETTER_MASK[letter] for letter in letters)
        required = LETTER_MASK[focus] if focus else allowed
        with progress.database(self.path, "ro") as db:
            return [row[0] for row in db.execute("""SELECT word FROM typing_words
                WHERE language=? AND letter_mask & ~? = 0 AND letter_mask & ? != 0
                AND length(word) BETWEEN 3 AND 12 AND word NOT GLOB '*[^a-zåäö]*'
                ORDER BY frequency DESC, position LIMIT 1000""", (language, allowed, required))]

    def transitions(self, language):
        with progress.database(self.path, "ro") as db:
            model = {}
            for previous, following, count in db.execute(
                    "SELECT previous,following,frequency FROM typing_bigrams WHERE language=?", (language,)):
                model.setdefault(previous, []).append((following, count))
            return model
