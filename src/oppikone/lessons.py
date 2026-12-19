"""Offline exercises and scoring shared by the Oppikone service."""

from collections import Counter
from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True)
class PassageSelection:
    text: str
    words: int
    completed: int
    offset: int = 0


def word_count(text):
    """Count words, excluding punctuation-only tokens such as dialogue dashes."""
    return sum(any(char.isalnum() for char in word) for word in text.split())


def select_passages(passages, target_words):
    """Choose the closest nonempty prefix ending at a passage boundary.

    If the nearest complete passage total misses the target by more than four
    words, also consider ending at a comma or semicolon. The returned cursor
    counts whole passages and the character offset consumed in the next one.
    """
    complete = []
    total = 0
    best_full = best_clause = None
    for passage in passages:
        for match in re.finditer(r"[,;][\"')]*(?=\s|$)", passage):
            end = match.end()
            prefix = passage[:end].strip()
            words = word_count(prefix)
            if not words or not word_count(passage[end:]):
                continue
            candidate = PassageSelection(" ".join([*complete, prefix]), total + words, len(complete), end)
            if best_clause is None or abs(candidate.words - target_words) < abs(best_clause.words - target_words):
                best_clause = candidate
        complete.append(passage.strip())
        total += word_count(passage)
        candidate = PassageSelection(" ".join(complete), total, len(complete))
        if best_full is None or abs(total - target_words) < abs(best_full.words - target_words):
            best_full = candidate
        if total >= target_words:
            break
    if best_full is None:
        raise ValueError("Kirjassa ei ole enää kirjoitettavaa.")
    if (abs(best_full.words - target_words) > 4 and best_clause is not None
            and abs(best_clause.words - target_words) < abs(best_full.words - target_words)):
        return best_clause
    return best_full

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
