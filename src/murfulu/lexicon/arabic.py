"""Which words of the bank are Arabic, so word formation leaves them alone.

The linguist ruled on 2026-12-12 that murfulu has two parts: Behnevis handles
Arabic loanwords, word formation does not deal with Arabic words at all. This
module recognises them from what the data marks and nothing more; the marks
and their measured reliability are in ``rules/arabic_words.yaml``.

**Asked only through** :mod:`murfulu.lexicon.bank` (``exclusion``,
``is_excluded``, ``word_classes_of``), the one gate every word-formation path
goes through. Behnevis reads a reading's groups directly and never asks this,
which is how it keeps handling Arabic words.

Two marks, both on the reading itself:

- **letters**: the spelling holds a letter Persian writes only in Arabic
  words (ث ح ص ض ط ظ ع). A compound with one Arabic part is caught with it,
  as the linguist's own وام‌واژه group keeps such words out;
- **dehkhoda_tag**: Dehkhoda's tag «(از ع، …)» heads the definition.

And one mark the other way, also Dehkhoda's: **old_persian**, a definition
saying the word is Old Persian (ثور واهر, پرثنگا), where ث writes θ. Such a
word is not marked by its letters.

No word list, and no guess from the word's shape: an Arabic word spelled with
none of these letters and without the tag (سفره, ملت‌پروری) stays in word
formation until the data marks it (L73, UPSTREAM A23).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from murfulu.lexicon.categories import default_rules_directory
from murfulu.lexicon.entries import Reading

#: The file beside the other rule data.
ARABIC_WORDS_FILE = "arabic_words.yaml"

#: The kinds of mark, as :attr:`Mark.kind` names them.
LETTERS = "letters"
DEHKHODA_TAG = "dehkhoda_tag"


class ArabicWordsError(ValueError):
    """Raised when the file does not load. The message names the field."""


@dataclass(frozen=True)
class Mark:
    """Why a reading counts as Arabic: which mark, and what it found."""

    kind: str
    #: The letters found (``"ح"``), or the tag as the definition writes it.
    found: str

    def as_dict(self) -> dict[str, str]:
        """The mark as the routes and the measurement write it."""
        return {"kind": self.kind, "found": self.found}


@dataclass(frozen=True)
class ArabicWords:
    """The marks the file sets. An empty one marks nothing."""

    letters: frozenset[str] = frozenset()
    tag: re.Pattern[str] | None = None
    #: Dehkhoda saying the word is Old Persian; it lifts the letters' mark.
    old_persian: re.Pattern[str] | None = None
    version: str = ""

    def mark(self, reading: Reading) -> Mark | None:
        """The first mark the reading carries, or None.

        The letters are read in the Persian spelling, where they are written;
        the Latin has none of them (ح and ه are both *h*). The tag is read at
        the head of Dehkhoda's definition only.
        """
        found = "".join(sorted(set(reading.spelling_fa) & self.letters))
        if found and not self._old_persian(reading):
            return Mark(LETTERS, found)
        if self.tag is not None and reading.definition_fa:
            head = self.tag.match(reading.definition_fa)
            if head:
                return Mark(DEHKHODA_TAG, head.group(0).strip())
        return None

    def _old_persian(self, reading: Reading) -> bool:
        if self.old_persian is None or not reading.definition_fa:
            return False
        return self.old_persian.search(reading.definition_fa) is not None


def _pattern(path: Path, document: dict[str, Any], key: str) -> re.Pattern[str] | None:
    pattern = (document.get(key) or {}).get("pattern")
    try:
        return re.compile(str(pattern)) if pattern else None
    except re.error as wrong:
        raise ArabicWordsError(f"{path}: {key}.pattern: {wrong}") from None


def load(directory: Path | None = None) -> ArabicWords:
    """Read the file, checking that every letter is one letter."""
    path = (directory or default_rules_directory()) / ARABIC_WORDS_FILE
    document: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    letters_block = document.get("letters") or {}
    letters = [str(one) for one in letters_block.get("set") or []]
    odd = [one for one in letters if len(one) != 1]
    if odd:
        raise ArabicWordsError(f"{path}: letters must be single letters, not {odd}")
    return ArabicWords(
        letters=frozenset(letters),
        tag=_pattern(path, document, DEHKHODA_TAG),
        old_persian=_pattern(path, document, "old_persian"),
        version=str(document.get("version", "")),
    )


@lru_cache(maxsize=1)
def loaded() -> ArabicWords:
    """The marks, read once."""
    return load()


def mark(reading: Reading, words: ArabicWords | None = None) -> Mark | None:
    """Why ``reading`` counts as Arabic, or None when nothing marks it."""
    return (words or loaded()).mark(reading)
