"""The automatic Behnevis measured against the linguist's own, word by word.

``rules/behnevis_gold.yaml`` holds the example lines the linguist wrote in the
Behnevis book, each with its Persian (:func:`load`). The system writes the
same Persian; :func:`compare` sets its line beside the linguist's and gives
every word of the linguist's line a verdict: the same, or different in one
of :data:`CATEGORIES`:

``reading``  the word's letters differ: its pronunciation (*Est* for *ast*),
             or no reading at all
``ezafe``    the same word, with the ezafe on one side only (*Gol* for *Golé*)
``capital``  the same word, the first letter's case apart (*Del* for *del*)
``joining``  the same letters, cut into words differently (*az ānjā ke* for
             *azānjāke*)
``rule``     the same word in another writing rule's form: *í* or *i* (rule
             18), *Xāneé* or *Xāneyé*; or a word one side has and the other not
``arabic``   a word of an Arabic quotation, which no rule covers yet

A word gets one verdict, the first that applies in the order reading,
ezafe, capital, rule — so a word with another reading *and* a capital counts
as a reading. Punctuation is not compared, and the signs for ع and ء (ˈ, ʿ,
') count as one. Only this module's comparison is tested without a model;
``tools/measure_behnevis_gold.py`` runs the system.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import yaml

GOLD = Path(__file__).resolve().parents[3] / "rules" / "behnevis_gold.yaml"

CATEGORIES = ("reading", "ezafe", "capital", "joining", "rule", "arabic")

LABELS_DE = {
    "reading": "Lesung (Aussprache)",
    "ezafe": "Ezafe nicht markiert",
    "capital": "Großbuchstabe",
    "joining": "Zusammen- oder Getrenntschreibung",
    "rule": "andere Schreibregel",
    "arabic": "Arabisch",
}

LABELS_FA = {
    "reading": "خوانش",
    "ezafe": "کسرهٔ اضافه",
    "capital": "نویسهٔ بزرگ",
    "joining": "پیوسته یا جدا",
    "rule": "دستوری دیگر",
    "arabic": "عربی",
}

#: The signs the book and the bank use for ع and ء, folded to one.
_GLOTTAL = str.maketrans({"ʿ": "ˈ", "ʾ": "ˈ", "'": "ˈ", "’": "ˈ", "`": "ˈ"})

#: What is cut from a word's edges before it is compared.
_EDGES = re.compile(r"^[^\wˈ]+|[^\wˈ]+$")

_VOWELS = "aāeiouéí"
_PERSIAN = re.compile(r"[؀-ۿ]")


@dataclass(frozen=True)
class Entry:
    """One example of the book: its Behnevis lines and where the Persian is."""

    id: str
    rule: str
    behnevis: tuple[str, ...]
    #: The Persian lines, for prose; None for verse, read from the corpus.
    fa: tuple[str, ...] | None = None
    #: "book", "reconstructed", or "corpus".
    persian: str = "corpus"
    document: str | None = None
    units: tuple[int, ...] = ()
    #: Words of the linguist's line that seem a slip of the book: not counted.
    unsure: frozenset[str] = frozenset()
    #: Words of an Arabic quotation.
    arabic: frozenset[str] = frozenset()
    #: The book's own line, where his ruling corrected it; ``behnevis`` is
    #: then the line as ruled, and that is what is compared.
    book: tuple[str, ...] | None = None
    #: The questions whose answers corrected the line (L58, L59, L60).
    ruled: tuple[str, ...] = ()

    @property
    def verse(self) -> bool:
        """A poem's lines, read from the corpus."""
        return self.document is not None


def load(path: Path = GOLD) -> tuple[int, list[Entry]]:
    """The book version the set was copied from, and its entries."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = [
        Entry(
            id=item["id"],
            rule=str(item["rule"]),
            behnevis=(item["behnevis"],),
            fa=(item["fa"],),
            persian=item.get("persian", "reconstructed"),
            unsure=frozenset(item.get("unsure", ())),
            arabic=frozenset(item.get("arabic", ())),
            book=(item["book"],) if "book" in item else None,
            ruled=tuple(item.get("ruled", ())),
        )
        for item in raw.get("prose") or []
    ]
    entries += [
        Entry(
            id=item["id"],
            rule=str(item["rule"]),
            behnevis=tuple(item["behnevis"]),
            document=item["document"],
            units=tuple(item["units"]),
            unsure=frozenset(item.get("unsure", ())),
            arabic=frozenset(item.get("arabic", ())),
            book=tuple(item["book"]) if "book" in item else None,
            ruled=tuple(item.get("ruled", ())),
        )
        for item in raw.get("verse") or []
    ]
    return int(raw["book_version"]), entries


def word(token: str) -> str:
    """A token as it is compared: punctuation cut, the glottal signs as one."""
    return _EDGES.sub("", token.translate(_GLOTTAL))


def _core(text: str) -> str:
    """Letters only: no case, *é* and *í* as *e* and *i*."""
    return text.lower().replace("é", "e").replace("í", "i")


def _ezafe(text: str) -> tuple[str, bool]:
    """A word without a final ezafe, and whether it had one."""
    if text.endswith("yé") and len(text) > 2 and text[-3].lower() in _VOWELS:
        return text[:-2], True
    if text.endswith("é") and len(text) > 1:
        return text[:-1], True
    return text, False


def pair(gold: str, system: str) -> str | None:
    """The verdict on one word of the linguist's against one of the system's."""
    if gold == system:
        return None
    if _PERSIAN.search(system):
        return "reading"  # the system had no reading and wrote the Persian
    gold_base, gold_ezafe = _ezafe(gold)
    system_base, system_ezafe = _ezafe(system)
    if _core(gold_base) != _core(system_base):
        if gold_ezafe and _core(gold[:-1]) == _core(system):
            return "ezafe"  # bālāyé, written bālāy: the ی read, the ezafe not
        return "reading"
    if gold_ezafe != system_ezafe:
        return "ezafe"
    if (
        gold_base[:1] != system_base[:1]
        and gold_base[:1].lower() == system_base[:1].lower()
    ):
        return "capital"
    return "rule"


@dataclass
class Comparison:
    """A line of the linguist's beside the system's, word by word."""

    #: Each word of the linguist's line: (word, verdict or None, counted).
    gold: list[tuple[str, str | None, bool]] = field(default_factory=list)
    #: Each token of the system's line as written: (token, verdict or None).
    system: list[tuple[str, str | None]] = field(default_factory=list)
    #: For each token of the system's line, the words of the linguist's line
    #: it was matched to (their places in :attr:`gold`).
    links: list[list[int]] = field(default_factory=list)
    #: Each token of the linguist's line as written: (token, verdict or None).
    linguist: list[tuple[str, str | None]] = field(default_factory=list)

    def differences(self) -> list[tuple[str, str, str]]:
        """(the linguist's words, the system's, verdict) for each difference.

        Neighbouring words matched to the same system words go together.
        """
        written: dict[int, list[int]] = {}
        for j, linked in enumerate(self.links):
            for i in linked:
                written.setdefault(i, []).append(j)
        out: list[tuple[list[int], list[int], str]] = []
        for i, (_, verdict, counted) in enumerate(self.gold):
            if not verdict or not counted:
                continue
            tokens = written.get(i, [])
            if out and out[-1][1] == tokens and tokens and out[-1][2] == verdict:
                out[-1][0].append(i)
                continue
            out.append(([i], tokens, verdict))
        return [
            (
                " ".join(self.gold[i][0] for i in words),
                " ".join(word(self.system[j][0]) for j in tokens) or "—",
                verdict,
            )
            for words, tokens, verdict in out
        ]

    def counts(self) -> Counter[str]:
        """Counted words, the same ones, and each verdict."""
        found: Counter[str] = Counter()
        for _, verdict, counted in self.gold:
            if counted:
                found["words"] += 1
                found[verdict or "same"] += 1
        return found


def compare(
    gold_line: str,
    system_line: str,
    unsure: Iterable[str] = (),
    arabic: Iterable[str] = (),
) -> Comparison:
    """The linguist's line and the system's, word by word (:func:`pair`)."""
    unsure, arabic = {word(w) for w in unsure}, {word(w) for w in arabic}
    gold_raw = [(i, word(t)) for i, t in enumerate(gold_line.split())]
    gold_index = [i for i, w in gold_raw if w]
    gold = [w for _, w in gold_raw if w]
    raw = system_line.split()
    tokens = [(i, word(t)) for i, t in enumerate(raw)]
    system_index = [i for i, w in tokens if w]
    system = [w for _, w in tokens if w]
    gold_verdicts: list[str | None] = [None] * len(gold)
    system_verdicts: list[str | None] = [None] * len(system)
    links: list[list[int]] = [[] for _ in system]
    matcher = SequenceMatcher(None, gold, system, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                links[j1 + k].append(i1 + k)
            continue
        block = _block(gold[i1:i2], system[j1:j2])
        for k, (g_verdict, linked) in enumerate(block):
            gold_verdicts[i1 + k] = g_verdict
            for j in linked:
                system_verdicts[j1 + j] = system_verdicts[j1 + j] or g_verdict
                links[j1 + j].append(i1 + k)
        for j in range(j1, j2):
            if system_verdicts[j] is None and not any(
                j - j1 in linked for _, linked in block
            ):
                system_verdicts[j] = "rule"  # a word the linguist's line lacks
    result = Comparison()
    for g, verdict in zip(gold, gold_verdicts, strict=True):
        if g in arabic and verdict is not None:
            verdict = "arabic"
        result.gold.append((g, verdict, g not in unsure))
    shown: dict[int, str | None] = dict(zip(system_index, system_verdicts, strict=True))
    result.system = [(token, shown.get(i)) for i, token in enumerate(raw)]
    matched = dict(zip(system_index, links, strict=True))
    result.links = [matched.get(i, []) for i in range(len(raw))]
    theirs = dict(zip(gold_index, (v for _, v, _ in result.gold), strict=True))
    result.linguist = [(t, theirs.get(i)) for i, t in enumerate(gold_line.split())]
    return result


def _block(
    gold: Sequence[str], system: Sequence[str]
) -> list[tuple[str | None, set[int]]]:
    """Verdicts for a stretch where the lines differ, with the words matched.

    For each word of the linguist's, the system's words it was matched to:
    word for word where both sides have as many, else by their letters.
    """
    if not system:
        return [("rule", set()) for _ in gold]  # words the system did not write
    if len(gold) == len(system):
        return [
            (pair(g, s), {k}) for k, (g, s) in enumerate(zip(gold, system, strict=True))
        ]
    # Map letters to words, on both sides, and match the letters.
    g_text, g_owner = _letters(gold)
    s_text, s_owner = _letters(system)
    links: list[set[int]] = [set() for _ in gold]
    matcher = SequenceMatcher(None, g_text, s_text, autojunk=False)
    for a, b, size in matcher.get_matching_blocks():
        for k in range(size):
            links[g_owner[a + k]].add(s_owner[b + k])
    # Gold words that share a system word belong together (azānjāke | az ānjā ke).
    shared = Counter(j for linked in links for j in linked)
    out: list[tuple[str | None, set[int]]] = []
    for i, linked in enumerate(links):
        if not linked:
            out.append(("reading", set()))
            continue
        group_gold = [i] + [
            k for k, other in enumerate(links) if k != i and other & linked
        ]
        if len(linked) == 1 and shared[next(iter(linked))] == 1:
            verdict = pair(gold[i], system[next(iter(linked))])
        else:
            together = "".join(gold[k] for k in sorted(group_gold))
            written = "".join(system[j] for j in sorted(linked))
            same = _core(together) == _core(written) or _core(
                _ezafe(together)[0]
            ) == _core(_ezafe(written)[0])
            out.append(("joining" if same else "reading", linked))
            continue
        out.append((verdict, linked))
    return out


def _letters(words: Sequence[str]) -> tuple[str, list[int]]:
    """The words' letters run together (:func:`_core`), and which word each is."""
    text: list[str] = []
    owner: list[int] = []
    for i, w in enumerate(words):
        for letter in _core(w):
            text.append(letter)
            owner.append(i)
    return "".join(text), owner


def ezafe_missing(comparison: Comparison) -> int:
    """Counted words with the linguist's ezafe where the system wrote none.

    Whatever else differs in them: a word's verdict names one thing only.
    """
    written: dict[int, list[str]] = {}
    for (token, _), linked in zip(comparison.system, comparison.links, strict=True):
        for i in linked:
            written.setdefault(i, []).append(word(token))
    return sum(
        1
        for i, (w, verdict, counted) in enumerate(comparison.gold)
        if counted
        and verdict
        and _ezafe(w)[1]
        and not any(_ezafe(t)[1] for t in written.get(i, []))
    )


def totals(comparisons: Iterable[Comparison]) -> dict[str, Any]:
    """The counts over many lines, and the share of words the same."""
    found: Counter[str] = Counter()
    lines = same_lines = 0
    for comparison in comparisons:
        counts = comparison.counts()
        found += counts
        lines += 1
        same_lines += counts["words"] == counts["same"]
    words = found["words"]
    return {
        "lines": lines,
        "lines_same": same_lines,
        "words": words,
        "same": found["same"],
        "share": round(found["same"] / words, 4) if words else 0.0,
        "differ": {c: found[c] for c in CATEGORIES},
    }
