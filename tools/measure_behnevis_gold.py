"""Measure the automatic Behnevis against the linguist's own examples.

    python tools/measure_behnevis_gold.py run [DOCUMENTS.json ...] --out RUN.json
    python tools/measure_behnevis_gold.py report RUN.json [RUN.json ...]

``run`` writes every line of ``rules/behnevis_gold.yaml`` (``--gold``) as
the system writes it now and compares it word by word with the linguist's
(``murfulu.behnevis.gold``). The prose's Persian is in the set; the poems'
is the corpus's, so their documents must be given, as the index stores them
(``tools/behnevis_sample.py`` says how to export them); without them the
verse is left out and the run says so. ``MURFULU_BEHNEVIS_PATH`` and
``MURFULU_LEXICON_PATH`` name the model and the lexicon, as for the api.

``report`` sets runs side by side in German, for the project lead: the share
of words written as the linguist writes them, on the development and the
held-out half (``murfulu.behnevis.gold_causes``), each difference's cause and
kind (ours or karbon's, an unclear rule, an example against its own rule),
what the others got wrong, and how the frequent verb forms are read.

**An older state of the system.** The run reads the system only through
``serve.annotate`` and a line's ``written`` (or, before the writing rules,
each word's reading), so it measures any state since the metre step: unpack
that state's ``src`` and ``rules`` (``git archive COMMIT src rules``), copy
this state's ``murfulu/behnevis/gold.py`` and ``gold_read.py`` into it, and
run this file with ``PYTHONPATH`` on that ``src``.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from murfulu.behnevis import gold, gold_causes, gold_read, serve, writing
from murfulu.behnevis.transcribe import key

#: Verb forms whose reading the report follows (the copula, and the most
#: frequent verbs of the examples).
VERBS: tuple[str, ...] = (
    *("است", "نیست", "هست", "بود", "شد", "باشد", "شده", "کرد", "کند"),
    *("دارد", "داشت", "آمد", "رفت", "گفت", "بودند", "شدند", "دارم", "آرد"),
)


def run(documents: dict[str, dict[str, Any]], path: Path) -> dict[str, Any]:
    """Every entry of the set, measured: the lines and the counts."""
    version, entries = gold.load(path)
    transcriber = serve.loaded()
    held: dict[str, tuple[str, ...]] = {}
    if transcriber is not None:
        held = {
            **transcriber.bank,
            **{
                k: (*v, *transcriber.bank.get(k, ()))
                for k, v in transcriber.functions.items()
            },
        }
    lines: list[dict[str, Any]] = []
    left_out: list[str] = []
    for entry in entries:
        written = gold_read.read_lines(entry, documents)
        if written is None or len(written) != len(entry.behnevis):
            left_out.append(entry.id)
            continue
        for line, linguist in zip(written, entry.behnevis, strict=True):
            system = gold_read.system_line(line)
            compared = gold.compare(linguist, system, entry.unsure, entry.arabic)
            bare = gold.compare(linguist, " ".join(gold_read.bare(line)))
            lines.append(
                {
                    "id": entry.id,
                    "rule": entry.rule,
                    "verse": entry.verse,
                    "persian": entry.persian,
                    "fa": " ".join(w["fa"] + w.get("after", "") for w in line["words"]),
                    "linguist": linguist,
                    "system": system,
                    "gold": compared.gold,
                    "tokens": compared.system,
                    "ezafe_missing": gold.ezafe_missing(compared),
                    "verbs": _verbs(line, linguist, bare),
                    "half": gold_causes.half(entry.id, entry.rule),
                    "causes": _causes(
                        line, linguist, compared, bare, entry.verse, held
                    ),
                    "aligned": _aligned(line, compared, bare),
                }
            )
    return {
        "book_version": version,
        "left_out": left_out,
        "lines": lines,
        "counts": _counts(lines),
    }


def _aligned(
    line: dict[str, Any], compared: gold.Comparison, bare: gold.Comparison
) -> list[list[Any]]:
    """Each word of the linguist's line: its Persian words, and the next one.

    The keys of the Persian words the system read for it, and the key of the
    Persian word after them (for the compound verbs of the proposals).
    """
    words = line.get("words") or []
    persian: dict[int, list[int]] = {}
    for j, linked in enumerate(bare.links):
        for i in linked:
            persian.setdefault(i, []).append(j)
    out: list[list[Any]] = []
    for i in range(len(compared.gold)):
        mine = [j for j in persian.get(i, []) if words[j].get("s")]
        after = max(mine) + 1 if mine else None
        out.append(
            [
                [key(words[j]["s"]) for j in mine],
                key(words[after]["s"])
                if after is not None and after < len(words) and words[after].get("s")
                else None,
            ]
        )
    return out


def _causes(
    line: dict[str, Any],
    linguist: str,
    compared: gold.Comparison,
    bare: gold.Comparison,
    verse: bool,
    held: dict[str, tuple[str, ...]],
) -> list[list[Any]]:
    """[place in the linguist's line, cause] for each counted difference."""
    transcriber = serve.loaded()
    raw = linguist.split()
    places = [k for k, token in enumerate(raw) if gold.word(token)]
    written: dict[int, list[str]] = {}
    for (token, _), linked in zip(compared.system, compared.links, strict=True):
        for i in linked:
            written.setdefault(i, []).append(gold.word(token))
    words = line.get("words") or []
    persian: dict[int, list[int]] = {}
    for j, linked in enumerate(bare.links):
        for i in linked:
            persian.setdefault(i, []).append(j)
    out: list[list[Any]] = []
    for i, (word, verdict, counted) in enumerate(compared.gold):
        if not verdict or not counted:
            continue
        mine = [j for j in persian.get(i, []) if words[j].get("s")]
        spellings = tuple(key(words[j]["s"]) for j in mine)
        after = max(mine) + 1 if mine else None
        k = places[i]
        facts = gold_causes.Facts(
            gold=word,
            verdict=verdict,
            system=" ".join(written.get(i, [])),
            before=raw[k - 1] if k else None,
            after=raw[k + 1] if k + 1 < len(raw) else None,
            verse=verse,
            first=k == 0,
            spellings=spellings,
            readings=tuple(held.get(s, ()) for s in spellings),
            verb_forms=tuple(
                latin
                for s in spellings
                if transcriber is not None and transcriber.verbs is not None
                for latin, _ in transcriber.verbs.forms(s)
            ),
            parts=tuple(r for s in spellings for r in gold_causes.parts(s, held)),
            next_spelling=(
                key(words[after]["s"])
                if after is not None and after < len(words) and words[after].get("s")
                else None
            ),
        )
        out.append([i, gold_causes.classify(facts)])
    return out


def _verbs(
    line: dict[str, Any], linguist: str, bare: gold.Comparison
) -> list[dict[str, Any]]:
    """Each verb form of :data:`VERBS` in the line: its reading, the linguist's."""
    words = [w for w in (gold.word(t) for t in linguist.split()) if w]
    out = []
    for linked, word in zip(bare.links, line.get("words") or [], strict=True):
        spelling = key(word["s"]) if word.get("s") else ""
        if spelling not in VERBS:
            continue
        theirs = " ".join(words[i] for i in linked)
        read = (word.get("auto") or {}).get("latin")
        out.append(
            {
                "fa": spelling,
                "read": read,
                "confidence": (word.get("auto") or {}).get("confidence"),
                "linguist": theirs,
                "verdict": gold.pair(theirs, read or word["fa"]) if theirs else "rule",
            }
        )
    return out


def _counts(lines: Sequence[dict[str, Any]]) -> dict[str, Any]:
    def of(chosen: Sequence[dict[str, Any]]) -> dict[str, Any]:
        return gold.totals(
            gold.Comparison(gold=[tuple(g) for g in line["gold"]]) for line in chosen
        )

    rules = sorted({line["rule"] for line in lines}, key=int)
    causes = gold_causes.load()
    by_cause: dict[str, Counter[str]] = {"dev": Counter(), "held": Counter()}
    for line in lines:
        for _, cause in line.get("causes", []):
            by_cause[line.get("half", "dev")][cause] += 1
    return {
        "ezafe_missing": sum(line["ezafe_missing"] for line in lines),
        "all": of(lines),
        "halves": {
            name: of([line for line in lines if line.get("half", "dev") == name])
            for name in ("dev", "held")
        },
        "causes": {name: dict(found) for name, found in by_cause.items()},
        "kinds": {
            name: {
                kind: sum(n for c, n in found.items() if causes.kind(c) == kind)
                for kind in gold_causes.KINDS
            }
            for name, found in by_cause.items()
        },
        "prose": of([line for line in lines if not line["verse"]]),
        "verse": of([line for line in lines if line["verse"]]),
        "by_rule": {
            r: of([line for line in lines if line["rule"] == r]) for r in rules
        },
    }


def _pct(share: float) -> str:
    return f"{share * 100:.1f} %".replace(".", ",")


def report(runs: Sequence[tuple[str, dict[str, Any]]]) -> str:
    """Runs side by side, the last in detail, in German."""
    label, last = runs[-1]
    out = [
        "## Wörter wie beim Linguisten",
        "",
        "| Stand | Wörter gleich | Anteil | Prosa | Verse | Zeilen ganz gleich |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, data in runs:
        c = data["counts"]
        out.append(
            f"| {name} | {c['all']['same']} von {c['all']['words']} | "
            f"{_pct(c['all']['share'])} | {_pct(c['prose']['share'])} | "
            f"{_pct(c['verse']['share'])} | {c['all']['lines_same']} von "
            f"{c['all']['lines']} |"
        )
    out += [
        "",
        "## Entwicklungs- und zurückgehaltene Hälfte",
        "",
        "Verbessert wird nur mit Blick auf die Entwicklungshälfte; die "
        "zurückgehaltene wird nur gemessen (rules/behnevis_gold_causes.yaml).",
        "",
        "| Stand | Entwicklung | zurückgehalten |",
        "|---|---:|---:|",
    ]
    for name, data in runs:
        halves = data["counts"].get("halves")
        if halves:
            out.append(
                f"| {name} | {_pct(halves['dev']['share'])} "
                f"({halves['dev']['same']} von {halves['dev']['words']}) | "
                f"{_pct(halves['held']['share'])} ({halves['held']['same']} von "
                f"{halves['held']['words']}) |"
            )
    out += _causes_report(last)
    out += ["", f"## Abweichungen im Stand {label}", ""]
    out += ["| Art | Wörter | davon Prosa | davon Verse |", "|---|---:|---:|---:|"]
    c = last["counts"]
    for category in gold.CATEGORIES:
        out.append(
            f"| {gold.LABELS_DE[category]} | {c['all']['differ'][category]} | "
            f"{c['prose']['differ'][category]} | {c['verse']['differ'][category]} |"
        )
    out += [
        "",
        f"Die Ezafe des Linguisten fehlt beim System an {c['ezafe_missing']} "
        "Wörtern, auch dort, wo das Wort noch anders abweicht (in der Tabelle "
        "zählt jedes Wort nur unter einer Art, eine falsche Lesung zuerst).",
        "",
        "Anteil gleicher Wörter je Regel des Buchs:",
        "",
    ]
    out += [
        f"- {writing.shown_de(rule)}: {_pct(n['share'])} ({n['same']} von {n['words']})"
        for rule, n in c["by_rule"].items()
    ]
    out += ["", "## Beispiele je Art (erste fünf)", ""]
    for category in gold.CATEGORIES:
        found = [
            (g[0], line["system"], line["linguist"])
            for line in last["lines"]
            for g in line["gold"]
            if g[1] == category and g[2]
        ]
        if not found:
            continue
        out.append(
            f"**{gold.LABELS_DE[category]}:** "
            + "; ".join(
                f"*{word}* in „{linguist}“ — System: „{system}“"
                for word, system, linguist in found[:5]
            )
        )
        out.append("")
    out += ["## Häufige Verbformen (Stand " + label + ")", ""]
    out += [
        "| Verbform | Vorkommen | wie der Linguist | gelesen als (Anzahl) |",
        "|---|---:|---:|---|",
    ]
    seen: dict[str, Counter[str]] = {}
    same: Counter[str] = Counter()
    for line in last["lines"]:
        for verb in line["verbs"]:
            seen.setdefault(verb["fa"], Counter())[verb["read"] or "–"] += 1
            same[verb["fa"]] += verb["verdict"] is None
    for verb in VERBS:
        if verb in seen:
            total = sum(seen[verb].values())
            readings = ", ".join(f"{r} ({n})" for r, n in seen[verb].most_common())
            out.append(f"| {verb} | {total} | {same[verb]} | {readings} |")
    if last["left_out"]:
        out += ["", "Nicht gemessen (Text fehlte): " + ", ".join(last["left_out"])]
    return "\n".join(out) + "\n"


def _causes_report(data: dict[str, Any]) -> list[str]:
    """The differences by kind and cause, per half, in German."""
    found = data["counts"].get("causes")
    if not found:
        return []
    causes = gold_causes.load()
    out = [
        "",
        "## Ursachen der Abweichungen",
        "",
        "| Art | Ursache | Entwicklung | zurückgehalten |",
        "|---|---|---:|---:|",
    ]
    for kind in gold_causes.KINDS:
        for cause, about in causes.causes.items():
            if about["kind"] != kind:
                continue
            dev, held = found["dev"].get(cause, 0), found["held"].get(cause, 0)
            if dev or held:
                owner = f" ({about['owner']})" if about.get("owner") else ""
                out.append(f"| {kind}{owner} | {about['de']} | {dev} | {held} |")
    out += [""]
    out += [
        f"- {kind}, {gold_causes.KIND_DE[kind]}: "
        f"{data['counts']['kinds']['dev'][kind]} in der Entwicklungshälfte, "
        f"{data['counts']['kinds']['held'][kind]} in der zurückgehaltenen"
        for kind in gold_causes.KINDS
    ]
    return out


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("mode", choices=("run", "report"))
    parser.add_argument("files", type=Path, nargs="*")
    parser.add_argument("--gold", type=Path, default=gold.GOLD)
    parser.add_argument("--out", type=Path)
    parser.add_argument(
        "--label", action="append", default=[], help="a name for each report run"
    )
    args = parser.parse_args(argv)
    if args.mode == "run":
        if serve.loaded() is None:
            raise SystemExit(
                "no model: set MURFULU_BEHNEVIS_PATH and MURFULU_LEXICON_PATH"
            )
        documents = {
            doc["document_id"]: doc
            for path in args.files
            for doc in json.loads(path.read_text(encoding="utf-8"))
        }
        data = run(documents, args.gold)
        text = json.dumps(data, ensure_ascii=False, indent=1)
        print(json.dumps(data["counts"]["all"], ensure_ascii=False))
    else:
        names = args.label or [path.stem for path in args.files]
        runs = [
            (name, json.loads(path.read_text(encoding="utf-8")))
            for name, path in zip(names, args.files, strict=True)
        ]
        text = report(runs)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
