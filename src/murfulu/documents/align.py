"""Which part of one version is which part of another.

Used twice: to bring two people's versions together (:mod:`.merge`) and to say
what was written against the original (:mod:`.changes`). Both need the same
answer — *this paragraph is that paragraph, changed* — and two answers to it
would report a change the merge did not see.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from difflib import SequenceMatcher

from murfulu.documents.schema import LISTS, TEXTBLOCKS, Node
from murfulu.documents.text import plain

#: Two paragraphs this alike are one paragraph, edited.
ALIKE = 0.5


def key(node: Node) -> str:
    """A node as one string: equal nodes, equal strings."""
    return json.dumps(node, ensure_ascii=False, sort_keys=True)


def _family(node: Node) -> str:
    """What a node can be compared with: a paragraph may become a heading."""
    if node["type"] in TEXTBLOCKS:
        return "line"
    return "list" if node["type"] in LISTS else str(node["type"])


def _alike(one: Node, other: Node) -> bool:
    if _family(one) != _family(other):
        return False
    said, then = plain(one), plain(other)
    if not said.strip() or not then.strip():
        return False
    # `quick_ratio` is an upper bound, and cheap: most pairs end there.
    matcher = SequenceMatcher(None, said, then, autojunk=False)
    return matcher.quick_ratio() >= ALIKE and (
        max(len(said), len(then)) > 4000 or matcher.ratio() >= ALIKE
    )


def _gap(
    base: Sequence[Node], other: Sequence[Node], at: int, to: int, found: dict[int, int]
) -> None:
    """Pair what changed between two parts that did not."""
    if len(base) == len(other) and all(
        _family(one) == _family(two) for one, two in zip(base, other, strict=True)
    ):
        found.update({at + step: to + step for step in range(len(base))})
        return
    start = 0
    for step, one in enumerate(base):
        for ahead in range(start, len(other)):
            if _alike(one, other[ahead]):
                found[at + step] = to + ahead
                start = ahead + 1
                break


def align(base: Sequence[Node], other: Sequence[Node]) -> dict[int, int]:
    """Map positions in *base* to positions in *other*, in order.

    Equal parts first, then what lies between two equal parts: one for one
    when there are as many, by likeness when there are not. A position that is
    missing was taken out; one of *other* that nothing points at was added.
    """
    matcher = SequenceMatcher(
        None, [key(one) for one in base], [key(one) for one in other], autojunk=False
    )
    found: dict[int, int] = {}
    before, then = 0, 0
    for block in matcher.get_matching_blocks():
        _gap(base[before : block.a], other[then : block.b], before, then, found)
        found.update({block.a + step: block.b + step for step in range(block.size)})
        before, then = block.a + block.size, block.b + block.size
    return found
