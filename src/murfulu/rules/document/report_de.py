"""The project lead's German summary of a new version, and the changes as data."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from murfulu.rules.document import realign
from murfulu.rules.document.diff import Change, DocumentDiff
from murfulu.rules.document.persian import Version
from murfulu.rules.document.read import Rule

FIELD_DE = {
    "table": "Tabelle",
    "affix": "Affix",
    "attaches_to": "Basis",
    "produces": "Ergebnis",
    "examples": "Beispiele",
}

TABLE_DE = {"prefixes": "Präfixe", "suffixes": "Suffixe", "no_affix": "ohne Affix"}


def _name_de(rule: Rule, version: Version | None = None) -> str:
    if rule.key is not None:
        return f"Regel {rule.key}"
    where = f" in {version.de()}" if version else ""
    return (
        f"Zeile {rule.position} der Tabelle {TABLE_DE[rule.table]}{where} (ohne Nummer)"
    )


def summary_de(
    diff: DocumentDiff,
    old: Version,
    new: Version,
    *,
    report_name: str,
    in_use: bool = False,
    retired: Iterable[str] = (),
) -> str:
    """A short German summary for the project lead."""
    counts = diff.counts()
    total = sum(1 for c in diff.changes if c.new is not None)
    changed = diff.of("changed")
    cosmetic = [c for c in changed if c.cosmetic]
    lines = [
        f"# Wortbildungsregeln: {old.de()} → {new.de()}",
        "",
        f"{new.de()} hat {total} Regeln. Gegenüber {old.de()} sind "
        f"{counts.get('unchanged', 0)} unverändert, {len(changed)} geändert"
        + (f" (davon {len(cosmetic)} nur in der Schreibweise)" if cosmetic else "")
        + f", {counts.get('new', 0)} neu und {counts.get('dropped', 0)} gestrichen.",
        "",
    ]
    if in_use:
        lines += [
            f"Version {new.number} ist seit dem {new.date_de()} im "
            "System; dieser Vergleich ändert nichts, er zeigt nur, wie die "
            "Änderungsliste künftig aussieht.",
            "",
        ]
    if diff.realigned:
        lines += realign.numbers_de(diff, new, retired)
    elif not diff.by_number:
        lines += [
            f"{old.de()} hatte noch keine Regelnummern. Das Werkzeug hat die "
            "Regeln deshalb nach ihrem Inhalt zugeordnet; die Nummern in der "
            f"Liste sind die von {new.de()}.",
            "",
        ]
    flagged = diff.blocking
    if flagged or diff.duplicates or diff.repeats:
        lines.append("**Zu klären (mit dem Linguisten):**")
        lines.append("")
        for change in flagged:
            if change.kind == "renumbered":
                assert change.old is not None and change.new is not None
                lines.append(
                    f"- Regel {change.old.key} steht jetzt unter Nummer "
                    f"{change.new.key} (Umnummerierung, nach der Abmachung vom "
                    "3.12. nicht erlaubt)."
                )
            elif change.kind == "reused":
                assert change.new is not None
                lines.append(
                    f"- Nummer {change.new.key} trägt jetzt eine andere Regel "
                    "(Nummer neu vergeben)."
                )
            else:
                assert change.new is not None
                lines.append(
                    f"- Eine neue Regel ohne Nummer ({change.new.affix}, "
                    f"Tabelle {TABLE_DE[change.new.table]})."
                )
        for number in diff.duplicates:
            rows = ", ".join(
                f"{TABLE_DE[c.new.table]} Zeile {c.new.position} ({c.new.affix})"
                for c in diff.changes
                if c.new is not None and c.new.number == number
            )
            lines.append(
                f"- Die Nummer {number} steht mehrmals im Dokument ({rows}); eine "
                "Nummer darf nur eine Regel tragen."
            )
        for first, later in diff.repeats:
            if diff.realigned:
                first = diff.fixed_key(first) or f"{first} (im Dokument)"
                later = diff.fixed_key(later) or f"{later} (im Dokument)"
            lines.append(f"- Regel {later} ist wortgleich mit Regel {first}.")
        lines.append("")
    else:
        lines += ["Keine Regel wurde umnummeriert und keine Nummer neu vergeben.", ""]
    real = [c for c in changed if not c.cosmetic]
    if real:
        lines.append("**Inhaltlich geändert:**")
        lines.append("")
        for change in real:
            assert change.new is not None
            parts = ", ".join(FIELD_DE[name] for name in change.changed_fields)
            lines.append(f"- {_key_de(change, diff)} ({change.new.affix}): {parts}")
        lines.append("")
    if diff.of("new") and diff.realigned:
        fresh = realign.next_free(diff, retired)
        numbers = ", ".join(
            f"Nummer {c.new.key} im Dokument ({c.new.affix}), feste Nummer {fresh + i}"
            for i, c in enumerate(c for c in diff.of("new") if c.new)
            if c.new
        )
        lines += [f"**Neu:** {numbers}.", ""]
    elif diff.of("new"):
        numbers = ", ".join(c.new.key or "?" for c in diff.of("new") if c.new)
        lines += [f"**Neu:** Regel {numbers}.", ""]
    if diff.of("dropped"):
        dropped = "; ".join(
            f"{_name_de(c.old, old)}: {c.old.affix}"
            for c in diff.of("dropped")
            if c.old
        )
        lines += [f"**Gestrichen:** {dropped}.", ""]
    lines += [f"Die Liste für den Linguisten (Persisch): {report_name}", ""]
    return "\n".join(lines)


def _key_de(change: Change, diff: DocumentDiff) -> str:
    """Name a rule by its fixed number, and the document's where it moved."""
    assert change.new is not None
    if not diff.realigned or change.old is None:
        return f"Regel {change.new.key}"
    if change.old.key == change.new.key:
        return f"Regel {change.old.key}"
    return f"Regel {change.old.key} (im Dokument {change.new.key})"


def _rule_json(rule: Rule | None) -> dict[str, Any] | None:
    if rule is None:
        return None
    return {
        "key": rule.key,
        "position": rule.position,
        **{name: value for name, value in rule.fields().items()},
    }


def as_json(diff: DocumentDiff, old: Version, new: Version) -> dict[str, Any]:
    """Every change as data."""
    return {
        "old": {"version": old.number, "dated": old.dated},
        "new": {"version": new.number, "dated": new.dated},
        "by_number": diff.by_number,
        "realigned": diff.realigned,
        "counts": diff.counts(),
        "duplicates": diff.duplicates,
        "repeats": [list(pair) for pair in diff.repeats],
        "changes": [
            {
                "kind": change.kind,
                "fields": list(change.changed_fields),
                "cosmetic": change.cosmetic,
                "score": change.score,
                "old": _rule_json(change.old),
                "new": _rule_json(change.new),
                "resembles": _rule_json(change.resembles),
            }
            for change in diff.changes
            if change.kind != "unchanged"
        ],
    }
