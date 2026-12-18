# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Original short Finnish exercises inspired by the 2026 Helsinki Python MOOC."""


def populate(c):
    from curriculum_basics import populate as basics
    from curriculum_collections import populate as collections
    from curriculum_objects import populate as objects
    from curriculum_games import populate as games

    for part in (basics, collections, objects, games):
        part(c)
