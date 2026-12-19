"""Adaptive touch typing inspired by Keybr's published learning method.

Each layout has independent, time-to-type estimates. A minimum of six common
letters is practised first. Unlocking uses a measurable speed threshold;
exercise generation concentrates on the least confident available letter.
"""
from collections import defaultdict

MIN_SAMPLES = 5
HOME_ROW = frozenset("asdfghjklöä")
TOP_ROW = frozenset("qwertyuiopå")


def key_progress(db, username, layout, alphabet, settings):
    rows = {row[0]: row[1:] for row in db.execute("""SELECT letter,samples,mean_ms,accuracy,best_ms
            FROM typing_key_stats WHERE username=? AND layout=?""", (username, layout))}
    if settings["home_row"]:
        alphabet = sorted(alphabet, key=lambda letter: 0 if letter in HOME_ROW else (1 if letter in TOP_ROW else 2))
    keys = []
    target_ms = 12000 / settings["target_wpm"]
    for letter in alphabet:
        samples, mean, accuracy, best = rows.get(letter, (0, 0, 0, None))
        effective = mean / max(accuracy, .1) if mean else None
        current = target_ms / effective if effective and samples >= MIN_SAMPLES else 0
        if accuracy < .85:
            current = min(current, .99)
        highest = target_ms / best if best else 0
        keys.append({"letter": letter, "samples": samples, "wpm": round(12000 / effective, 1) if effective else 0,
                     "accuracy": round(100 * accuracy), "confidence": round(current, 3),
                     "best": round(highest, 3), "included": False})
    threshold = "confidence" if settings["recover_keys"] else "best"
    initial = min(len(keys), settings["unlock_letters"])
    for index, key in enumerate(keys):
        key["included"] = index < initial or key["best"] >= 1
    available = [key for key in keys if key["included"]]
    if all(key[threshold] >= 1 for key in available):
        next_key = next((key for key in keys if not key["included"]), None)
        if next_key:
            next_key["included"] = True
            available.append(next_key)
    weakest = min(available, key=lambda key: key[threshold])
    focus = weakest["letter"] if weakest[threshold] < 1 else None
    if focus is None and all(key["included"] for key in keys):
        focus = min(available, key=lambda key: key["confidence"])["letter"]
    return {"keys": keys, "focus": focus}


def update_keys(db, username, layout, prompt, samples):
    """Use elapsed time between consecutive keystrokes, with errors penalized.

    Smooth measured times and accuracy with an exponentially weighted average.
    Only calibrated letters earn a best effective time. Best time remains
    comparable if the learner changes their target words per minute.
    """
    previous = {row[0]: row[1:] for row in db.execute("""SELECT letter,samples,mean_ms,accuracy,best_ms
            FROM typing_key_stats WHERE username=? AND layout=?""", (username, layout))}
    observed = defaultdict(list)
    for position, milliseconds, hit in samples:
        letter = prompt[position].lower()
        if letter in "abcdefghijklmnopqrstuvwxyzåäö":
            observed[letter].append((milliseconds, hit))
    for letter, events in observed.items():
        count, mean, accuracy, best = previous.get(letter, (0, 0, 1., None))
        for milliseconds, hit in events:
            accuracy = .85 * accuracy + .15 * hit
            if milliseconds is not None:
                interval = max(20, min(milliseconds, 10000))
                mean = interval if count == 0 else .85 * mean + .15 * interval
                count += 1
                if count >= MIN_SAMPLES and accuracy >= .85:
                    effective = mean / max(accuracy, .1)
                    best = effective if best is None else min(best, effective)
        db.execute("""INSERT INTO typing_key_stats(username,layout,letter,samples,mean_ms,accuracy,best_ms)
            VALUES (?,?,?,?,?,?,?) ON CONFLICT(username,layout,letter) DO UPDATE SET
            samples=excluded.samples,mean_ms=excluded.mean_ms,accuracy=excluded.accuracy,best_ms=excluded.best_ms""",
            (username, layout, letter, count, mean, accuracy, best))


def pseudo_word(allowed, focus, transitions, rng):
    """Generate small, language-like words from the books' letter transitions."""
    for _ in range(12):
        word = ""
        length = rng.randint(3, 8)
        for _ in range(length):
            options = [(letter, frequency) for letter, frequency in transitions.get(word[-1:] or "^", ())
                       if letter in allowed]
            letter = rng.choices([item[0] for item in options], [item[1] for item in options])[0] if options else rng.choice(allowed)
            word += letter
        if focus is None or focus in word:
            return word
    position = rng.randrange(len(word))
    return word[:position] + focus + word[position + 1:]


def guided_lesson(corpus, layout, state, settings, rng):
    allowed = [key["letter"] for key in state["keys"] if key["included"]]
    focus = state["focus"]
    dictionary = corpus.guided_words(layout, allowed, focus) if settings["natural_words"] else []
    transitions = corpus.transitions(layout)
    words = []
    for _ in range(settings["lesson_words"]):
        if dictionary and (len(dictionary) >= 15 or rng.random() < .6):
            words.append(rng.choice(dictionary))
        else:
            words.append(pseudo_word(allowed, focus, transitions, rng))
    return format_words(words, settings, rng)


def format_words(words, settings, rng):
    result = []
    for word in words:
        if not settings["punctuation"]:
            word = word.replace("'", "").replace("-", "")
        if settings["capitals"] and rng.randrange(100) < settings["capital_percent"]:
            word = word.capitalize()
        if settings["punctuation"] and rng.randrange(100) < settings["punctuation_percent"]:
            word += rng.choice(".,!?;:")
        result.extend([word] * settings["repeat_words"])
    # The protocol accepts bounded prompts; never truncate a word in the middle.
    prompt = " ".join(result)
    return prompt if len(prompt) <= 4000 else prompt[:4001].rsplit(" ", 1)[0]
