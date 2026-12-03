"""The check behind the Behnevis questions: ``tools/behnevis_questions.py``.

It sets fresh counts against the record and the questions' Persian. Tested on
hand-made counts; the measuring itself is the gold check's and the proposal
tool's, tested with them.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent


def _tool() -> ModuleType:
    sys.path.insert(0, str(ROOT / "tools"))
    spec = importlib.util.spec_from_file_location(
        "behnevis_questions", ROOT / "tools" / "behnevis_questions.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _entry(book: int, corpus: int, development: int) -> dict[str, Any]:
    return {
        "options": {
            "proposal": "joined",
            "proposal_book": {"n": book, "examples": ["Be man"][:book]},
            "proposal_corpus": {"n": corpus, "examples": []},
        },
        "gold": {"c_pronoun_apart": {"development": development, "held_out": 0}},
    }


def test_a_moved_count_and_a_new_question_are_reported():
    tool = _tool()
    found = tool.changes(
        {"L58": _entry(1, 0, 2)}, {"L58": _entry(2, 0, 2), "L59": _entry(5, 0, 5)}
    )
    assert any(line.startswith("L58 proposal_book: 1") for line in found)
    assert "L59: new" in found
    assert tool.changes({"L58": _entry(1, 0, 2)}, {"L58": _entry(1, 0, 2)}) == []


def test_a_question_whose_difference_is_fixed_is_named():
    tool = _tool()
    assert tool.gone({"L58": _entry(1, 0, 2)}) == []
    assert tool.gone({"L58": _entry(1, 0, 0)})[0].startswith("L58:")


def test_a_count_must_stand_in_the_persian_as_a_word_or_in_digits():
    tool = _tool()
    assert tool.stated(1, "یک واژه از نمونه‌ها")
    assert tool.stated(0, "هیچ واژه‌ای")
    assert tool.stated(22, "۲۲ واژه")
    assert not tool.stated(1, "نزدیک به نمونه")  # inside a word does not count
    question = {
        "reference": "L58",
        "question_fa": "این قاعده یک واژه را دگرگون می‌کند.",
        "choices": [{"text_fa": "پیوسته"}],
    }
    assert tool.unstated([question], {"L58": _entry(1, 0, 2)}) == []
    assert tool.unstated([question], {"L58": _entry(3, 0, 2)}) == [
        "L58: the Persian does not state proposal_book = 3"
    ]


def test_the_record_covers_every_counted_question_and_matches_its_persian():
    tool = _tool()
    record = yaml.safe_load(tool.RECORD.read_text(encoding="utf-8"))
    questions = yaml.safe_load(tool.QUESTIONS.read_text(encoding="utf-8"))["questions"]
    references = {q["reference"] for q in questions}
    assert set(record) == set(tool.CAUSES) <= references
    assert tool.unstated(questions, record) == []
