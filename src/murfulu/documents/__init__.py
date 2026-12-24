"""A Word-like document inside the questions section: its shape and its text.

The linguist reads and writes some of what we ask him as one running document,
with tables and answer boxes, instead of one question at a time. This package
owns what such a document *is* and what can be done with it without a database:

* :mod:`~murfulu.documents.schema` — the allowlist every stored document has
  passed;
* :mod:`~murfulu.documents.text` — which stretches of a line are Latin, which
  way a paragraph runs, and a document read as a list of places;
* :mod:`~murfulu.documents.merge` — two people's versions of one text brought
  together without losing either;
* :mod:`~murfulu.documents.from_docx`, :mod:`~murfulu.documents.to_docx`,
  :mod:`~murfulu.documents.to_markdown` — in from Word and out again;
* :mod:`~murfulu.documents.fidelity` — the proof that nothing was lost on the
  way in;
* :mod:`~murfulu.documents.changes` — what was written, against the original.

Storing it is :mod:`murfulu.db.documents`. No document's text is ever in this
repository: it lives in the store and in the file it was loaded from.
"""
