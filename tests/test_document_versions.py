"""The register of document versions, and the rule pack's place in it.

``rules/document_versions.yaml`` says which version of each of the linguist's
documents every rule-pack release was built from (decided 2026-12-03). These
tests keep it true: the pack the repository builds must have a release entry,
and that entry must name the very transcriptions the pack is built from.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
REGISTER = yaml.safe_load(
    (RULES / "document_versions.yaml").read_text(encoding="utf-8")
)


def _pack_version() -> str:
    spec = importlib.util.spec_from_file_location(
        "build_rule_pack", ROOT / "tools" / "build_rule_pack.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    version: str = module.PACK_VERSION
    return version


def _json(name: str) -> dict:
    loaded: dict = json.loads((RULES / name).read_text(encoding="utf-8"))
    return loaded


def _version(family: str, number: int) -> dict:
    [entry] = [
        v for v in REGISTER["families"][family]["versions"] if v["version"] == number
    ]
    return entry


def test_every_version_is_dated_and_identified():
    for family in REGISTER["families"].values():
        numbers = [v["version"] for v in family["versions"]]
        assert numbers == sorted(set(numbers))
        for version in family["versions"]:
            assert len(version["sha256"]) == 64
            assert len(version["dated"]) == 10


def test_the_current_pack_names_the_transcription_it_is_built_from():
    pack = _pack_version()
    [release] = [r for r in REGISTER["releases"] if r["pack"] == pack]
    affixes = _json("affix_source_rows.json")
    assert release["word_formation"]["sha256"] == affixes["source_sha256"]
    stems = _json("stem_source_rows.json")
    assert release["stem_rules"]["sha256"] == stems["source_sha256"]
    grammar = _json("source_rows.json")
    assert release["glides"]["sha256"] == grammar["source_sha256"]


def test_the_built_rule_files_carry_the_current_pack_version():
    pack = _pack_version()
    for name in ("verb_stems", "nominals", "glides"):
        built = yaml.safe_load((RULES / f"{name}.yaml").read_text(encoding="utf-8"))
        assert built["version"] == pack


def test_every_release_names_registered_versions():
    for release in REGISTER["releases"]:
        for key, family in (
            ("word_formation", "word_formation"),
            ("glides", "word_formation"),
            ("stem_rules", "stem_rules"),
        ):
            named = release[key]
            assert _version(family, named["version"])["sha256"] == named["sha256"]


def test_the_id_register_names_the_same_documents():
    ids = _json("rule_ids.json")
    assert ids["source_sha256"] == _version("word_formation", 1)["sha256"]
    assert ids["stem_source_sha256"] == _version("stem_rules", 1)["sha256"]
