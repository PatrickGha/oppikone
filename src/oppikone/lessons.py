"""Offline exercises and scoring shared by the Oppikone service."""

from collections import Counter
import shlex

LETTER_GROUPS = ("aist", "eno", "klum", "prv", "jhdy", "äö", "gbcfqwxzå")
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
CREATIVE = (
    "Kirjoita muutama lause siitä, mitä löytäisit salaisesta huoneesta.",
    "Keksi lyhyt tarina eläimestä, joka osaa puhua.",
)
BONUS_STORIES = (
    "Keksi tarina robotista, joka opettelee leipomaan korvapuusteja.",
    "Kirjoita, mitä metsässä tapahtuu, kun siili löytää pienen avaimen.",
    "Kuvittele, että saat postikortin Kuusta. Mitä siinä lukee?",
)
TERMINAL_SEQUENCE = ("pwd", "ls", "pwd", "cd", "ls", "cat", "nano", "cd", "cat", "nano")


def typing_prompt(stats, rng):
    letters = ""
    for group in LETTER_GROUPS:
        letters += group
        if any(stats.get(char, (0, 0))[0] < 8 or
               stats[char][1] / stats[char][0] < 0.85 for char in group):
            break

    def weight(char):
        attempts, hits = stats.get(char, (0, 0))
        return 1 + 4 * (attempts - hits + 2) / (attempts + 2)

    focus = rng.choices(letters, weights=[weight(char) for char in letters], k=4)
    words = [word for word in WORDS if set(word) <= set(letters)]
    review = rng.sample(words, k=min(2, len(words)))
    groups = []
    for char in focus:
        practice = rng.choices(letters, k=5)
        practice[rng.randrange(5)] = char
        groups.append("".join(practice))
    return " ".join(groups + review)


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


def terminal_exercise(completed, rng):
    # Every fifth success revisits earlier material.
    index = min(completed - completed // 5, len(TERMINAL_SEQUENCE) - 1)
    if completed and completed % 5 == 4:
        command = rng.choice(TERMINAL_SEQUENCE[:index])
    elif completed - completed // 5 >= len(TERMINAL_SEQUENCE):
        command = rng.choice(TERMINAL_SEQUENCE)
    else:
        command = TERMINAL_SEQUENCE[index]

    folder = rng.choice(("kuvat", "muistiinpanot", "harjoitukset", "tarinat"))
    filename = rng.choice(("ohje.txt", "lista.txt", "viesti.txt"))
    setting = f"kieli={rng.choice(('suomi', 'englanti', 'ruotsi'))}" if command == "nano" else ""
    examples = {
        "pwd": ("Näytä nykyisen hakemiston polku.", "pwd", "/home/oppikone"),
        "ls": ("Listaa nykyisen hakemiston sisältö.", "ls", f"{folder}  {filename}"),
        "cd": (f"Siirry hakemistoon {folder}.", f"cd {folder}", f"/home/oppikone/{folder}"),
        "cat": (f"Näytä tiedoston {filename} sisältö.", f"cat {filename}", "Tämä on harjoitustiedosto."),
        "nano": (f"Avaa asetukset.conf nanossa ja vaihda riviksi {setting}. "
                 "Tallenna Ctrl+O ja Enter, sulje Ctrl+X.",
                 "nano asetukset.conf", "Asetustiedosto tallennettu."),
    }
    prompt, expected, output = examples[command]
    return {"prompt": prompt, "expected": expected, "output": output, "hint": expected, "setting": setting}


def terminal_matches(expected, answer):
    try:
        return shlex.split(answer) == shlex.split(expected)
    except ValueError:
        return False
