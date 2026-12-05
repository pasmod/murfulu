"""Say what a generated word means, from the sentences the linguist accepted.

*namak* + *-dān* is not just a string. The rule that built it can carry a
sentence such as «ظرفی که {پایه} را در آن نگه می‌دارند», and filled with the
base it reads **ظرفی که نمک را در آن نگه می‌دارند** — "the vessel salt is
kept in".

**Whose sentences** (his answers of 2026-12-05): a sentence belongs to the
rule, and a rule with several meanings may have several (L10); we draft them,
he accepts, corrects or sets each aside, and **only the sentences he accepted
are shown to a reader** (L10b). Until 2026-12-05 the sentence came from the
semantic tag a rule carries, shared by every rule with that tag, and was ours;
that is gone. The accepted sentences live in the store
(:func:`murfulu.db.meanings.accepted_by_rule`) and the caller passes them in,
so the engine stays free of the database.

A word whose rule has no accepted sentence gets **no meaning** rather than a
made-up one: returning nothing is the honest answer.

``{معنای پایه}`` is the opening of the base's definition in Dehkhoda (L10c),
which only a word built in one step from a dictionary word has. A sentence
that needs it and cannot have it is left out rather than shown half-filled.

``{کارواژه}`` and ``{می‌کند}`` name the verb a stem belongs to — رفتن and
می‌رود for the stem رو — so a sentence on a stem reads as a dictionary does,
«کسی که می‌رود», instead of quoting a bare stem (the samples the project lead
approved on 2026-12-05). The engine does not know which verb a stem is from;
the caller does (:mod:`murfulu.generation` reads it off the lexicon) and
passes it in as a :class:`VerbSaid`. A sentence that needs it and has none is
left out, as with the base meaning.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from murfulu.engine.affix import DerivedForm
from murfulu.rules.pack import RulePack

#: The base word, and the opening of its Dehkhoda definition. The same
#: strings as :data:`murfulu.db.models.meanings.BASE`; repeated here so the
#: engine does not import the database layer.
BASE = "{پایه}"
BASE_MEANING = "{معنای پایه}"
#: The verb of the stem, as an infinitive and in the present.
VERB = "{کارواژه}"
DOES = "{می\u200cکند}"

#: The half-space after the present prefix می.
_ZWNJ = "\u200c"
#: The vowels a Latin present stem can end in; after one, the ending -ad
#: takes the glide ی: گو → می‌گوید, زا → می‌زاید, but رو (*rav*) → می‌رود.
_VOWELS = frozenset("aeiouāAEIOUĀ")

#: Where a definition's first sense ends.
_SENSE_END = re.compile(r"[.؛;]")
#: The grammatical tags and etymology a Dehkhoda definition opens with:
#: «(اِ)»، «(ص مرکب)»، «[ اَ ]».
_LEADING_NOTES = re.compile(r"^(\s*[(\[][^)\]]*[)\]])+")


def present(stem_fa: str, stem_latin: str) -> str:
    """A present stem as the third person present: کن → می‌کند, گو → می‌گوید.

    می, a half-space, the stem, and -ad, which is written د after a consonant
    and ید after a vowel. Whether the stem ends in a vowel is read off its
    Latin, since the Persian letter can be either: رو is *rav*, گو is *gu*.
    A stem already written with its ی takes د alone, whatever its Latin
    says: روی (*ru*) → می‌روید, زی (*zi*) → می‌زید, never می‌رویید.
    """
    vowel = stem_latin[-1:] in _VOWELS and not stem_fa.endswith("ی")
    ending = "ید" if vowel else "د"
    return f"می{_ZWNJ}{stem_fa}{ending}"


@dataclass(frozen=True)
class VerbSaid:
    """The verb a stem belongs to, as a sentence names it."""

    #: The infinitive: رفتن.
    infinitive_fa: str
    #: The present, third person: می‌رود.
    present_fa: str

    @classmethod
    def of(cls, infinitive_fa: str, stem_fa: str, stem_latin: str) -> VerbSaid:
        """From the infinitive and the present stem, both as the lexicon holds them."""
        return cls(infinitive_fa=infinitive_fa, present_fa=present(stem_fa, stem_latin))


@dataclass(frozen=True)
class Accepted:
    """One sentence the linguist accepted, and the bases it is for.

    **Where a rule's senses differ by what it is applied to, each says which**
    (the project lead's ruling on OPEN_QUESTIONS S62, 2026-12-05, «هر دو راه
    با هم»): kam- says «کسی یا چیزی که {پایه} کم دارد» of a noun and «کسی یا
    چیزی که کم {می‌کند}» of a present stem, and only the one that fits the
    base is shown. *base_kinds* are word-class names (``nam``, ``karbon_do``);
    empty means the sentence is for every base the rule takes. Where the
    program cannot tell which sense a word has, every sentence left is shown,
    and the screen says they are alternatives.
    """

    text_fa: str
    base_kinds: tuple[str, ...] = ()

    def fits(self, base_class: str) -> bool:
        """Whether this sentence may speak of a base of this class.

        An unrecorded class (empty) fits every sentence: not knowing the base
        is no reason to hide a meaning.
        """
        return not self.base_kinds or not base_class or base_class in self.base_kinds


@dataclass(frozen=True)
class Meaning:
    """What a form means, in every sentence the linguist accepted for its rule."""

    #: Every accepted sentence of the rule that made the form, filled in.
    texts_fa: tuple[str, ...] = ()
    #: The rule those sentences belong to.
    rule_id: str | None = None

    @property
    def text_fa(self) -> str | None:
        """The first sentence, or None. Several mean the rule has several meanings."""
        return self.texts_fa[0] if self.texts_fa else None

    def __bool__(self) -> bool:
        """True when something can actually be shown to a reader."""
        return bool(self.texts_fa)


def opening(definition: str | None, cut: bool = False) -> str | None:
    """The first sense of a Dehkhoda definition, without its leading notes.

    *cut* says karbon kept only the definition's first 200 characters; when
    the first sense runs to that end it is marked with «…», so a reader is not
    handed a sentence that stops mid-word as if it were complete.
    """
    text = _LEADING_NOTES.sub("", definition or "").strip()
    if not text:
        return None
    end = _SENSE_END.search(text)
    if end:
        return text[: end.start()].strip() or None
    return f"{text}…" if cut else text


def fill(
    template: str,
    base_fa: str,
    base_meaning: str | None = None,
    verb: VerbSaid | None = None,
) -> str | None:
    """One sentence with its placeholders filled, or None if it cannot be."""
    if BASE_MEANING in template:
        if not base_meaning:
            return None
        template = template.replace(BASE_MEANING, base_meaning)
    if VERB in template or DOES in template:
        if verb is None:
            return None
        template = template.replace(VERB, verb.infinitive_fa)
        template = template.replace(DOES, verb.present_fa)
    return template.replace(BASE, base_fa)


def compose(
    pack: RulePack,
    form: DerivedForm,
    sentences: Mapping[str, Sequence[str | Accepted]] | None = None,
    base_meaning: str | None = None,
    verb: VerbSaid | None = None,
) -> Meaning:
    """The meaning of one derived form: its last rule's accepted sentences.

    *sentences* maps a rule id to the sentences the linguist accepted for it;
    none passed means none accepted, and the form gets no meaning. The base
    the sentence talks about is what the last step was applied to, in
    Persian: the reader reads Persian, not the Latin working form. *verb* is
    the verb that base is a stem of, where the caller knows it. A sentence
    for another kind of base than the last step's is left out (:class:`Accepted`).
    """
    del pack  # the rules no longer carry sentences of their own (L10)
    if not form.path or not sentences:
        return Meaning()
    last = form.path[-1]
    rule_id = last.rule_id
    said = (
        Accepted(item) if isinstance(item, str) else item
        for item in sentences.get(rule_id, ())
    )
    filled = tuple(
        text
        for sentence in said
        if sentence.fits(last.base_class)
        and (text := fill(sentence.text_fa, form.base_fa, base_meaning, verb))
    )
    return Meaning(texts_fa=filled, rule_id=rule_id if filled else None)
