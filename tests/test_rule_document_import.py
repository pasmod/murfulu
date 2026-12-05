"""Importing a new version of the rules document: only what changed.

The import (``murfulu.rules.document.merge``) takes the new and changed rules
of a version into the stored transcription, leaves the rest byte for byte,
keeps a dropped rule on record, and gives a new rule the next id of its
family. Tested on small hand-made versions, then once end to end on the real
transcription: import, id register, rule pack.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import shutil
from pathlib import Path
from types import ModuleType

import pytest
import yaml

from murfulu.rules.document.diff import compare
from murfulu.rules.document.merge import family, merge, update_row_map
from murfulu.rules.document.read import rules_of

from .test_rule_document import BASE, ROOT, RULES, Row, _dump, _kinds, _version_4

# -- the import ---------------------------------------------------------------


def test_the_import_takes_only_the_new_and_changed_rules():
    old_rows, new_rows = _version_4()
    old, new = _dump(old_rows), _dump(new_rows, "v4.docx")
    diff = compare(rules_of(old), rules_of(new))
    imported = merge(old, new, diff, version=4, received="2026-12-02")
    tables = imported.dump["tables"]

    untouched = [tables["prefixes"][0], tables["suffixes"][1], tables["no_affix"][0]]
    originals = [old["tables"]["prefixes"][0], old["tables"]["suffixes"][1]]
    assert untouched[:2] == originals
    assert all("document" not in r for r in untouched)

    changed = tables["suffixes"][0]
    assert changed["examples"] == "zahrāgin"
    assert changed["document"] == "2026-12-02"
    assert changed["docx_row_position"] == 1  # the slot it was first written in

    dropped = tables["prefixes"][1]
    assert dropped["row"] == "2" and dropped["dropped_in"] == "2026-12-02"
    assert dropped["affix"] == "bar-"  # kept on record, not removed

    added = tables["suffixes"][-1]
    assert (added["row"], added["document"]) == ("6", "2026-12-02")
    assert imported.added == [("suffixes", "6", 3)]
    assert imported.dropped == [("prefixes", "2", 2)]

    assert imported.dump["source_sha256"] == new["source_sha256"]
    assert [v["version"] for v in imported.dump["versions"]] == [None, 4]
    assert old["tables"]["prefixes"][1].get("dropped_in") is None  # not mutated


def test_after_an_import_the_next_version_compares_against_the_merged_rows():
    old_rows, new_rows = _version_4()
    old, new = _dump(old_rows), _dump(new_rows, "v4.docx")
    merged = merge(
        old,
        new,
        compare(rules_of(old), rules_of(new)),
        version=4,
        received="2026-12-02",
    ).dump
    again = compare(rules_of(merged), rules_of(new))
    assert set(_kinds(again)) == {"unchanged"}
    assert "2" not in {r.key for r in rules_of(merged)}
    assert "2" in {r.key for r in rules_of(merged, current=False)}


def test_keep_numbers_holds_the_fixed_number_and_gives_the_next_free_one():
    new: list[Row] = [
        BASE[0],
        ("prefixes", "2", "be- (Dāštan)", "Nām", "Barnām", "bexrad"),
        ("prefixes", "3", *BASE[1][2:]),
        ("suffixes", "4", *BASE[2][2:]),
        ("suffixes", "5", *BASE[3][2:]),
        ("no_affix", "6", *BASE[4][2:]),
    ]
    old, new_dump = _dump(BASE), _dump(new)
    diff = compare(rules_of(old), rules_of(new_dump))
    imported = merge(
        old, new_dump, diff, version=4, received="2026-12-02", keep_numbers=True
    )
    tables = imported.dump["tables"]
    assert tables["prefixes"][1]["row"] == "2"
    assert tables["prefixes"][1]["affix"] == "bar-"  # rule 2 is still rule 2
    assert tables["prefixes"][1]["written_as"] == "3"
    inserted = tables["prefixes"][-1]
    assert (inserted["row"], inserted["written_as"]) == ("7", "2")
    assert inserted["affix"] == "be- (Dāštan)"


def test_one_renumbering_can_be_accepted_by_name():
    new = [r for r in BASE if r[1] != "2"] + [("prefixes", "7", *BASE[1][2:])]
    old, new_dump = _dump(BASE), _dump(new)
    diff = compare(rules_of(old), rules_of(new_dump))
    imported = merge(
        old, new_dump, diff, version=4, received="2026-12-02", accept={"2": "7"}
    )
    record = imported.dump["tables"]["prefixes"][1]
    assert (record["row"], record["renumbered_from"]) == ("7", "2")
    assert imported.renumbered == [("prefixes", "2", "7", 2)]


# -- which family a new rule's id joins ---------------------------------------


@pytest.mark.parametrize(
    ("attaches_to", "expected"),
    [
        ("Nām", "N"),
        ("Konunkārbon", "V"),
        ("Nābesudkārvāže", "V"),
        ("Nām, konunkārbon", "N"),
        ("", None),
    ],
)
def test_the_family_follows_the_base(attaches_to: str, expected: str | None):
    assert family(attaches_to) == expected


def test_the_family_rule_agrees_with_every_new_id_of_2026_11_19():
    """The 55 ids issued on 2026-11-19 were judged by hand; the rule must agree.

    So must V-099, issued for version 4's one new rule: 55 checked, row 99
    (which names no base) left out.
    """
    dump = json.loads((RULES / "affix_source_rows.json").read_text(encoding="utf-8"))
    row_map = yaml.safe_load((RULES / "affix_rows.yaml").read_text(encoding="utf-8"))
    checked = 0
    for table, entries in row_map["rows"].items():
        records = [r for r in dump["tables"][table] if not r["blank"]]
        for entry in entries:
            if not entry.get("new"):
                continue
            [record] = [
                r
                for r in records
                if r["row"] == entry["row"]
                and entry.get("position", r["docx_row_position"])
                == r["docx_row_position"]
            ]
            guess = family(record["attaches_to"])
            if guess is None:  # row 99 names no base; a person decided
                continue
            assert guess == entry["id"][0], entry
            checked += 1
    assert checked == 55


# -- end to end on the real rules ---------------------------------------------


def _tool(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_an_import_runs_through_the_id_register_and_the_rule_pack(tmp_path: Path):
    """A made-up version 5 of the real document, imported all the way.

    One rule changed, two added, two dropped: one with an August id, one with
    an id issued on 2026-11-19. Version 4 is already in, so the new rows are
    231 and 232 and the next ids N-146 and V-100: N-145 is his rule 226,
    issued by a ruling on 2026-12-05 (L28), before this version.
    """
    rules = tmp_path / "rules"
    shutil.copytree(RULES, rules)
    stored = json.loads((rules / "affix_source_rows.json").read_text(encoding="utf-8"))

    new = copy.deepcopy(stored)
    new["source_document"], new["source_sha256"] = "v5.docx", "5" * 64
    prefixes, suffixes = new["tables"]["prefixes"], new["tables"]["suffixes"]
    row_18 = next(r for r in prefixes if r["row"] == "18")
    row_18["examples"] += ", sarāqāz"
    new["tables"]["prefixes"] = [r for r in prefixes if r["row"] not in ("2", "8")]
    for number, affix, base in (("231", "pād-", "Nām"), ("232", "-eš", "Konunkārbon")):
        table = new["tables"]["prefixes" if affix.endswith("-") else "suffixes"]
        table.append(
            {
                "examples": "x",
                "produces": "Nām",
                "attaches_to": base,
                "affix": affix,
                "row": number,
                "docx_row_position": len(table) + 1,
                "blank": False,
            }
        )
    assert suffixes is new["tables"]["suffixes"]

    diff = compare(rules_of(stored), rules_of(new))
    assert diff.counts() == {"unchanged": 221, "changed": 1, "new": 2, "dropped": 2}
    imported = merge(stored, new, diff, version=5, received="2026-12-09")
    register = json.loads((rules / "rule_ids.json").read_text(encoding="utf-8"))
    text, given = update_row_map(
        (rules / "affix_rows.yaml").read_text(encoding="utf-8"),
        imported,
        received="2026-12-09",
        issued=[e["id"] for es in register["families"].values() for e in es],
    )
    assert given == [("231", "N-146"), ("232", "V-100")]
    (rules / "affix_source_rows.json").write_text(
        json.dumps(imported.dump, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (rules / "affix_rows.yaml").write_text(text, encoding="utf-8")

    assign = _tool("assign_rule_ids")
    fresh = assign.build_register(
        json.loads((rules / "source_rows.json").read_text(encoding="utf-8")),
        json.loads((rules / "stem_source_rows.json").read_text(encoding="utf-8")),
        imported.dump,
        yaml.safe_load(text),
    )
    assign._check_ids_did_not_move(register, fresh)  # no id changes meaning
    ids = {e["id"]: e for es in fresh["families"].values() for e in es}
    assert ids["N-145"]["source"]["table"] == "ruled"
    assert ids["N-146"]["source"] == {
        "document": "2026-12-09",
        "table": "prefixes",
        "row": "231",
    }
    assert ids["V-100"]["source"]["row"] == "232"
    assert ids["N-003"]["retired_on"] == "2026-12-09"  # August id, row 2
    assert ids["N-003"]["current_source"]["row"] == "2"  # its last row, kept
    assert ids["N-106"]["retired_on"] == "2026-12-09"  # issued 2026-11-19, row 8
    assert ids["N-027"]["current_source"]["document"] == "2026-12-09"  # row 18

    (rules / "rule_ids.json").write_text(
        json.dumps(fresh, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    built = _tool("build_rule_pack").build(rules)
    pack = {r["id"]: r for r in built["nominals"] + built["verb_stems"]}
    assert pack["N-003"]["active"] is False
    assert "2026-12-09" in pack["N-003"]["retired_reason"]
    assert pack["N-106"]["active"] is False
    assert "sarāqāz" in pack["N-027"]["examples"]
    assert pack["N-027"]["source"]["document"] == "2026-12-09"
    assert pack["N-146"]["active"] is True
    assert pack["N-146"]["source"] == {
        "document": "2026-12-09",
        "table": "prefixes",
        "row": "231",
        "number": "231",
    }
    assert pack["V-100"]["active"] is True


def test_a_version_that_writes_rule_226_continues_its_ruled_id(tmp_path: Path):
    """His rule 226 came by a ruling (L28), not in a table: N-145.

    A made-up version 5 writes it in its table. The import offers the next id,
    and the map is edited by hand, as docs/RULE_PACK.md says, so that row
    continues N-145. No id changes meaning, the ruled entry stays where the id
    was issued, and the pack builds the document's row with the ruling on it.
    """
    rules = tmp_path / "rules"
    shutil.copytree(RULES, rules)
    stored = json.loads((rules / "affix_source_rows.json").read_text(encoding="utf-8"))

    new = copy.deepcopy(stored)
    new["source_document"], new["source_sha256"] = "v5.docx", "5" * 64
    table = new["tables"]["no_affix"]
    table.append(
        {
            "examples": "Ketābxāne, Golāb, Ruznāme, Šabnam",
            "produces": "Nām",
            "attaches_to": "Nām + Nām",
            "affix": "‒",
            "row": "231",
            "docx_row_position": len(table) + 1,
            "blank": False,
        }
    )
    diff = compare(rules_of(stored), rules_of(new))
    assert diff.counts()["new"] == 1
    imported = merge(stored, new, diff, version=5, received="2026-12-09")
    register = json.loads((rules / "rule_ids.json").read_text(encoding="utf-8"))
    text, given = update_row_map(
        (rules / "affix_rows.yaml").read_text(encoding="utf-8"),
        imported,
        received="2026-12-09",
        issued=[e["id"] for es in register["families"].values() for e in es],
    )
    assert given == [("231", "N-146")]
    [line] = [one for one in text.splitlines() if "id: N-146" in one]
    text = text.replace(line, line.split("{")[0] + '{row: "231", id: N-145}')

    assign = _tool("assign_rule_ids")
    fresh = assign.build_register(
        json.loads((rules / "source_rows.json").read_text(encoding="utf-8")),
        json.loads((rules / "stem_source_rows.json").read_text(encoding="utf-8")),
        imported.dump,
        yaml.safe_load(text),
    )
    assign._check_ids_did_not_move(register, fresh)
    ids = {e["id"]: e for es in fresh["families"].values() for e in es}
    assert "N-146" not in ids
    assert ids["N-145"]["source"]["table"] == "ruled"
    assert ids["N-145"]["current_source"]["table"] == "no_affix"
    assert ids["N-145"]["current_source"]["row"] == "231"

    (rules / "affix_source_rows.json").write_text(
        json.dumps(imported.dump, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (rules / "affix_rows.yaml").write_text(text, encoding="utf-8")
    (rules / "rule_ids.json").write_text(
        json.dumps(fresh, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    built = _tool("build_rule_pack").build(rules)
    rule = next(r for r in built["nominals"] if r["id"] == "N-145")
    assert rule["active"] is True
    assert rule["kind"] == "template"
    assert rule["source"]["table"] == "no_affix"
    assert rule["ruled_by"]["question"] == "L28"
