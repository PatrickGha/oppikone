"""Prepare reproducible, keyboard-friendly Shakespeare texts from public-domain ebooks.

Usage: python3 prepare_books.py SOURCE_DIRECTORY OUTPUT.gz
SOURCE_DIRECTORY contains 100.txt, the Finnish numbered text files, and
finnish.tsv (Gutenberg ebook number, tab, title, including 13318 Runoelmia).
"""
import gzip
import json
from pathlib import Path
import re
import sys
import textwrap
import unicodedata

TRANSLATION = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                             "»": '"', "«": '"', "„": '"', "—": ' - ', "–": '-',
                             "…": '...', "æ": 'ae', "Æ": 'Ae', "œ": 'oe', "Œ": 'Oe',
                             "[": '(', "]": ')', "_": '', "*": '', "=": '-', "¦": ''})


def ebook(path):
    text = path.read_text(encoding="utf-8-sig")
    match = re.search(r"(?ms)^\*\*\* START OF THE PROJECT GUTENBERG EBOOK[^\n]*\n(.*?)^\*\*\* END OF THE PROJECT GUTENBERG EBOOK", text)
    if not match:
        raise ValueError(f"Missing ebook boundaries: {path}")
    text = re.split(r"(?im)^End of Project Gutenberg['’]s|^End of the Project Gutenberg", match[1], maxsplit=1)[0]
    # Two Finnish transcriptions contain Latin-1 letters decoded as MacRoman.
    if path.stem in ("40115", "40174"):
        text = text.translate(str.maketrans("‰ˆƒ÷Î", "äöÄÖë"))
    return text


def normalize(text, language):
    text = re.sub(r"\[\d+\]", "", text).translate(TRANSLATION)
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,!?;:'\"-()"
    if language == "fi":
        allowed += "äöåÄÖÅ"
    result = []
    for char in text:
        if char in allowed:
            result.append(char)
        elif char.isspace():
            result.append(" ")
        elif char.isalpha():
            result.extend(c for c in unicodedata.normalize("NFKD", char) if c in allowed)
        else:
            result.append(" ")
    return " ".join("".join(result).split())


def sentences(text, language):
    for paragraph in re.split(r"\n\s*\n", text):
        lines = []
        for line in paragraph.splitlines():
            line = re.sub(r"[ \t]{3,}\d+$", "", line).strip()
            # Standalone speaker names, acts, sonnet numbers and end markers
            # are navigation metadata, not sentences to practise.
            if not line or line.isupper() or re.fullmatch(r"\(?[IVXLCDM]+\)?\.?|\d+", line):
                continue
            if re.match(r"(?i)^(?:[a-zäöå]+ kohtaus\.|sonetit i--xxx suomennettu)", line):
                continue
            line = re.sub(r"(?i)^scene\s+[ivxlcdm]+[.:]\s*", "", line)
            lines.append(line)
        paragraph = normalize(" ".join(lines), language)
        if not paragraph:
            continue
        # Keep punctuation with its sentence, including closing quotation marks.
        for sentence in re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"')])\s+", paragraph):
            for chunk in textwrap.wrap(sentence, width=220, break_long_words=False, break_on_hyphens=False):
                if any(c.isalpha() for c in chunk):
                    yield chunk


def make_book(number, language, title, source, body, translator=""):
    parts = list(sentences(body, language))
    if len(parts) < 10:
        raise ValueError(f"Unexpectedly short book: {title} ({len(parts)})")
    return {"id": number, "language": language, "title": title, "translator": translator,
            "source": f"https://www.gutenberg.org/ebooks/{source}", "sentences": parts}



ENGLISH_TITLES = (
    "The Sonnets", "All's Well That Ends Well", "Antony and Cleopatra", "As You Like It",
    "The Comedy of Errors", "Coriolanus", "Cymbeline", "Hamlet", "Henry IV, Part 1",
    "Henry IV, Part 2", "Henry V", "Henry VI, Part 1", "Henry VI, Part 2", "Henry VI, Part 3",
    "Henry VIII", "King John", "Julius Caesar", "King Lear", "Love's Labour's Lost", "Macbeth",
    "Measure for Measure", "The Merchant of Venice", "The Merry Wives of Windsor",
    "A Midsummer Night's Dream", "Much Ado About Nothing", "Othello", "Pericles, Prince of Tyre",
    "Richard II", "Richard III", "Romeo and Juliet", "The Taming of the Shrew", "The Tempest",
    "Timon of Athens", "Titus Andronicus", "Troilus and Cressida", "Twelfth Night",
    "The Two Gentlemen of Verona", "The Two Noble Kinsmen", "The Winter's Tale",
    "A Lover's Complaint", "The Passionate Pilgrim", "The Phoenix and the Turtle",
    "The Rape of Lucrece", "Venus and Adonis",
)

def english_books(directory):
    text = ebook(directory / "100.txt")
    contents = text.index("                    Contents")
    first = text.index("\nTHE SONNETS\n", contents)
    titles = [line.strip() for line in text[contents:first].splitlines()[1:] if line.strip()]
    starts = [text.index(f"\n{title}\n", first) for title in titles] + [len(text)]
    for number, (title, display_title, start, end) in enumerate(zip(titles, ENGLISH_TITLES, starts[:-1], starts[1:], strict=True), 100001):
        body = text[start + len(title) + 2:end]
        acts = list(re.finditer(r"(?m)^ACT I[. ]*$", body))
        if acts:
            act = acts[-1].start()
            # Preserve the induction or prologue where it precedes Act I.
            cast = re.search(r"(?i)Dramatis Person", body)
            if cast:
                prologues = list(re.finditer(r"(?m)^(?:INDUCTION|(?:THE )?PROLOGUE)[. ]*$", body[cast.end():act]))
                if prologues:
                    act = cast.end() + prologues[-1].start()
            body = body[act:]
        elif title == "THE RAPE OF LUCRECE":
            body = body.split("THE ARGUMENT.", 1)[1]
        elif title == "VENUS AND ADONIS":
            body = body.split("\nVENUS AND ADONIS\n", 1)[1]
        yield make_book(number, "us", display_title, 100, body)


def finnish_books(directory):
    for line in (directory / "finnish.tsv").read_text().splitlines():
        number, title = line.split("\t", 1)
        body = ebook(directory / f"{number}.txt")
        if number == "13318":
            # Cajander's thirty standalone sonnet translations. The following
            # two poems repeat passages already present in Love's Labour's Lost.
            body = body.split("SONETTEJA.", 1)[1].split("(Sonetit I--XXX", 1)[0]
            title = "Sonetteja (I–XXX)"
        else:
            start = re.search(r"(?m)^ENSIM[M]?ÄINEN NÄYTÖS\.?\s*$", body)
            if not start:
                raise ValueError(f"First act missing: {number}")
            introduction = re.search(r"(?m)^(?:PROLOGI|JOHDANTO)\.\s*$", body[:start.start()])
            start_position = introduction.start() if introduction else start.start()
            body = re.split(r"(?im)^\s*(?:SELITYKSIÄ|VIITESELITYKSET|SELITYKSET|VIITTEET|MUISTUTUKSIA)\s*[:.]?\s*$", body[start_position:], maxsplit=1)[0]
        yield make_book(int(number), "fi", title, number, body, "Paavo Cajander (1846–1913)")


def main():
    source, destination = map(Path, sys.argv[1:])
    books = [*finnish_books(source), *english_books(source)]
    data = json.dumps(books, ensure_ascii=False, separators=(",", ":")).encode()
    destination.write_bytes(gzip.compress(data, compresslevel=9, mtime=0))
    for language in ("fi", "us"):
        selected = [book for book in books if book["language"] == language]
        print(language, len(selected), sum(len(book["sentences"]) for book in selected))


if __name__ == "__main__":
    main()
