"""Turn the raw transcriptions into the YAML rule pack.

Reads ``rules/source_rows.json``, ``rules/rule_ids.json`` and the two authored
tables (``affix_spellings.yaml``, ``semantic_tags.yaml``) and writes
``verb_stems.yaml``, ``nominals.yaml`` and ``glides.yaml``.

**Since 2026-11-19 the affix rules come from the linguist's corrected
document**, ``rules/affix_source_rows.json``, through the row map
``rules/affix_rows.yaml``: a rule given a row there is built from that row,
and its August row is kept beside it as ``former_source``. An August rule no
row carries is built from its August row as before and retired with the
map's reason. The glides still come from the August grammar, which is the
only document that has them.

**Nothing is invented.** Where a source cell cannot be resolved — an unknown
word class, an affix with no Persian spelling, an example that does not parse —
the rule is written out with ``needs_expert_check: true`` and a note saying
exactly what could not be read. Fields that would have to be guessed are left
null.

    python tools/build_rule_pack.py [-d rules]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

from murfulu.rules.document.merge import dropped_reason
from murfulu.rules.document.persian import fa_digits
from murfulu.rules.source_text import TYPE_FA, clean, parse_input, word_classes

KIND_FA = {"suffix": "پسوند", "prefix": "پیشوند", "infix": "میانوند"}

# A bracket may run over a line break: rule 151 of 2026-12-02 lists six
# tags across two lines.
_BRACKETS = re.compile(r"\(.*?\)", re.S)
_SPLIT = re.compile(r"[\n/,]+")

#: One worked derivation: "row + eš = Raveš". A cell may hold several.
_WORKED = re.compile(r"\S+\s*\+\s*\S+\s*=\s*\S+")


def _affix_variants(cell: str) -> list[str]:
    """The affixes a row lists. Row 13 names four in one cell."""
    without_tags = _BRACKETS.sub("", cell)
    return [part.strip() for part in _SPLIT.split(without_tags) if part.strip()]


def _tags(cell: str) -> list[str]:
    found: list[str] = []
    for bracket in _BRACKETS.findall(cell):
        for part in bracket.strip("()").split(","):
            if part.strip():
                found.append(part.strip())
    return found


#: A chunk that is a sentence rather than a list of words: the corrected rules
#: of 2026-11-19 illustrate the enclitic -i with quotations ("Ey kāški
#: nadādandi be man…", "če Goli!"). Kept verbatim, never split into "words".
_SENTENCE = re.compile(r"[.!?…]")


def _example_parts(cell: str) -> tuple[list[str], list[str]]:
    """The example words a row gives, and any sentences it quotes.

    Words are kept exactly as written, typos included — a wrong example is a
    fact about the source and PLAN task 1.5 turns each one into a test, which
    is where a mistranscription should surface. Only separators are removed:
    "/", spaces and commas, which the 2026-11-19 document also writes with no
    space after them ("āmuzgār,āmorzgār"); and a gloss in brackets after a
    word ("ākandan (kandan)"), which names the base rather than an example.
    """
    examples: list[str] = []
    sentences: list[str] = []
    # A line break separates examples as "/" does; a quotation starts on a
    # line of its own.
    for chunk in re.split(r"[/\n]", cell):
        stripped = clean(chunk).strip(" ,،")
        if not stripped:
            continue
        # A worked derivation — "dānā + i = Dānāyi" — is one example even
        # though it contains spaces. Splitting on space would turn it into
        # three, and "+" and "=" would each become an "example".
        if "=" in stripped or "+" in stripped:
            # A cell can hold several: "row + am = ravam  šow + am = šavam".
            worked = _WORKED.findall(stripped)
            examples.extend(worked or [stripped])
        elif _SENTENCE.search(stripped):
            sentences.append(stripped)
        else:
            for word in re.split(r"[\s,،]+", _BRACKETS.sub(" ", stripped)):
                if word and word not in examples:
                    examples.append(word)
    return examples, sentences


def _examples(cell: str) -> list[str]:
    """The example words a row gives — see :func:`_example_parts`."""
    return _example_parts(cell)[0]


#: What the source writes in the affix column when a whole word fills the slot
#: rather than an affix being added.
SLOT_FA = {"Nām-": "نام", "Čonvāže-": "چون‌واژه"}

#: The letters that join the two halves of a compound, in Persian script.
#: Zadoxord is زدوخورد, Kešākeš is کشاکش, Budonabud is بودونبود.
# The Persian for each joiner a compounding pattern can name. **`na` is نا and
# not ن**: it is the negation, and V-021's pattern `{a} + o + na + {b}` built
# `{a}ون{b}` — the negation dropped — until it was corrected in the generated
# file on 2026-08-14 and not here, so the next rebuild undid it.
JOINER_FA = {"o": "و", "ā": "ا", "va": "و", "na": "نا"}


def _label_fa(input_types: list[str], affix: str, kind: str) -> str | None:
    """Build the rule's Persian label, the shape RULE_PACK.md shows."""
    if not input_types:
        return None
    names = " / ".join(TYPE_FA[t] for t in input_types)
    if kind == "none":
        return names
    if kind == "template":
        return " + ".join(TYPE_FA[t] for t in input_types)
    if kind == "slot":
        return f"{SLOT_FA.get(affix, affix)} + {names}"
    return f"{affix} + {names}" if kind == "prefix" else f"{names} + {affix}"


def _explanation_fa(
    input_types: list[str],
    output_types: list[str],
    affix: str,
    kind: str,
    sides: list[str] | None = None,
) -> str | None:
    """Composed from the grammar's own Persian names, not written freehand.

    ``sides`` are a template's slots in order. **A template is named by its
    sides, not by its classes**: the classes are kept once each, so rule 226,
    a nām joined to a nām, read «از پیوندِ نام نام ساخته می‌شود» on the rules
    screen, the «و» and one side lost (found live 2026-12-05, OPEN_QUESTIONS
    S61). The comma keeps the last side apart from what comes out when the
    two are the same word: «از پیوندِ نام و نام، نام ساخته می‌شود».
    """
    if not input_types or not output_types:
        return None
    source = " یا ".join(TYPE_FA[t] for t in input_types)
    result = " یا ".join(TYPE_FA[t] for t in output_types)
    if kind in KIND_FA:
        return f"از {source} با {KIND_FA[kind]} {affix} {result} ساخته می‌شود"
    if kind == "none":
        # The base itself is the new word: Parhiz, Sāxt, Darxāst.
        return f"خودِ {source} {result} است"
    if kind == "template":
        joined = " و ".join(TYPE_FA[t] for t in (sides or input_types))
        return f"از پیوندِ {joined}، {result} ساخته می‌شود"
    if kind == "slot":
        return f"از {SLOT_FA.get(affix, affix)} و {source} {result} ساخته می‌شود"
    return None


def _build_rule(
    entry: dict[str, Any],
    row: dict[str, Any],
    affixes: dict[str, dict[str, Any]],
    known_tags: set[str],
) -> dict[str, Any]:
    problems: list[str] = []
    affix_cell = row["affix"] or ""
    variants = _affix_variants(affix_cell)
    primary = variants[0] if variants else "‒"

    spelling = affixes.get(primary)
    # Where a ruling corrected the source's spelling, the pack carries the
    # corrected form and keeps the source form beside it.
    corrected = spelling.get("corrected_latin") if spelling else None
    if spelling is None:
        problems.append(f"no Persian spelling recorded for the affix {primary!r}")
    elif spelling.get("needs_expert_check"):
        problems.append(f"affix {primary!r}: {clean(spelling['note'])}")

    parsed = parse_input(row["attaches_to"] or "")
    input_types = parsed.types
    output_types, bad_output = word_classes(row["produces"] or "")
    if not input_types and not parsed.unresolved:
        problems.append("the source names no base for this row")
    if parsed.unresolved:
        problems.append(f"could not read part of the input: {parsed.unresolved}")
    if bad_output:
        problems.append(f"could not read the output type(s): {bad_output}")

    tags = _tags(affix_cell)
    for tag in tags:
        if tag not in known_tags:
            problems.append(f"semantic tag {tag!r} is not in semantic_tags.yaml")

    kind = (
        "template"
        if parsed.is_template
        else (spelling["kind"] if spelling else "unknown")
    )

    rule: dict[str, Any] = {
        "id": entry["id"],
        "source": {
            **(
                {"document": entry["source"]["document"]}
                if entry["source"].get("document")
                else {}
            ),
            "table": entry["source"]["table"],
            "row": entry["source"]["row"],
        },
        "kind": kind,
        "affix": corrected or primary,
        "affix_source": primary,
        "affix_fa": spelling["fa"] if spelling else None,
        "affix_variants": variants[1:],
        "input": {
            "types": input_types,
            "condition_text": clean(row["attaches_to"] or "") or None,
        },
        "output": {"types": output_types},
        "semantic_tags": tags,
        # "mostly with -t and -d" is a tendency, not a rule that always
        # applies. Read from the source text, never assumed.
        "strength": "typical" if parsed.tendency else None,
        "examples": _examples(row["examples"] or ""),
        **(
            {"example_sentences": sentences}
            if (sentences := _example_parts(row["examples"] or "")[1])
            else {}
        ),
        "label_fa": _label_fa(input_types, corrected or primary, kind),
        "explanation_fa": _explanation_fa(
            input_types,
            output_types,
            corrected or primary,
            kind,
            [slot.type for slot in parsed.slots],
        ),
        "active": True,
    }
    if parsed.tendency:
        rule["input"]["tendency_text"] = parsed.tendency
    if parsed.is_template:
        rule["pattern"] = parsed.pattern
        # The Persian shape of the same pattern, so a compound can be built in
        # both scripts at once, exactly as an affix carries affix_fa.
        rule["pattern_fa"] = "".join(
            part if part.startswith("{") else JOINER_FA.get(part, part)
            for part in (parsed.pattern or "").split(" + ")
        )
        rule["slots"] = [
            {
                "name": slot.name,
                "type": slot.type,
                **({"constraint": slot.constraint} if slot.constraint else {}),
                **({"negated": True} if slot.negated else {}),
            }
            for slot in parsed.slots
        ]
    if entry["source"]["row"] is None:
        rule["source"]["follows_row"] = entry["source"].get("follows_row")
    if problems:
        rule["needs_expert_check"] = True
        rule["notes"] = problems
    return rule


def _decide(rule: dict[str, Any], rulings: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Apply a ruling about one rule: retire it, or correct how it attaches.

    **This exists because the pack is generated and three rulings were not.**
    N-090 (the ezāfe) and N-099 (the indefinite enclitic) were retired by
    editing ``nominals.yaml`` directly, and V-021's Persian pattern was fixed
    the same way. Re-running this tool silently put all three back — measured
    2026-08-15, by running it. A ruling is a human decision about a source row,
    which is exactly what ``decisions.yaml`` is for, and glides already went
    through it. Nothing here deletes a rule: the id and the transcription stay.

    ``kind`` is corrected **per rule and not per affix**, because one spelling
    can be two affixes. The source writes ``-andar`` twice: V-052 is
    *-andar (darun)*, the preposition اندر, whose example *andarāmadan* puts it
    in front; N-038 is *-andar (nātani)*, the step-kin ending, whose example
    *Mādarandar* puts it on the end. Correcting the affix table would have
    moved both.
    """
    decision = rulings.get(rule["id"])
    if decision is None:
        return rule
    if decision.get("active") is False:
        return {
            **rule,
            "active": False,
            "retired_reason": clean(decision["reason"]),
            # The same reason in Persian. The rules screen is the canonical
            # published reference and it is Persian throughout, so a retirement
            # that can only say *why* in English tells a reader **that** the
            # rule no longer applies and not why — which for N-090 is the whole
            # of the interesting part. See S14. The interface may not invent
            # this: it is authored beside the ruling, here.
            "retired_reason_fa": clean(decision.get("reason_fa") or ""),
        }

    kind = decision.get("kind") or rule["kind"]
    affix = decision.get("affix") or rule["affix"]
    inputs = decision.get("input_types") or rule["input"]["types"]
    # The Persian spelling, per rule for the same reason as ``kind``: be- is
    # به before a noun (bexrad, بخرد aside) and ب on a verb (bexordan, بخوردن).
    affix_fa = decision.get("affix_fa") or rule["affix_fa"]
    if (kind, affix, inputs, affix_fa) == (
        rule["kind"],
        rule["affix"],
        rule["input"]["types"],
        rule["affix_fa"],
    ):
        return rule
    return {
        **rule,
        "kind": kind,
        "affix": affix,
        "affix_fa": affix_fa,
        "input": {**rule["input"], "types": inputs},
        "label_fa": _label_fa(inputs, affix, kind),
        "explanation_fa": _explanation_fa(
            inputs,
            rule["output"]["types"],
            affix,
            kind,
            [slot["type"] for slot in rule.get("slots", [])],
        ),
        "corrected_by": clean(decision["reason"]),
    }


def _affix_rows(
    directory: Path,
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, list[str]]]:
    """The document rows by the id they build, the retirements, and repeats.

    Rows the linguist added by a ruling (the map's ``ruled``) are among them,
    under the table ``ruled``.

    Empty where the document has not been imported, so the August build still
    runs on its own.
    """
    dump_path = directory / "affix_source_rows.json"
    map_path = directory / "affix_rows.yaml"
    if not (dump_path.exists() and map_path.exists()):
        return {}, {}, {}
    dump = json.loads(dump_path.read_text(encoding="utf-8"))
    row_map = yaml.safe_load(map_path.read_text(encoding="utf-8"))
    by_id: dict[str, dict[str, Any]] = {}
    repeats: dict[str, list[str]] = {}
    for table, entries in row_map["rows"].items():
        records = {
            (r["row"], r["docx_row_position"]): r
            for r in dump["tables"][table]
            if not r["blank"]
        }
        for entry in entries:
            if "same_as" in entry:
                # Shown by the number his latest document writes the repeat
                # under, like every other number (fixed 132 is 135 in v4).
                written = [
                    r.get("written_as")
                    for (number, _), r in records.items()
                    if number == entry["row"]
                ]
                repeats.setdefault(f"{table}:{entry['same_as']}", []).append(
                    (written[0] if written else None) or entry["row"]
                )
                continue
            found = [
                record
                for (number, position), record in records.items()
                if number == entry["row"]
                and entry.get("position", position) == position
            ]
            by_id[entry["id"]] = {
                "table": table,
                "record": found[0],
                "change": entry.get("change"),
                "dropped": entry.get("dropped"),
                "shown_as": entry.get("shown_as"),
                "cells_from_ruling": entry.get("cells_from_ruling", False),
                "dropped_reason": entry.get("dropped_reason"),
            }
    # A row the linguist added by a ruling is built like a table row, from
    # the cells the map writes for it (rule 226, L28). Once a later version
    # writes it in its table and the map gives that row the ruled id, the
    # document's row is built instead, and the ruling stays attached.
    for ruled in row_map.get("ruled") or []:
        ruled_by = {
            "question": ruled["question"],
            "choice": ruled["choice"],
            "on": ruled["document"],
            "ruling_fa": ruled["ruling_fa"],
        }
        if ruled["id"] in by_id:
            by_id[ruled["id"]]["ruled_by"] = ruled_by
            if by_id[ruled["id"]].get("cells_from_ruling"):
                # The table row's cells say the rule in words the builder
                # does not read (row 68 of «نسخه ۲»: the affix «Nām»); the
                # ruling's cells say the same. The row's number, its place
                # and its document stay the table's.
                row = by_id[ruled["id"]]["record"]
                by_id[ruled["id"]]["record"] = {**row, **ruled["record"]}
            continue
        by_id[ruled["id"]] = {
            "table": "ruled",
            "record": {
                **ruled["record"],
                "row": ruled["number"],
                "document": ruled["document"],
                "blank": False,
            },
            "ruled_by": ruled_by,
        }
    retired = {r["id"]: r for r in row_map.get("retired") or []}
    return by_id, retired, repeats


def _build_current(
    entry: dict[str, Any],
    current: dict[str, Any],
    repeats: dict[str, list[str]],
    affixes: dict[str, dict[str, Any]],
    known_tags: set[str],
) -> dict[str, Any]:
    """One rule from its row in the rules document of 2026-11-19 or a later version."""
    record = current["record"]
    issued = {
        "id": entry["id"],
        "source": {
            "document": record.get("document", AFFIX_DOCUMENT),
            "table": current["table"],
            "row": record["row"],
        },
    }
    rule = _build_rule(issued, record, affixes, known_tags)
    # The number the linguist's latest document gives the rule, which is the
    # one every screen shows him (DECISIONS 2026-12-05): the fixed number
    # stays the row's key, and the document's number, where it differs, is
    # recorded beside it on import as `written_as`. `shown_as` in the row map
    # settles the one number a document writes twice.
    if record.get("written_as"):
        rule["source"]["written_as"] = record["written_as"]
    rule["source"]["number"] = (
        current.get("shown_as") or record.get("written_as") or record["row"]
    )
    also = repeats.get(f"{current['table']}:{record['row']}")
    if also:
        rule["source"]["also_rows"] = also
    if not entry["source"].get("document"):
        # Where the id was issued: its August row. Kept so the reference a
        # stored derivation or an old message makes still leads somewhere.
        rule["former_source"] = {
            "table": entry["source"]["table"],
            "row": entry["source"]["row"],
            **(
                {"follows_row": entry["source"]["follows_row"]}
                if entry["source"].get("follows_row")
                else {}
            ),
        }
    if current.get("change"):
        rule["change_2026_11_19"] = current["change"]
    if current.get("ruled_by"):
        rule["ruled_by"] = current["ruled_by"]
    if current.get("dropped"):
        rule = _retire(
            rule,
            current.get("dropped_reason")
            or dropped_reason(
                record.get("written_as") or record["row"], current["dropped"]
            ),
        )
    return rule


def _retire(rule: dict[str, Any], reason: dict[str, Any]) -> dict[str, Any]:
    return {
        **rule,
        "active": False,
        "retired_reason": clean(reason["reason"]),
        "retired_reason_fa": clean(reason.get("reason_fa") or ""),
    }


#: The version every generated rule file carries.
PACK_VERSION = "0.4.0"

#: The ``document`` a 2026-11-19 row's source carries.
AFFIX_DOCUMENT = "2026-11-19"


def build(directory: Path) -> dict[str, list[dict[str, Any]]]:
    """Build every rule file's contents."""
    source = json.loads((directory / "source_rows.json").read_text(encoding="utf-8"))
    register = json.loads((directory / "rule_ids.json").read_text(encoding="utf-8"))
    affix_doc = yaml.safe_load(
        (directory / "affix_spellings.yaml").read_text(encoding="utf-8")
    )
    tag_doc = yaml.safe_load(
        (directory / "semantic_tags.yaml").read_text(encoding="utf-8")
    )

    affixes = {a["latin"]: a for a in affix_doc["affixes"]}
    known_tags = {label for tag in tag_doc["tags"] for label in tag["label_source"]}

    decisions_path = directory / "decisions.yaml"
    decisions = (
        yaml.safe_load(decisions_path.read_text(encoding="utf-8"))
        if decisions_path.exists()
        else {}
    )
    rulings = {d["id"]: d for d in (decisions.get("rules") or [])}
    current, retired, repeats = _affix_rows(directory)

    built: dict[str, list[dict[str, Any]]] = {}
    for table in ("verb_stems", "nominals"):
        by_position = {
            r["docx_row_position"]: r for r in source["tables"][table] if not r["blank"]
        }
        rules = []
        for entry in register["families"][table]:
            if "reason" in entry:
                continue
            if entry["id"] in current:
                rule = _build_current(
                    entry, current[entry["id"]], repeats, affixes, known_tags
                )
            else:
                rule = _build_rule(
                    entry, by_position[entry["docx_row_position"]], affixes, known_tags
                )
                if entry["id"] in retired:
                    rule = _retire(rule, retired[entry["id"]])
            rules.append(_decide(rule, rulings))
        built[table] = sorted(rules, key=lambda r: r["id"])

    _fill_numbers(built["verb_stems"] + built["nominals"])
    built["glides"] = _build_glides(source, register, decisions.get("glides") or [])
    built["stem_forms"] = list(decisions.get("stem_finals") or [])

    stem_path = directory / "stem_source_rows.json"
    if stem_path.exists():
        resolutions_path = directory / "stem_exception_resolutions.yaml"
        resolutions = (
            yaml.safe_load(resolutions_path.read_text(encoding="utf-8"))["resolutions"]
            if resolutions_path.exists()
            else []
        )
        built["stem_rules"] = _build_stem_rules(
            json.loads(stem_path.read_text(encoding="utf-8")),
            register,
            {r["infinitive_fa"]: r for r in resolutions},
        )
    return built


#: ``{{rule:V-024}}`` in an authored Persian text: the number the linguist
#: writes for that rule in his latest document, in Persian digits.
_NUMBER_TOKEN = re.compile(r"\{\{rule:([VN]-\d{3})\}\}")


def _fill_numbers(rules: list[dict[str, Any]]) -> None:
    """Put the linguist's current numbers into the Persian texts we author.

    A retirement reason that names another rule ("merged into row 116") goes
    stale with every version he sends, and an id like V-024 means nothing to
    him. Authored texts write ``{{rule:V-024}}`` instead, and this fills in
    the number his latest document gives that rule (119 in version 4).
    """
    numbers = {
        rule["id"]: rule["source"].get("number")
        for rule in rules
        if rule.get("source", {}).get("number")
    }

    def fill(match: re.Match[str]) -> str:
        rule_id = match.group(1)
        if rule_id not in numbers:
            raise SystemExit(
                f"{{{{rule:{rule_id}}}}} names a rule with no number in the "
                f"linguist's document"
            )
        return fa_digits(str(numbers[rule_id]))

    for rule in rules:
        for key, value in rule.items():
            if key.endswith("_fa") and isinstance(value, str):
                rule[key] = _NUMBER_TOKEN.sub(fill, value)


def _resolve(
    entry: dict[str, Any], resolution: dict[str, Any] | None
) -> dict[str, Any]:
    """Apply a settled second reading, keeping the source text visible."""
    if resolution is None or not resolution.get("settled"):
        return entry
    # Settled by a second reading of the same document. The flag comes off, but
    # read_by and resolution_note record that it was not read directly.
    settled = {
        k: v for k, v in entry.items() if k not in {"needs_expert_check", "note"}
    }
    return {
        **settled,
        "stems_fa": [resolution["past_stem_fa"], resolution["present_stem_fa"]],
        "stems_latin": [
            resolution["past_stem_latin"],
            resolution["present_stem_latin"],
        ],
        "source_text": resolution["source_text"],
        "read_by": resolution["read_by"],
        "resolution_note": clean(resolution["note"]),
    }


def _build_stem_rules(
    dump: dict[str, Any],
    register: dict[str, Any],
    resolutions: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """The nine rules for getting from an infinitive to its two stems."""
    texts = {r["rule"]: r["text_fa"] for r in dump["rules"]}
    subs: dict[int, list[dict[str, Any]]] = {}
    for sub in dump["sub_rules"]:
        subs.setdefault(sub["parent_rule"], []).append(
            {"part": f"{sub['parent_rule']}-{sub['part']}", "text_fa": sub["text_fa"]}
        )

    rules = []
    for entry in register["families"]["stem_rules"]:
        number = int(entry["source"]["row"])
        exceptions = [e for e in dump["exceptions"] if e["rule"] == number]
        inputs = ["nabesudkarvaze"] if number == 1 else ["karbon_yek"]
        outputs = ["karbon_yek"] if number == 1 else ["karbon_do"]
        rule: dict[str, Any] = {
            "id": entry["id"],
            "source": {"table": "stem_rules", "row": entry["source"]["row"]},
            # Not affixation: a stem rule strips or changes sounds at the end
            # of a form. It has no affix and no Persian spelling for one.
            "kind": "stem",
            "label_fa": f"{TYPE_FA[outputs[0]]} از {TYPE_FA[inputs[0]]}",
            # Rule 1 makes stem 1 from the infinitive; 2-9 make stem 2 from
            # stem 1. Read from the rule number, which the document fixes.
            "input": {"types": inputs},
            "output": {"types": outputs},
            "explanation_fa": texts[number],
            "sub_rules": subs.get(number, []),
            "exceptions": [
                _resolve(
                    {
                        "infinitive_fa": e["infinitive_fa"],
                        "stems_fa": e["stems_fa"],
                        **(
                            {"needs_expert_check": True, "note": e["note"]}
                            if e.get("needs_expert_check")
                            else {}
                        ),
                    },
                    resolutions.get(e["infinitive_fa"]),
                )
                for e in exceptions
            ],
            "active": True,
        }
        unreadable = [
            e
            for e in exceptions
            if e.get("needs_expert_check")
            and not resolutions.get(e["infinitive_fa"], {}).get("settled")
        ]
        if unreadable:
            rule["needs_expert_check"] = True
            rule["notes"] = [f"{e['infinitive_fa']}: {e['note']}" for e in unreadable]
        rules.append(rule)
    return rules


def _build_glides(
    source: dict[str, Any],
    register: dict[str, Any],
    decisions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    by_position = {
        r["docx_row_position"]: r for r in source["tables"]["glides"] if not r["blank"]
    }
    ruling = {d["id"]: d for d in decisions}

    glides = []
    for entry in register["families"]["glides"]:
        row = by_position[entry["docx_row_position"]]
        left, right, result = row["left_vowel"], row["right_vowel"], row["result"]
        decision = ruling.get(entry["id"], {})
        glides.append(
            {
                "id": entry["id"],
                "source": {"table": "glides", "row": entry["source"]["row"]},
                "left": left,
                "right": right,
                "result": result,
                "examples": _examples(row["examples"] or ""),
                "explanation_fa": (
                    f"هنگام برخورد {left} و {right} واج‌میانجی می‌آید و {result} "
                    f"ساخته می‌شود"
                ),
                "active": bool(decision.get("active", True)),
                **(
                    {
                        "retired_reason": clean(decision["reason"]),
                        "retired_reason_fa": clean(decision.get("reason_fa") or ""),
                    }
                    if decision.get("active") is False
                    else {}
                ),
            }
        )

    # An example the document filed under the wrong rule moves to the right one.
    # Done after every glide exists, so the destination is always there.
    by_id = {g["id"]: g for g in glides}
    for decision in decisions:
        destination = decision.get("move_examples_to")
        if not destination:
            continue
        moved = by_id[decision["id"]]["examples"]
        by_id[destination]["examples"] = sorted(
            {*by_id[destination]["examples"], *moved}
        )
        by_id[decision["id"]]["examples"] = []

    return sorted(glides, key=lambda g: g["id"])


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-d", "--directory", type=Path, default=Path("rules"))
    args = parser.parse_args(argv)

    built = build(args.directory)
    for table, rules in built.items():
        # 0.2.0 since 2026-11-19: the corrected rules retire 14 rules, add 55
        # and change what others do, so nothing built under 0.1.0 (a stored
        # derivation, an affix map) may pass for this pack's.
        path = args.directory / f"{table}.yaml"
        path.write_text(
            yaml.safe_dump(
                {"version": PACK_VERSION, "rules": rules},
                allow_unicode=True,
                sort_keys=False,
                width=100,
            ),
            encoding="utf-8",
        )
        flagged = sum(1 for r in rules if r.get("needs_expert_check"))
        print(f"{table}: {len(rules)} rules, {flagged} flagged → {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
