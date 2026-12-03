"""Compare a new version of the word-formation rules with the one before.

The linguist sends the whole rules document again with every change. Since
2026-12-03 a rule's number is fixed (DECISIONS), so a new version is read as a
list of changes, rule by rule, instead of being transcribed from scratch:

    python tools/diff_rule_document.py NEW.docx                 # report only
    python tools/diff_rule_document.py NEW.docx --import        # and import

By default the new version is compared with what the system holds now,
``rules/affix_source_rows.json``. ``--against OLD.docx`` compares two
documents instead (the first real test was the draft of 2026-11-18 against
2026-11-19).

**Versions are looked up in** ``rules/document_versions.yaml`` **by sha256**:
file a new version there first (number, date, sha256), or give ``--version``
and ``--dated``.

Writes four files into ``--out`` (default ``build/rule-changes``):

* ``…fa.md`` and ``…fa.docx``: the list for the linguist, in Persian, one line
  per rule that changed (the .docx is the one to forward);
* ``…de.md``: a short summary for the project lead, in German;
* ``…json``: every change as data.

``--by-content`` matches rules by what they say instead of by number, for a
version written before the numbers were fixed (2026-12-02 moved most of
them): each rule keeps its fixed number and the document's is recorded beside
it; a new rule gets the next free number (``murfulu.rules.document.realign``).

``--import`` then takes **only the new and changed rules** into
``rules/affix_source_rows.json`` (every other row stays byte for byte), marks
dropped rows ``dropped_in`` without removing them, and writes the
consequences into ``rules/affix_rows.yaml``: a new rule gets the next id of
its family, a dropped rule's entry says ``dropped``. It refuses while a rule
is renumbered, a number reused or a new rule unnumbered, until a person
decides: ``--keep-numbers`` holds the fixed numbers (the document's number is
recorded beside them), ``--accept 46/2=48`` accepts one renumbering as the same
rule under its new number. After an import, run ``tools/assign_rule_ids.py``
and ``tools/build_rule_pack.py``, raise the pack version and record the
release in ``rules/document_versions.yaml`` (docs/RULE_PACK.md § Document
versions). Nothing goes live before the linguist has confirmed the list.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from murfulu.rules.document.diff import DocumentDiff, compare
from murfulu.rules.document.merge import ImportRefusedError, merge, update_row_map
from murfulu.rules.document.persian import Version, markdown_fa, write_docx_fa
from murfulu.rules.document.read import read_document, rules_of
from murfulu.rules.document.report_de import as_json, summary_de
from murfulu.rules.document.report_fa import lines_fa

FAMILY = "word_formation"


def _registered(rules: Path, sha256: str) -> dict[str, Any] | None:
    """The register's entry for a document version, found by its sha256."""
    path = rules / "document_versions.yaml"
    if not path.exists():
        return None
    register = yaml.safe_load(path.read_text(encoding="utf-8"))
    for entry in register["families"][FAMILY]["versions"]:
        if entry.get("sha256") == sha256:
            found: dict[str, Any] = entry
            return found
    return None


def _version(
    rules: Path, sha256: str, number: str | None, dated: str | None, what: str
) -> Version:
    entry = _registered(rules, sha256)
    if number is not None and dated is not None:
        return Version(number, dated)
    if entry is None:
        raise SystemExit(
            f"{what} (sha256 {sha256[:12]}…) is not in "
            "rules/document_versions.yaml; file it there first, or give its "
            "version number and date"
        )
    return Version(entry["version"], str(entry["dated"]))


def _write_reports(
    diff: DocumentDiff,
    old: Version,
    new: Version,
    out: Path,
    *,
    in_use: bool,
    retired: set[str],
) -> tuple[Path, str]:
    out.mkdir(parents=True, exist_ok=True)
    stem = f"changes-v{old.number}-v{new.number}"
    lines = lines_fa(diff, old, new, in_use=in_use, retired=retired)
    (out / f"{stem}.fa.md").write_text(markdown_fa(lines), encoding="utf-8")
    write_docx_fa(lines, out / f"{stem}.fa.docx")
    summary = summary_de(
        diff,
        old,
        new,
        report_name=f"{stem}.fa.docx",
        in_use=in_use,
        retired=retired,
    )
    (out / f"{stem}.de.md").write_text(summary, encoding="utf-8")
    (out / f"{stem}.json").write_text(
        json.dumps(as_json(diff, old, new), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return out / stem, summary


def _pairs(values: list[str], what: str) -> dict[str, str]:
    pairs: dict[str, str] = {}
    for value in values:
        left, sep, right = value.partition("=")
        if not sep:
            raise SystemExit(f"{what}: expected A=B, got {value!r}")
        pairs[left.strip()] = right.strip()
    return pairs


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("new", type=Path, help="the new version, a .docx")
    parser.add_argument(
        "--against",
        type=Path,
        help="compare with this .docx instead of the stored transcription",
    )
    parser.add_argument("--rules", type=Path, default=Path("rules"))
    parser.add_argument("--out", type=Path, default=Path("build/rule-changes"))
    parser.add_argument("--version", help="the new version's number")
    parser.add_argument("--dated", help="the new version's date, YYYY-MM-DD")
    parser.add_argument("--against-version", help="the older version's number")
    parser.add_argument("--against-dated", help="the older version's date")
    parser.add_argument(
        "--by-content",
        action="store_true",
        help="match rules by what they say: a version written before 2026-12-03",
    )
    parser.add_argument(
        "--import",
        dest="do_import",
        action="store_true",
        help="take the new and changed rules into the stored transcription",
    )
    parser.add_argument(
        "--keep-numbers",
        action="store_true",
        help="hold the fixed numbers where the new version renumbers or reuses",
    )
    parser.add_argument(
        "--accept",
        action="append",
        default=[],
        metavar="OLD=NEW",
        help="accept one renumbering as the same rule under its new number",
    )
    parser.add_argument(
        "--family",
        action="append",
        default=[],
        metavar="NUMBER=V|N",
        help="the id family of a new rule whose base cannot tell it",
    )
    args = parser.parse_args(argv)

    stored_path = args.rules / "affix_source_rows.json"
    new_dump = read_document(args.new)
    new = _version(
        args.rules,
        new_dump["source_sha256"],
        args.version,
        args.dated,
        "the new version",
    )
    # The stored rows name the file as the linguist sent it, never the local
    # copy's name: the archive's names carry a person's name.
    entry = _registered(args.rules, new_dump["source_sha256"])
    new_dump["source_document"] = (entry or {}).get("sent_as", args.new.name)
    if args.against is not None:
        if args.do_import:
            raise SystemExit("--import compares with the stored rows, not --against")
        old_dump: dict[str, Any] = read_document(args.against)
        sha = old_dump["source_sha256"]
    else:
        old_dump = json.loads(stored_path.read_text(encoding="utf-8"))
        sha = old_dump["source_sha256"]
    old = _version(
        args.rules, sha, args.against_version, args.against_dated, "the older version"
    )

    retired = {
        record["row"]
        for records in old_dump["tables"].values()
        for record in records
        if record.get("dropped_in") and record["row"]
    }
    diff = compare(
        rules_of(old_dump),
        rules_of(new_dump),
        retired_numbers=retired,
        by_content=args.by_content,
    )
    # The newer version already runs when it is what the stored rows hold.
    stored_sha = json.loads(stored_path.read_text(encoding="utf-8"))["source_sha256"]
    in_use = new_dump["source_sha256"] == stored_sha
    stem, summary = _write_reports(
        diff, old, new, args.out, in_use=in_use, retired=retired
    )
    print(summary)
    print(f"reports: {stem}.fa.md, .fa.docx, .de.md, .json")

    if not args.do_import:
        return 0

    try:
        imported = merge(
            old_dump,
            new_dump,
            diff,
            version=new.number,
            received=new.dated,
            keep_numbers=args.keep_numbers,
            accept=_pairs(args.accept, "--accept"),
        )
    except ImportRefusedError as refused:
        print(f"not imported: {refused}", file=sys.stderr)
        return 1

    map_path = args.rules / "affix_rows.yaml"
    register = json.loads((args.rules / "rule_ids.json").read_text(encoding="utf-8"))
    issued = [e["id"] for entries in register["families"].values() for e in entries]
    text, given = update_row_map(
        map_path.read_text(encoding="utf-8"),
        imported,
        received=new.dated,
        issued=issued,
        families=_pairs(args.family, "--family"),
    )
    yaml.safe_load(text)  # the map must still parse before anything is written
    stored_path.write_text(
        json.dumps(imported.dump, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    map_path.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(stored_path.read_bytes()).hexdigest()[:12]
    print(f"imported version {new.number} into {stored_path} ({digest}…)")
    for number, rule_id in given:
        print(f"  row {number} → {rule_id}")
    for table, number, _ in imported.dropped:
        print(f"  row {number} ({table}) dropped")
    print(
        "next: tools/assign_rule_ids.py, tools/build_rule_pack.py, raise "
        "PACK_VERSION, record the release in rules/document_versions.yaml"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
