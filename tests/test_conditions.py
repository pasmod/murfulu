"""What a rule says about its base, beyond the word class.

The source states a condition for 186 of 195 rules. For 164 it is the word
class again, which `input_types` already enforces. **Twelve say more, and
nothing read them** — the text sat in the YAML and no code looked at it.

Since the linguist's answer to L3 (2026-12-05) a **stated ending refuses**: a
rule whose own row names the ending of its base («Kārandekārbahr -ande»)
builds nothing from a base that does not end so. Everything else is still
restraint: a tendency (*bištar*, *kamtar bā*) never refuses, is not reported
as a rule, and "we could not test this" never comes back looking like "this
failed".
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from murfulu.engine.affix import Word, apply
from murfulu.rules import conditions
from murfulu.rules.pack import loaded as loaded_pack

PACK = Path(__file__).resolve().parents[1] / "rules"


@pytest.fixture
def table() -> dict[str, conditions.Condition]:
    return conditions.load(PACK)


# -- the authored table ------------------------------------------------------


def test_every_condition_quotes_the_grammar(table: dict[str, conditions.Condition]):
    """A condition nobody can check against the source is not evidence."""
    for condition in table.values():
        assert condition.source_text.strip()


def test_the_quoted_text_is_really_what_the_rule_says(
    table: dict[str, conditions.Condition],
):
    """The table is authored, so it can drift from the pack. It must not."""
    rows = {}
    for name in ("verb_stems", "nominals", "stem_rules"):
        document = yaml.safe_load((PACK / f"{name}.yaml").read_text(encoding="utf-8"))
        for rule in document["rules"]:
            rows[rule["id"]] = rule

    for rule_id, condition in table.items():
        assert rule_id in rows, f"{rule_id} is not in the pack"
        said = (rows[rule_id].get("input") or {}).get("condition_text") or ""
        assert condition.source_text == said, (
            f"{rule_id}: the table quotes {condition.source_text!r} but the "
            f"pack says {said!r}"
        )


def test_a_condition_with_nothing_to_test_is_refused():
    with pytest.raises(conditions.ConditionError):
        conditions._load(
            {"conditions": [{"rule": "V-010", "test": "ends_with", "values": []}]}
        )


def test_a_condition_with_no_source_text_is_refused():
    with pytest.raises(conditions.ConditionError):
        conditions._load(
            {
                "conditions": [
                    {
                        "rule": "V-010",
                        "test": "ends_with",
                        "values": ["t"],
                        "strictness": "tendency",
                    }
                ]
            }
        )


def test_two_conditions_for_one_rule_are_refused():
    one = {
        "rule": "V-010",
        "test": "ends_with",
        "values": ["t"],
        "strictness": "stated",
        "source_text": "x",
    }
    with pytest.raises(conditions.ConditionError):
        conditions._load({"conditions": [one, dict(one)]})


# -- testing a base ----------------------------------------------------------


def test_the_ending_is_checked_on_the_latin(table: dict[str, conditions.Condition]):
    """Behnevis is phonemic, so a final sound is a final letter here.

    In the Persian script it would not be — which is the whole reason this
    project works in Latin.
    """
    v010 = table["V-010"]
    assert v010.met_by("raft") is True
    assert v010.met_by("goft") is True
    assert v010.met_by("did") is True
    assert v010.met_by("row") is False


def test_a_rule_with_no_condition_answers_nothing_at_all():
    """183 of the 195 rules. The ordinary case, and not a failure."""
    condition, met = conditions.check("V-015", "raft")
    assert condition is None
    assert met is None


def test_a_condition_we_cannot_test_is_not_reported_as_failed(
    table: dict[str, conditions.Condition],
):
    """The difference between *we did not check* and *it did not hold*.

    N-124 (dropped in version 4) took nouns of time, which no word list in
    the lexicon marks. Guessing would mark words as breaking a rule they may
    well keep, so it is recorded and never tested — and never refuses.
    """
    n124 = table["N-124"]
    assert n124.needs_expert_check
    assert n124.testable is False
    assert n124.met_by("šab") is None
    assert n124.refuses("šab") is False


def test_the_stem_groups_of_l2_are_gone(table: dict[str, conditions.Condition]):
    """His answer to L2: the two -āndan rules take any present stem."""
    assert "V-001" not in table
    assert "V-002" not in table


# -- what it must not do ------------------------------------------------------


def test_a_failing_tendency_never_stops_the_rule():
    """The source hedges («bištar»), so the rule still builds."""
    pack = loaded_pack()
    rule = pack.by_id("V-010")
    built = apply(pack, rule, Word(latin="row", fa="رو", word_class="karbon_yek"))
    # The word is still built, and it still says the condition was not met.
    assert built.latin == "Ravār"
    assert built.path[0].condition_met is False


def test_a_met_condition_is_recorded_too():
    """Recording only the failures would make a silence ambiguous."""
    pack = loaded_pack()
    built = apply(
        pack, pack.by_id("V-010"), Word(latin="raft", fa="رفت", word_class="karbon_yek")
    )
    assert built.path[0].condition_met is True
    assert "Pāyāne" in built.path[0].condition_text


def test_a_tendency_is_marked_as_a_tendency(table: dict[str, conditions.Condition]):
    """V-010 says *bištar* — mostly. Reporting that as a rule overstates it."""
    assert table["V-010"].strictness == "tendency"
    assert "بیشتر" in table["V-010"].describe_fa()
    assert table["V-023"].strictness == "stated"
    assert "بیشتر" not in table["V-023"].describe_fa()


def test_a_stated_ending_refuses_a_base_that_does_not_end_so():
    """L3: «Kārandekārbahr -ande» means only an -ande participle."""
    from murfulu.engine.affix import CannotApplyError, can_apply

    pack = loaded_pack()
    rule = pack.by_id("V-023")
    good = Word(latin="ravande", fa="رونده", word_class="karandekarbahr")
    bare = Word(latin="xaridār", fa="خریدار", word_class="karandekarbahr")
    assert can_apply(rule, good)
    assert apply(pack, rule, good).path[0].condition_met is True
    assert not can_apply(rule, bare)
    with pytest.raises(CannotApplyError):
        apply(pack, rule, bare)


def test_only_the_six_stated_endings_refuse(table: dict[str, conditions.Condition]):
    """Exactly the rows L3 named, as fixed numbers 76, 139–141, 143, 229."""
    refusing = sorted(rule for rule, condition in table.items() if condition.refusing)
    assert refusing == ["N-092", "V-023", "V-025", "V-030", "V-031", "V-082"]


def test_the_engine_refuses_nothing_on_a_verb_stem():
    """No stated ending speaks to a bare verb stem, so a stem loses nothing.

    Every rule that takes a کاربن still builds from it; only the six rows
    whose base must end in a named ending refuse, and none takes a stem.
    """
    pack = loaded_pack()
    from murfulu.engine.affix import apply_all

    for base, kind in (("raft", "karbon_yek"), ("row", "karbon_do")):
        built = apply_all(pack, Word(latin=base, fa="", word_class=kind))
        assert built, f"nothing built from {base}"
        # Every rule that could apply still did.
        applied = {form.path[0].rule_id for form in built}
        expected = {
            rule.id
            for rule in pack.rules
            if rule.active
            and rule.kind in {"suffix", "prefix", "infix", "none"}
            and kind in rule.input_types
            and rule.output_types
        }
        assert applied == expected


def test_each_pack_keeps_its_own_conditions(tmp_path: Path):
    """Two packs in one process each read their own conditions table.

    A measurement loads the pack before a change and the pack after it in one
    run. Until 2026-12-05 the conditions came from one table cached for the
    process, so the older pack refused by the newer table's endings. Here the
    copy has no condition on V-023, and only the copy builds from xaridār.
    """
    import shutil

    from murfulu.engine.affix import can_apply
    from murfulu.rules.pack import load as load_pack

    copy = tmp_path / "rules"
    shutil.copytree(PACK, copy)
    path = copy / conditions.CONDITIONS_FILE
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    document["conditions"] = [
        one for one in document["conditions"] if one["rule"] != "V-023"
    ]
    path.write_text(yaml.safe_dump(document, allow_unicode=True), encoding="utf-8")

    bare = Word(latin="xaridār", fa="خریدار", word_class="karandekarbahr")
    assert not can_apply(load_pack(PACK).by_id("V-023"), bare)
    assert can_apply(load_pack(copy).by_id("V-023"), bare)
