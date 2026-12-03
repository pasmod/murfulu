"""Versions of the Behnevis book, compared rule by rule, paragraph and cell.

Since 2026-12-02 the linguist's Behnevis rules come as a whole book,
«Behnevisié Fārsi»: the grammar's terms (chapter 1), declension and
conjugation (chapters 2 and 3), and the Behnevis script (chapter 4) — a letter
table and the numbered **writing rules** (24 in the version of 2026-12-03),
each a paragraph followed by its example lines. Nine tables hold the
alphabet and the paradigms.

:func:`read_book` splits a version into those parts; :func:`compare_books`
compares two:

* the writing rules **by number**, as the word-formation rules are (the same
  agreement of 2026-12-03 fixes these numbers); a rule's text and examples are
  compared line by line. A version that renumbers its rules is compared **by
  content** instead (``by_content``): each rule is paired with the one that
  says the same, and a paragraph of the text that became a numbered rule is
  shown as such;
* the rest of the text **paragraph by paragraph**, each change placed under
  the chapter heading it falls in;
* the tables **cell by cell**, by their place in the document.

Nothing is interpreted. What each writing rule feeds in this project is
recorded in ``rules/behnevis_areas.yaml``.
"""

from __future__ import annotations

import difflib
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

from murfulu.rules.document.read import norm

#: A numbered paragraph: «۱۶- پسوندِ …», «2- دگرش نام …».
_NUMBERED = re.compile(r"^\s*([0-9۰-۹]+)\s*-\s*")

#: The paragraph that opens the writing rules in chapter 4.
_RULES_HEADING = re.compile(r"^دستورها[یﻱ]?ِ?\s*نوشتن")

_TO_WESTERN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")


@dataclass(frozen=True)
class WritingRule:
    """One numbered writing rule: its first paragraph and the lines under it."""

    number: str
    text: str
    #: The example lines and any further paragraphs, up to the next rule.
    lines: tuple[str, ...] = ()

    def body(self) -> tuple[str, ...]:
        """Every line of the rule, spacing made uniform."""
        return tuple(norm(line) for line in (self.text, *self.lines))


@dataclass
class Book:
    """One version of the Behnevis book, in the parts it is compared by."""

    name: str
    sha256: str
    #: Every paragraph before the writing rules: (chapter heading, text).
    prose: list[tuple[str, str]]
    rules: list[WritingRule]
    #: Every table, as rows of cell texts.
    tables: list[list[list[str]]]


def split_book(
    paragraphs: list[str],
) -> tuple[list[tuple[str, str]], list[WritingRule]]:
    """The prose with its chapter headings, and the numbered writing rules.

    The rules start after the paragraph «دستورهایِ نوشتن …»; a numbered
    paragraph before it is a chapter heading. A book without that paragraph
    is an error, not a book without rules.
    """
    starts = [i for i, text in enumerate(paragraphs) if _RULES_HEADING.match(text)]
    if len(starts) != 1:
        raise ValueError(f"the heading of the writing rules found {len(starts)} times")
    prose: list[tuple[str, str]] = []
    chapter = ""
    for text in paragraphs[: starts[0] + 1]:
        if _NUMBERED.match(text):
            chapter = text
        prose.append((chapter, text))
    rules: list[WritingRule] = []
    for text in paragraphs[starts[0] + 1 :]:
        numbered = _NUMBERED.match(text)
        if numbered:
            number = numbered.group(1).translate(_TO_WESTERN)
            # A number written twice: the second rule is told apart as «3b».
            taken = {rule.number for rule in rules}
            for letter in "bcdefgh":
                if number not in taken:
                    break
                number = numbered.group(1).translate(_TO_WESTERN) + letter
            rules.append(WritingRule(number, text[numbered.end() :].strip()))
        elif rules:
            last = rules[-1]
            rules[-1] = WritingRule(last.number, last.text, (*last.lines, text))
        else:
            raise ValueError(f"text before the first writing rule: {text[:40]!r}")
    return prose, rules


def read_book(path: Path) -> Book:
    """One version, read from its .docx."""
    import docx  # only needed when a .docx is read

    document = docx.Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    prose, rules = split_book(paragraphs)
    tables = [
        [[cell.text.strip() for cell in row.cells] for row in table.rows]
        for table in document.tables
    ]
    return Book(
        name=path.name,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        prose=prose,
        rules=rules,
        tables=tables,
    )


# -- comparing two versions ---------------------------------------------------


@dataclass(frozen=True)
class RuleChange:
    """What happened to one writing rule: changed, new or dropped."""

    kind: str
    number: str
    old: WritingRule | None = None
    new: WritingRule | None = None
    #: Compared by content: the number the rule had in the older version.
    old_number: str | None = None
    #: Kind ``from_text``: the chapter whose paragraph became this rule.
    chapter: str | None = None

    def removed(self) -> list[str]:
        """Lines the older version has and the newer does not."""
        old = self.old.body() if self.old else ()
        new = set(self.new.body() if self.new else ())
        return [line for line in old if line not in new]

    def added(self) -> list[str]:
        """Lines the newer version has and the older does not."""
        old = set(self.old.body() if self.old else ())
        return [
            line for line in (self.new.body() if self.new else ()) if line not in old
        ]


@dataclass(frozen=True)
class ProseChange:
    """Paragraphs of the text that were replaced, added or removed."""

    chapter: str
    removed: tuple[str, ...]
    added: tuple[str, ...]


@dataclass(frozen=True)
class CellChange:
    """One cell of one table: (table, row, column), before and after."""

    table: int
    row: int
    column: int
    old: str
    new: str


@dataclass
class BookDiff:
    """Everything that differs between two versions of the book."""

    rules: list[RuleChange] = field(default_factory=list)
    unchanged_rules: int = 0
    prose: list[ProseChange] = field(default_factory=list)
    cells: list[CellChange] = field(default_factory=list)
    #: Tables whose shape changed: (table, old rows×columns, new rows×columns).
    reshaped: list[tuple[int, str, str]] = field(default_factory=list)
    #: Numbers a version writes more than once, and the rules' openings.
    duplicates: list[str] = field(default_factory=list)
    twice: dict[str, list[str]] = field(default_factory=dict)
    #: A line one rule lost and another rule now holds: line → that rule.
    moved: dict[str, str] = field(default_factory=dict)
    #: Compared by content: (old number, new number) of every rule that says
    #: the same under another number.
    renumbered: list[tuple[str, str]] = field(default_factory=list)
    by_content: bool = False

    def of(self, kind: str) -> list[RuleChange]:
        """The writing-rule changes of one kind, in number order."""
        return [c for c in self.rules if c.kind == kind]

    def shifts(self) -> list[tuple[str, str, str, str]]:
        """Runs of renumbered rules: (old first, old last, new first, new last)."""
        runs: list[list[tuple[str, str]]] = []
        for old, new in sorted(self.renumbered, key=lambda pair: order(pair[1])):
            last = runs[-1][-1] if runs else None
            if (
                last is not None
                and old.isdigit()
                and new.isdigit()
                and last[0].isdigit()
                and last[1].isdigit()
                and int(old) == int(last[0]) + 1
                and int(new) == int(last[1]) + 1
            ):
                runs[-1].append((old, new))
            else:
                runs.append([(old, new)])
        return [(r[0][0], r[-1][0], r[0][1], r[-1][1]) for r in runs]

    @property
    def empty(self) -> bool:
        """True when the two versions say the same."""
        return not (self.rules or self.prose or self.cells or self.reshaped)


def order(number: str) -> tuple[int, str]:
    """A rule number's place: «3» before «3b» before «4»."""
    digits = re.match(r"\d+", number)
    return (int(digits.group()) if digits else 0, number)


def _alike(a: str, b: str) -> float:
    """How alike two paragraphs are, word for word."""
    return difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()


#: How alike two rules' first paragraphs must be to count as one rule changed.
_SAME_RULE = 0.6


def _by_number(diff: BookDiff, old: Book, new: Book) -> None:
    old_by = {rule.number: rule for rule in old.rules}
    new_by = {rule.number: rule for rule in new.rules}
    for number in sorted(old_by.keys() | new_by.keys(), key=order):
        before, after = old_by.get(number), new_by.get(number)
        if before and after and before.body() == after.body():
            diff.unchanged_rules += 1
        elif before and after:
            diff.rules.append(RuleChange("changed", number, before, after))
        elif after:
            diff.rules.append(RuleChange("new", number, new=after))
        else:
            diff.rules.append(RuleChange("dropped", number, old=before))


def _by_content(diff: BookDiff, old: Book, new: Book) -> None:
    """Pair each rule with the one that says the same, whatever its number."""
    left = list(old.rules)
    paired: dict[str, WritingRule] = {}
    for rule in new.rules:  # the same body first
        same = next((o for o in left if o.body() == rule.body()), None)
        if same is not None:
            left.remove(same)
            paired[rule.number] = same
    for rule in new.rules:  # then the same opening paragraph, nearly
        if rule.number in paired or not left:
            continue
        best = max(left, key=lambda o: _alike(norm(o.text), norm(rule.text)))
        if _alike(norm(best.text), norm(rule.text)) >= _SAME_RULE:
            left.remove(best)
            paired[rule.number] = best
    removed = [(p.chapter, line) for p in diff.prose for line in p.removed]
    absorbed: set[str] = set()
    for rule in new.rules:
        before = paired.get(rule.number)
        if before is not None and before.body() == rule.body():
            diff.unchanged_rules += 1
        elif before is not None:
            diff.rules.append(
                RuleChange("changed", rule.number, before, rule, before.number)
            )
        else:
            source = max(
                removed, key=lambda r: _alike(r[1], norm(rule.text)), default=None
            )
            if source and _alike(source[1], norm(rule.text)) >= _SAME_RULE:
                absorbed.add(source[1])
                text = WritingRule("", source[1])
                diff.rules.append(
                    RuleChange("from_text", rule.number, text, rule, chapter=source[0])
                )
            else:
                diff.rules.append(RuleChange("new", rule.number, new=rule))
        if before is not None and before.number != rule.number:
            diff.renumbered.append((before.number, rule.number))
    for rule in left:
        diff.rules.append(RuleChange("dropped", rule.number, old=rule))
    diff.rules.sort(key=lambda c: order(c.number))
    kept = []
    for change in diff.prose:
        gone = tuple(line for line in change.removed if line not in absorbed)
        if gone or change.added:
            kept.append(ProseChange(change.chapter, gone, change.added))
    diff.prose = kept


def _rows(
    diff: BookDiff, table: int, before: list[list[str]], after: list[list[str]]
) -> None:
    """A table that gained or lost rows: each such row whole, as column 0."""
    old_rows = [tuple(norm(cell) for cell in row) for row in before]
    new_rows = [tuple(norm(cell) for cell in row) for row in after]
    matcher = difflib.SequenceMatcher(None, old_rows, new_rows, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        for i in range(i1, i2):
            diff.cells.append(CellChange(table, i + 1, 0, " | ".join(before[i]), ""))
        for j in range(j1, j2):
            diff.cells.append(CellChange(table, j + 1, 0, "", " | ".join(after[j])))


def compare_books(old: Book, new: Book, *, by_content: bool = False) -> BookDiff:
    """Writing rules by number (or content), the text by paragraph, tables by cell."""
    diff = BookDiff(by_content=by_content)
    for rule in new.rules:
        diff.twice.setdefault(re.sub(r"\D", "", rule.number), []).append(rule.text)
    diff.twice = {n: texts for n, texts in diff.twice.items() if len(texts) > 1}
    diff.duplicates = sorted(
        {
            re.sub(r"\D", "", rule.number)
            for rule in new.rules
            if not rule.number.isdigit()
        },
        key=int,
    )

    old_text = [norm(text) for _, text in old.prose]
    new_text = [norm(text) for _, text in new.prose]
    matcher = difflib.SequenceMatcher(None, old_text, new_text, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        chapter = (new.prose[j1] if j1 < len(new.prose) else old.prose[i1])[0]
        diff.prose.append(
            ProseChange(chapter, tuple(old_text[i1:i2]), tuple(new_text[j1:j2]))
        )

    if by_content:
        _by_content(diff, old, new)
    else:
        _by_number(diff, old, new)
    holder = {line: rule.number for rule in new.rules for line in rule.body()}
    for change in diff.rules:
        if change.kind == "from_text":
            continue
        for line in change.removed():
            if line in holder and holder[line] != change.number:
                diff.moved[line] = holder[line]

    for index, (before_t, after_t) in enumerate(
        zip(old.tables, new.tables, strict=False)
    ):
        shape_a = f"{len(before_t)}×{len(before_t[0]) if before_t else 0}"
        shape_b = f"{len(after_t)}×{len(after_t[0]) if after_t else 0}"
        if shape_a != shape_b:
            diff.reshaped.append((index + 1, shape_a, shape_b))
            if shape_a.split("×")[1] == shape_b.split("×")[1]:
                _rows(diff, index + 1, before_t, after_t)
            continue
        for r, (row_a, row_b) in enumerate(zip(before_t, after_t, strict=True)):
            for c, (a, b) in enumerate(zip(row_a, row_b, strict=True)):
                if norm(a) != norm(b):
                    diff.cells.append(CellChange(index + 1, r + 1, c + 1, a, b))
    for index in range(len(old.tables), len(new.tables)):
        diff.reshaped.append((index + 1, "–", f"{len(new.tables[index])} rows"))
    for index in range(len(new.tables), len(old.tables)):
        diff.reshaped.append((index + 1, f"{len(old.tables[index])} rows", "–"))
    return diff
