"""Versions of the linguist's rule documents, compared by rule number.

The linguist sharpens the word-formation rules continuously and sends the whole
.docx again each time. Since 2026-12-03 (DECISIONS) **a rule's number is
fixed**: it is never reused or renumbered, a new rule takes the next free
number, and a dropped rule stays on record as dropped. That makes the number
the rule's identity, and a new version can be read as a list of changes
against the one before instead of being transcribed from scratch.

* :mod:`.read` transcribes a version's three tables verbatim, in the shape of
  ``rules/affix_source_rows.json``, and turns rows into :class:`.read.Rule`;
* :mod:`.diff` matches the rules of two versions by number and sorts every
  rule into one kind of change;
* :mod:`.merge` imports the new and changed rules into the stored
  transcription and teaches the row map (``rules/affix_rows.yaml``) what
  changed;
* :mod:`.report_fa` writes the change list for the linguist, in Persian, and
  :mod:`.report_de` the summary for the project lead, in German;
  :mod:`.persian` holds what both Persian lists share;
* :mod:`.realign` explains a version written before the numbers were fixed
  (2026-12-02), matched by content: every rule keeps its fixed number;
* :mod:`.behnevis` and :mod:`.behnevis_report` do the same for the Behnevis
  book: its numbered writing rules by number, its text by paragraph, its
  tables by cell (``tools/diff_behnevis_document.py``).

Nothing here interprets a cell. **Renumbering is never accepted silently**:
the same content under another number, or a number that now carries another
rule, stops an import until a person decides. The command is
``tools/diff_rule_document.py``; the process is in docs/RULE_PACK.md
§ Document versions.
"""
