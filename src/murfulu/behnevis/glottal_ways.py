"""Every way of lining a word's letters up with its reading, for rule 3.

Split from :mod:`murfulu.behnevis.glottal` on 2026-12-04, when remembering
dead ends took it past the project's 400 lines. The walk is the same; what
places the *ˈ* stays there.
"""

from __future__ import annotations

from murfulu.search.harakat import _UNWRITTEN, LETTERS

#: The mark Behnevis writes for the glottal stop.
MARK = "ˈ"
_VOWELS = frozenset("aāeiou")
#: What each letter may stand for in a reading.
_TABLE: dict[str, tuple[str, ...]] = {
    **LETTERS,
    "أ": LETTERS["ا"],
    "إ": LETTERS["ا"],
    "ؤ": LETTERS["و"],
    # ء is never the glide here: شیء is *šey* and ˈ, not *še* and *y*.
    "ء": ("", MARK),
}
#: At most this many ways of lining a word up with its reading are compared.
_MAX_WAYS = 400


def _ways(word: str, latin: str) -> list[list[tuple[int, str, str]]]:
    """Every way of lining the letters up with the reading.

    For each letter: where its Latin starts, its own Latin, and the short
    vowel the script leaves unwritten after it ('' if none). ع never has a
    vowel of its own *and* an unwritten one: the engine writes one for it.
    A letter and position no way can finish from is tried once (``dead``):
    the same ways, but no exponential time on a reading that does not line up.
    """
    found: list[list[tuple[int, str, str]]] = []
    dead: set[tuple[int, int]] = set()

    def walk(i: int, j: int, pieces: list[tuple[int, str, str]]) -> bool:
        if len(found) >= _MAX_WAYS:
            return True
        if (i, j) in dead:
            return False
        if i == len(word):
            if j == len(latin):
                found.append(list(pieces))
                return True
            return False
        letter = word[i]
        reached = False
        for spelled in _TABLE[letter]:
            ways = [spelled]
            if spelled and spelled[0] not in _VOWELS and spelled != MARK:
                ways.append(spelled[0] + spelled)  # a doubled letter
            for way in ways:
                if not latin.startswith(way, j):
                    continue
                k = j + len(way)
                reached = walk(i + 1, k, [*pieces, (j, way, "")]) or reached
                own_vowel = letter == "ع" and way in _VOWELS
                if k < len(latin) and latin[k] in _UNWRITTEN and not own_vowel:
                    tail = (j, way, latin[k])
                    reached = walk(i + 1, k + 1, [*pieces, tail]) or reached
        if not reached:
            dead.add((i, j))
        return reached

    walk(0, 0, [])
    return found
