"""Compare two versions of the linguist's Behnevis book.

Since 2026-12-02 the Behnevis rules come as a whole book, «Behnevisié Fārsi»
(``murfulu.rules.document.behnevis``). This compares two versions: the
numbered writing rules by number, the rest of the text paragraph by
paragraph, the tables cell by cell:

    python tools/diff_behnevis_document.py OLD.docx NEW.docx [--by-content]

``--by-content`` pairs each writing rule with the one that says the same,
whatever its number: for a version that renumbers its rules, as the
linguist's version 1 of 2026-12-03 did.

Both versions are looked up in ``rules/document_versions.yaml`` (family
``behnevis``) by sha256; file them there first. Writes four files into
``--out`` (default ``build/rule-changes``): the linguist's list in Persian
(``behnevis-v…-v….fa.md`` and ``.fa.docx``, the one to forward), the project
lead's summary in German (``.de.md``), which names for every change the part
of the system it would touch (``rules/behnevis_areas.yaml``), and the changes
as data (``.json``).

Nothing is imported: the book feeds no stored transcription. What a change
means for the code is decided per change, by the areas the summary names.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from murfulu.rules.document.behnevis import compare_books, read_book
from murfulu.rules.document.behnevis_report import lines_fa
from murfulu.rules.document.behnevis_summary import as_json, summary_de
from murfulu.rules.document.persian import Version, markdown_fa, write_docx_fa

FAMILY = "behnevis"


def _version(rules: Path, sha256: str, what: str) -> Version:
    register = yaml.safe_load(
        (rules / "document_versions.yaml").read_text(encoding="utf-8")
    )
    for entry in register["families"][FAMILY]["versions"]:
        if entry.get("sha256") == sha256:
            return Version(
                entry["version"], str(entry["dated"]), entry.get("linguist_label")
            )
    raise SystemExit(
        f"{what} (sha256 {sha256[:12]}…) is not in rules/document_versions.yaml "
        f"under {FAMILY}; file it there first"
    )


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("old", type=Path, help="the older version, a .docx")
    parser.add_argument("new", type=Path, help="the newer version, a .docx")
    parser.add_argument("--rules", type=Path, default=Path("rules"))
    parser.add_argument("--out", type=Path, default=Path("build/rule-changes"))
    parser.add_argument(
        "--by-content",
        action="store_true",
        help="pair the rules by what they say, not by their numbers",
    )
    args = parser.parse_args(argv)

    old_book, new_book = read_book(args.old), read_book(args.new)
    old = _version(args.rules, old_book.sha256, "the older version")
    new = _version(args.rules, new_book.sha256, "the newer version")
    diff = compare_books(old_book, new_book, by_content=args.by_content)
    areas: dict[str, Any] = yaml.safe_load(
        (args.rules / "behnevis_areas.yaml").read_text(encoding="utf-8")
    )

    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"behnevis-v{old.number}-v{new.number}"
    lines = lines_fa(diff, old, new)
    Path(f"{stem}.fa.md").write_text(markdown_fa(lines), encoding="utf-8")
    write_docx_fa(lines, Path(f"{stem}.fa.docx"))
    summary = summary_de(
        diff, old, new, areas=areas, report_name=f"{Path(stem).name}.fa.docx"
    )
    Path(f"{stem}.de.md").write_text(summary, encoding="utf-8")
    Path(f"{stem}.json").write_text(
        json.dumps(as_json(diff, old, new), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(summary)
    print(f"reports: {stem}.fa.md, .fa.docx, .de.md, .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
