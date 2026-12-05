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

#: Where a definition's first sense ends.
_SENSE_END = re.compile(r"[.؛;]")
#: The grammatical tags and etymology a Dehkhoda definition opens with:
#: «(اِ)»، «(ص مرکب)»، «[ اَ ]».
_LEADING_NOTES = re.compile(r"^(\s*[(\[][^)\]]*[)\]])+")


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


def fill(template: str, base_fa: str, base_meaning: str | None = None) -> str | None:
    """One sentence with its placeholders filled, or None if it cannot be."""
    if BASE_MEANING in template:
        if not base_meaning:
            return None
        template = template.replace(BASE_MEANING, base_meaning)
    return template.replace(BASE, base_fa)


def compose(
    pack: RulePack,
    form: DerivedForm,
    sentences: Mapping[str, Sequence[str]] | None = None,
    base_meaning: str | None = None,
) -> Meaning:
    """The meaning of one derived form: its last rule's accepted sentences.

    *sentences* maps a rule id to the sentences the linguist accepted for it;
    none passed means none accepted, and the form gets no meaning. The base
    the sentence talks about is what the last step was applied to, in
    Persian: the reader reads Persian, not the Latin working form.
    """
    del pack  # the rules no longer carry sentences of their own (L10)
    if not form.path or not sentences:
        return Meaning()
    rule_id = form.path[-1].rule_id
    filled = tuple(
        text
        for template in sentences.get(rule_id, ())
        if (text := fill(template, form.base_fa, base_meaning))
    )
    return Meaning(texts_fa=filled, rule_id=rule_id if filled else None)
