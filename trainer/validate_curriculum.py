"""Validate the independently specified output of every reference solution.

Usage: python3 validate_curriculum.py /absolute/path/to/koodipaja
The interpreter used by the trainer must have pygame for the game sections.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

from build_curriculum import load
from src.check import missing


def main():
    app = Path(sys.argv[1]).resolve()
    curriculum = load()
    assert len({exercise.id for exercise in curriculum.exercises}) == len(curriculum.exercises)
    assert {section[0] for section in curriculum.sections} == {e.section_id for e in curriculum.exercises}
    ids = subprocess.check_output([app, "lessons"], text=True).splitlines()
    assert ids == [str(e.id) for e in curriculum.exercises]

    def verify(e):
        absent = missing(e.solution, e.requirements.splitlines())
        if absent:
            return f"{e.id} {e.title}: reference code is missing {absent}"
        result = subprocess.run([app, "check", str(e.id)], input=e.solution,
                                capture_output=True, text=True, timeout=15)
        if result.returncode or not result.stdout.startswith("pass\n\n"):
            return f"{e.id} {e.title}: expected {e.expected!r}; got {result.stdout!r} {result.stderr!r}"
        return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        errors = [error for error in pool.map(verify, curriculum.exercises) if error]
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        raise SystemExit(f"{len(errors)} curriculum exercises failed")
    print(f"Validated all {len(curriculum.exercises)} exercises in {len(curriculum.sections)} sections.")


if __name__ == "__main__":
    main()
