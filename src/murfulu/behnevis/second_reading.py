"""The program's Behnevis beside a second, machine-made Latin, word by word.

The Daneshnameh sample (``rules/behnevis_second_reading.yaml``, written by
``tools/import_second_reading.py``) holds ten pages of «دانشنامهٔ علائی»: the
Persian, and a Latin version made with an AI model. This sets the program's
own Behnevis of the Persian against that Latin and sorts every difference by
what decides it:

- **a writing rule of the book** (shown with the number «نسخه ۲» gives it,
  :func:`.writing.shown`), and which side follows it where the rule alone
  settles that;
- **a question to the linguist**, where the book has no rule yet (L62, L66);
- **the reading** of the word (its vowels or letters), which no writing rule
  decides: a fault of the program's reading, of the Latin's, or an old
  pronunciation against today's.

**The Latin is not a reference.** It is a second reading, made by a machine.
Where the two differ the book decides; a word the two write alike may still be
wrong in both. The numbers say how often the program and the Latin agree, not
how often the program is right (docs/DECISIONS.md 2026-12-11).

The comparison itself is :func:`.gold.compare`, the one the gold check uses,
with the Latin in the place of the linguist's line.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from murfulu.behnevis import gold, writing
from murfulu.behnevis.sample import lay_out_line
from murfulu.behnevis.transcribe import Transcriber

RULES = Path(__file__).resolve().parents[3] / "rules"
SAMPLE = RULES / "behnevis_second_reading.yaml"
TEXTS = RULES / "behnevis_second_reading_kinds.yaml"

#: The sides a rule can find for. ``none``: no writing rule decides it.
AI, OURS, OPEN, NONE = "ai", "ours", "open", "none"

#: Prepositions the book writes apart from a noun (rule 9, «نسخه ۲» 10).
_PREPOSITIONS = {"be", "az", "dar", "bar", "bā", "tā"}
#: What ends a sentence, so the next word takes a capital (rule 3b).
_STOP = re.compile(r"[.!?؟:]\W*$")


@dataclass(frozen=True)
class Kind:
    """One kind of difference: what decides it, and in whose favour."""

    key: str
    #: The writing rule's key (version 12's), or None: no rule decides it.
    rule: str | None
    #: Who follows the rule: :data:`AI`, :data:`OURS`, :data:`OPEN` or :data:`NONE`.
    side: str
    #: The question to the linguist that asks about it, if any.
    question: str | None = None


def texts(path: Path = TEXTS) -> dict[str, dict[str, str]]:
    """What the screen says about each kind, in Persian (``label_fa``, ``what_fa``)."""
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {key: dict(value) for key, value in data["kinds"].items()}


KINDS: dict[str, Kind] = {
    one.key: one
    for one in (
        Kind("ezafe_unwritten", "17", AI),
        Kind("ezafe", "17", OPEN),
        Kind("preposition", "9", AI),
        Kind("preposition_ours", "9", OURS),
        Kind("bi", "9", OPEN),
        Kind("ast", "8", AI),
        Kind("perfect", "8", AI),
        Kind("perfect_ours", "8", OURS),
        Kind("conjunction", "23", AI),
        Kind("pronoun", "11", AI),
        Kind("verbal_noun", "6", OPEN),
        Kind("missing", None, NONE),
        Kind("joining", "16", OPEN),
        Kind("capital", "3b", OPEN),
        Kind("sentence_start", "3b", OPEN),
        Kind("start_capital", "3b", AI),
        Kind("start_capital_ours", "3b", OURS),
        Kind("stressed_i", "18", OPEN),
        Kind("stressed_i_vowel", "18", OPEN, question="L62"),
        Kind("glottal", "3", OPEN),
        Kind("arabic", None, NONE, question="L66"),
        Kind("tashdid", None, NONE),
        Kind("old_form", None, NONE),
        Kind("unread", None, NONE),
        Kind("reading", None, NONE),
    )
}


@dataclass
class Difference:
    """One difference: the Latin's words, the program's, and its kind."""

    ai: str
    ours: str
    kind: str

    def as_dict(self) -> dict[str, Any]:
        """For the screen."""
        return {"ai": self.ai, "ours": self.ours, "kind": self.kind}


@dataclass
class Paragraph:
    """One paragraph: the Persian, the Latin, the program's, and how they differ."""

    fa: str
    ai: str
    ours: str
    #: Each token of the Latin and of the program's, with its kind or None.
    ai_tokens: list[tuple[str, str | None]] = field(default_factory=list)
    ours_tokens: list[tuple[str, str | None]] = field(default_factory=list)
    differences: list[Difference] = field(default_factory=list)
    counts: Counter[str] = field(default_factory=Counter)

    def as_dict(self) -> dict[str, Any]:
        """For the screen."""
        return {
            "fa": self.fa,
            "ai": self.ai,
            "ours": self.ours,
            "ai_tokens": [list(t) for t in self.ai_tokens],
            "ours_tokens": [list(t) for t in self.ours_tokens],
            "differences": [d.as_dict() for d in self.differences],
        }


def _plain(text: str) -> str:
    """Letters only, as the gold check compares them, and no case."""
    return text.lower().replace("é", "e").replace("í", "i")


def _single(text: str) -> str:
    """A word with every doubled letter written once (Ammā: amā)."""
    return re.sub(r"(.)\1", r"\1", text)


def _no_glottal(text: str) -> str:
    return text.replace("ˈ", "")


def kind_of(ai: list[str], ours: list[str], verdict: str) -> str:
    """The kind of one difference, from its words and the gold check's verdict.

    ``ai`` and ``ours`` are the words as :func:`.gold.word` gives them.
    """
    if any(gold._PERSIAN.search(word) for word in ours):
        return "unread"
    if not ours or not ai:
        return "missing"
    if verdict == "ezafe":
        return "ezafe_unwritten" if ai and ai[-1].endswith("é") else "ezafe"
    if verdict == "joining" or (verdict == "rule" and len(ai) != len(ours)):
        return _joining(ai, ours)
    if len(ai) >= 2 and len(ours) == len(ai) - 1 and ours:
        # One word fewer: the old spelling joined what the Latin writes apart,
        # and the program read the joined word (بفعل bafal, آنست ānst).
        if ai[-1].lower() == "ast" and _plain(ours[-1]).endswith("st"):
            return "perfect_ours" if _perfect(ai[-2], ours[-1]) else "ast"
        if ai[0].lower() == "bi":
            return "bi"
        if ai[0].lower() in _PREPOSITIONS and ours[0].lower()[:1] == ai[0].lower()[:1]:
            return "preposition"
    if len(ai) != 1 or len(ours) != 1:
        return "reading"
    a, o = ai[0], ours[0]
    if a.lower() == o.lower():
        return "capital"
    if _plain(a) == _plain(o):
        if a.lower().replace("í", "i") == o.lower().replace("í", "i"):
            return (
                "stressed_i_vowel"
                if _after_vowel(a) or _after_vowel(o)
                else ("stressed_i")
            )
        return "ezafe"
    if _plain(_no_glottal(a)) == _plain(_no_glottal(o)):
        return "glottal"
    if _single(_plain(_no_glottal(a))) == _single(_plain(_no_glottal(o))):
        return "tashdid"
    if _glide(a, o):
        return "stressed_i_vowel"
    if _plain(a).replace("ova", "u") == _plain(o):
        return "old_form"
    return "reading"


def _perfect(participle: str, joined: str) -> bool:
    """Whether ``joined`` is ``participle`` + ast: rule 8's perfect (rafteast)."""
    return _plain(participle).endswith("e") and _plain(joined) == (
        _plain(participle) + "ast"
    )


def _after_vowel(word: str) -> bool:
    """Whether a word ends in -í or -i after a vowel, with or without y."""
    return bool(re.search(r"[aāeiou]y?[ií]$", word.lower()))


def _glide(a: str, o: str) -> bool:
    """Guneyí against Gunei: the -í after a vowel, with y on one side only."""
    a, o = _plain(a), _plain(o)
    return (
        _after_vowel(a)
        and _after_vowel(o)
        and a.replace("yi", "i") == o.replace("yi", "i")
    )


def _joining(ai: list[str], ours: list[str]) -> str:
    """Which joining rule a difference in word division falls under."""
    ai_apart = len(ai) > len(ours)
    apart, joined = (ai, ours) if ai_apart else (ours, ai)
    first = apart[0].lower() if apart else ""
    if not ai_apart:
        listed = writing.load()
        one = {writing.plain(word) for word in joined}
        if one & set(listed.conjunctions):
            return "conjunction"
        if one & listed.pronouns_always:
            return "pronoun"
        if (
            len(joined) == 1
            and len(apart) >= 2
            and _plain(apart[-1]).endswith("an")
            and _plain(joined[0]).startswith(_plain(apart[0]))
        ):
            return "verbal_noun"
    lowered = [w.lower() for w in apart]
    if "ast" in lowered[1:]:
        before = apart[lowered.index("ast", 1) - 1]
        if any(_perfect(before, w) for w in joined):
            return "perfect_ours" if ai_apart else "perfect"
        if any(w.lower().endswith("st") for w in joined):
            return "ast" if ai_apart else "joining"
    if first == "bi":
        return "bi"
    if first in _PREPOSITIONS and len(apart) >= 2:
        return "preposition" if ai_apart else "preposition_ours"
    return "joining"


def compare(ai: str, ours: str, *, arabic_words: int = 0) -> Paragraph:
    """One paragraph's Latin against the program's, every difference sorted.

    The first ``arabic_words`` words of the Latin are an Arabic sentence: their
    differences are the question L66, not a rule's.
    """
    found = gold.compare(ai, ours)
    paragraph = Paragraph(fa="", ai=ai, ours=ours)
    # The program's tokens each word of the Latin was matched to.
    written: dict[int, list[int]] = {}
    for j, linked in enumerate(found.links):
        for i in linked:
            written.setdefault(i, []).append(j)
    groups: list[tuple[list[int], list[int], str]] = []
    for i, (_, verdict, _) in enumerate(found.gold):
        if not verdict:
            continue
        tokens = written.get(i, [])
        if groups and groups[-1][1] == tokens and tokens and groups[-1][2] == verdict:
            groups[-1][0].append(i)
            continue
        groups.append(([i], tokens, verdict))
    ai_raw = ai.split()
    places = [k for k, token in enumerate(ai_raw) if gold.word(token)]
    ours_raw = [token for token, _ in found.system]

    def starts(raw: list[str], k: int) -> bool:
        return k == 0 or bool(_STOP.search(raw[k - 1]))

    ai_kind: dict[int, str] = {}
    ours_kind: dict[int, str] = {}
    # Each difference with the place in the program's line it stands at, so
    # the words only the program wrote fall in among them in order.
    placed: list[tuple[float, Difference]] = []

    def _at(tokens: list[int], first: int) -> float:
        """Where a difference stands in the program's line.

        A word the program did not write stands just after what the Latin's
        earlier words were matched to.
        """
        if tokens:
            return float(min(tokens))
        earlier = [j for i in range(first) for j in written.get(i, [])]
        return max(earlier, default=-1) + 0.5

    for words, tokens, verdict in groups:
        a = [found.gold[i][0] for i in words]
        o = [gold.word(found.system[j][0]) for j in tokens]
        kind = "arabic" if words[0] < arabic_words else kind_of(a, o, verdict)
        if kind == "capital":
            ai_starts = starts(ai_raw, places[words[0]])
            ours_starts = starts(ours_raw, tokens[0])
            if ai_starts != ours_starts:
                kind = "sentence_start"  # the two put a full stop apart
            elif ai_starts:
                # Both start a sentence here: one wrote it small.
                kind = "start_capital" if a[0][:1].isupper() else "start_capital_ours"
        placed.append(
            (_at(tokens, words[0]), Difference(" ".join(a), " ".join(o) or "—", kind))
        )
        paragraph.counts[kind] += len(words)
        for i in words:
            ai_kind[i] = kind
        for j in tokens:
            ours_kind.setdefault(j, kind)
    # Words only the program wrote: the gold check marks them, but no word of
    # the Latin is matched to them (Elm va ast against Elm ast; a review of
    # 2026-12-11 found them left out). They count under their kind; the
    # agreement stays a share of the Latin's words, as the screen says.
    added: list[int] = []
    for j, (token, verdict) in enumerate([*found.system, ("", None)]):
        alone = bool(verdict) and not found.links[j] and bool(gold.word(token))
        if alone and j not in ours_kind:
            added.append(j)
            continue
        if not added:
            continue
        o = [gold.word(found.system[k][0]) for k in added]
        kind = kind_of([], o, "rule")
        placed.append((float(added[0]), Difference("—", " ".join(o), kind)))
        paragraph.counts[kind] += len(added)
        for k in added:
            ours_kind[k] = kind
        added = []
    paragraph.differences = [d for _, d in sorted(placed, key=lambda one: one[0])]
    paragraph.counts["words"] = len(found.gold)
    paragraph.counts["same"] = len(found.gold) - len(ai_kind)
    # The Latin's tokens as written; a token with no letters has no word.
    by_place = {k: ai_kind.get(n) for n, k in enumerate(places)}
    paragraph.ai_tokens = [(t, by_place.get(k)) for k, t in enumerate(ai_raw)]
    paragraph.ours_tokens = [
        (t, ours_kind.get(j)) for j, (t, _) in enumerate(found.system)
    ]
    return paragraph


def load(path: Path = SAMPLE) -> dict[str, Any]:
    """The sample as it is filed."""
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data


def write(fa: str, transcriber: Transcriber) -> str:
    """The program's Behnevis of one paragraph of prose, as the screens write it."""
    from murfulu.behnevis import serve
    from murfulu.search.texts import lay_out

    units = [{"kind": "prose", "lines": [{"text": fa, "position": None}]}]
    shown, _, _ = lay_out({"units": units}, 0, len(units))
    serve.annotate(shown, transcriber, None)
    out: list[str] = []
    for unit in shown:
        for line in unit["lines"]:
            if line.get("words"):
                laid = lay_out_line(
                    line, verse=False, start=True, **serve.knowing(transcriber)
                )
                out.append(laid.latin_text())
    return " ".join(out)


def totals(paragraphs: list[Paragraph]) -> dict[str, int]:
    """The counts over every paragraph: words, the same, and each kind."""
    found: Counter[str] = Counter()
    for paragraph in paragraphs:
        found.update(paragraph.counts)
    return dict(found)


def run(transcriber: Transcriber, path: Path = SAMPLE) -> dict[str, Any]:
    """The whole comparison, as the screen shows it."""
    data = load(path)
    said = texts()
    pages: list[dict[str, Any]] = []
    every: list[Paragraph] = []
    for page in data["pages"]:
        shown = []
        for one in page["paragraphs"]:
            paragraph = compare(
                one["ai"],
                write(one["fa"], transcriber),
                arabic_words=int(one.get("arabic_words") or 0),
            )
            paragraph.fa = one["fa"]
            every.append(paragraph)
            shown.append(paragraph.as_dict())
        pages.append({"page": page["page"], "paragraphs": shown})
    return {
        "source": data["source"],
        "totals": totals(every),
        "kinds": [
            {
                "key": one.key,
                "rule": writing.shown(one.rule) if one.rule else None,
                "side": one.side,
                "label_fa": said[one.key]["label_fa"],
                "what_fa": said[one.key]["what_fa"],
                "question": one.question,
            }
            for one in KINDS.values()
        ],
        "pages": pages,
    }


#: The last run, the model it was run with and the corpus counts it read.
_LAST: list[tuple[Transcriber, object, dict[str, Any]]] = []


def cached(transcriber: Transcriber) -> dict[str, Any]:
    """:func:`run` once per loaded model: the sample does not change.

    Kept by the model's identity, not its value: a model is not hashable,
    and a new one is loaded only when its file or the lexicon changes. The
    corpus counts beside it decide which old joined spellings are split
    (:mod:`.joined`), so they are part of the key: the comparison writes
    as the reading screen does when they arrive or change.
    """
    from murfulu.behnevis import serve  # here, as in write()

    counts = serve.counts()
    for held, held_counts, found in _LAST:
        if held is transcriber and held_counts is counts:
            return found
    found = run(transcriber)
    _LAST[:] = [(transcriber, counts, found)]
    return found
