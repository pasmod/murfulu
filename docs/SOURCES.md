# Sources

The project archive lives in Google Drive at
`Geteilte Ablagen/Projekte/Morphology`. This is an index of what is there and
what each file is good for. All of it was read on 2026-08-11.

**The archive is private, and none of its files is in this repository.** The
rule documents are transcribed into `rules/source_rows.json`,
`rules/stem_source_rows.json` and (since 2026-11-19)
`rules/affix_source_rows.json`; no other file from the archive is copied here.

## The rule material (most important)

| File | What it is |
|---|---|
| `Dasturhāye Vāžesāzi az Kārbonhā.docx` | **The core asset until 2026-11-19, and still the glide table's source.** The full grammar: new terminology, verb categories, and ~200 word-formation rules in tables (from stems; from nouns/adjectives/adverbs; glide rules; conjugation table) |
| `Forschung/Wortbildungsregeln/دستورهای_واژه‌سازی_نسخه_۳_…_۲۰۲۶۱۱۱۹.docx` (the linguist's, sent as `Dasturhāyeé Vāžesāzi.docx`; filed 2026-12-03) | **The corrected word-formation rules**, which replace the August grammar's two rule tables: three tables only (prefixes, suffixes, formations without an affix), numbered 1–229 by the linguist, verb-stem and nominal rules mixed. No glides, no stem rules, no theory. sha256 `f74bd9ade88f…`. Transcribed into `rules/affix_source_rows.json`; its draft of 2026-11-18 (`Dasturhāyé Vāžesāzi.docx`) is superseded and was not imported |
| `Forschung/قواعد_مصدر_و_لاتین‌نویسی_..._۲۰۲۶۰۵۱۴.docx` | **The stem-rules file.** Stem rules 1–9 with exception lists, plus the Latin alphabet table (the later, canonical convention). This is what karbon implements, and the source for rule family `S` |

## Versioned rule documents (since 2026-12-03)

Each version of the linguist's rule documents is filed as a copy of its own,
with its version number and date in the file name, and never overwritten,
moved or deleted (DECISIONS 2026-12-03). One folder per document family, each
with a `Versionsregister.md` (in German): version, date of the document, day
received, sha256, what it replaces, which rule-pack release uses it. The
repository's side of the same register is `rules/document_versions.yaml`.

| Folder | What it holds (2026-12-03) |
|---|---|
| `Forschung/Wortbildungsregeln/` | The word-formation rules, numbered by the project in the order received: نسخه ۱ (2026-08-07, the August grammar, a copy of the archive's `Dasturhāye Vāžesāzi az Kārbonhā.docx`), نسخه ۲ (2026-11-18, the unnumbered draft), نسخه ۳ (2026-11-19, the first numbered version, in use), نسخه ۴ (2026-12-02, sent as `Dasturhāyeé Vāžesāzi.docx`, sha256 `ade0d17bb8f2…`; written before the numbers were fixed, so compared by content, not yet imported). Also the change lists from 2 to 3 (`Änderungsliste_نسخه_۲_به_۳.docx`, in Persian, with a German summary), the first test of the comparison, and from 3 to 4 (`Änderungsliste_نسخه_۳_به_۴.docx`). **نسخه ۵** (2026-12-10) is the word-formation part of the Behnevis book «نسخه ۲», filed here as `دستورهای_واژه‌سازی_نسخه_۵_در_بهنویسی_فارسی_نسخه_۲_…_۲۰۲۶۱۲۱۰.docx` (the whole book, sha256 `0ba3b29a2533…`; the elided part of the name is the linguist's), with a German summary of the change from 4 to 5 |
| `Forschung/Behnevis-Regeln/` | The Behnevis transcription rules. ویرایش ۸ (2026-10-07, the linguist's own number; a copy of the file below) is a list of edits to single rules, not the rules in full; versions 1–7 are not in the archive. From 2026-12-02 the document is a whole book, «Behnevisié Fārsi», and from 2026-12-03 the linguist numbers its versions: «نسخه ۱» (2026-12-03 17:19, sent as `Behnevisié Fārsi-1.docx`, sha256 `47535957327…`, 27 writing rules under 26 numbers, 3 written twice; the project's version 12). The three drafts before it are «پیش‌نویس ۱–۳», the project's versions 9–11: 2026-12-02 03:26 (sent as `Farsi, Behnevis.docx`, sha256 `c8b0fc64763e…`, 21 writing rules), 2026-12-02 13:23 (`d5ca2929efdf…`, 24) and 2026-12-03 10:36 (`e151b1f3ddc2…`); the last two were both sent as `Behnevisié Fārsi.docx` and are told apart by content and creation date. File names use the linguist's labels (the drafts' copies were renamed from «نسخه_۹–۱۱» on 2026-12-03). With the change lists between them (`Änderungsliste_پیش‌نویس_…`, Persian, with German summaries) and the sample texts in automatic Behnevis after version 1 (`بهنویسی_نسخه_۱_روی_نمونه‌متن‌ها_۲۰۲۶۱۲۰۳.docx`, and the evening's `بهنویسی_نسخه_۱_روی_نمونه‌های_کتاب_و_نمونه‌متن‌ها_۲۰۲۶۱۲۰۳.docx`, which opens with the linguist's own examples beside the system's lines; each with a German summary). **«نسخه ۲»** (2026-12-10 09:29, sent as `Behnevisié Fārsi-2. 10.12.2026.docx`, sha256 `0ba3b29a2533…`; the project's version 13) is one book for script, punctuation and word formation, filed as `بهنویسی_فارسی_نسخه_۲_…_۲۰۲۶۱۲۱۰.docx` (the elided part is the linguist's name); with it the Daneshnameh sample, ten pages with a Latin made with an AI model (`دانشنامه_علائی_ده_صفحه_نمونه_بهنویس_هوش_مصنوعی_۲۰۲۶۱۲۱۰.docx`, sha256 `f65c18c112a7…`, imported into `rules/behnevis_second_reading.yaml`; a second reading, not a reference) |

The originals stay where they were; the folders hold copies.

## Concept and rationale

| File | What it is |
|---|---|
| `Konzept/درآمد_پروژه.docx` | The clearest statement of *why*. The *tonoknā* / *Lichtung* example, the *zibānā* argument, the earlier Latin convention, Behnevis alphabet table |
| `Konzept/هوش_مصنوعی_..._تکمیل‌شده.docx` | Three classes of rule (documented / proposed / undiscovered), why a corpus + morpheme search engine is the prerequisite for all three, four project phases |
| `Konzept/Wortbildung-und-sprachliche-Generativitaet-im-Persischen.docx` | German-language academic framing (Heidegger, Gadamer). Four modules: corpus, morphology, semantics, generativity |
| `Konzept/نگرش_واژه‌سازانه_….rtf` (the linguist's) | The *barresidan* case study — how one prefix (*bar-*) can be given a new, deliberately constructed meaning |

## Team communication and funding

The archive also holds the team's protocols, voice messages and funding
papers. They are private and are not indexed here.

## Added between 2026-10 and 2026-11 (indexed 2026-11-12)

Filed into the archive on 2026-11-12. Names in file names are shortened to «…»
and the role given instead, as above; the funding papers and the team's
roadmap filed at the same time are private and not indexed.

| File | What it is |
|---|---|
| `Daten/karbon_1.3.2_Wortbank_20261111.zip` | karbon 1.3.2's word bank as the karbon maintainer exported it: one TSV and one JSON per word-bank group, and `all.tsv`. murfulu reads the same data from karbon's release wheel (`tools/fetch_lexicon.py`, `data/README.md`) |
| `Forschung/بانک_واژگان_گروه‌ها_…_۲۰۲۶۱۱۰۹.docx` (the linguist's) | **The word bank's twelve groups and their names**, the source of `rules/bank_groups.yaml` and of پیشین‌کاربن / کنون‌کاربن |
| `Forschung/گردآوری_گروه‌های_واژه_…_۲۰۲۶۱۰۲۱.docx` (the linguist's) | The first gathering of the new word groups, where جانام and پیش‌واژه appear as his own terms (L17, L17b) |
| `Forschung/واج‌نویسی_ویرایش_۸_…_۲۰۲۶۱۰۰۷.docx` (the linguist's) | The Behnevis transcription rules, version 8: edits to single rules of an earlier version. Copied into `Forschung/Behnevis-Regeln/` on 2026-12-03 |
| `Forschung/پاسخ_به_پیشنهادهای_واج‌نویسی_…_۲۰۲۶۱۰۱۱.docx` (the linguist's) | His answers to the proposals on the transcription rules |
| `Forschung/پاسخ_پرسش‌های_دستور_ده_…_۲۰۲۶۱۰۱۹.docx` (the linguist's) | His answers to the questions on rule set 10 |
| `Forschung/واج‌نویسی_اسم_و_صفت_مرکب_…_۲۰۲۶۱۰۲۲.docx` (the linguist's) | How compound nouns and compound adjectives are transcribed |
| `Forschung/Quellen/واژه‌نامه_پارسی_سره_کزازی_۱۳۹۰.pdf`, `…_OCR.txt` | Kazzazi's dictionary of pure Persian (edition 1390), scan and OCR text |
| `Forschung/Quellen/Noor_Texte_۲۰۲۶۱۰۲۸/` | Classical texts from the Noor digital library as HTML: logic in three files (one of them a repaired extract), Bal'ami in two volumes, Avicenna, and an index page |
| `Konzept/توانمندسازی_فارسی_در_زایایی_ارائه_…_۲۰۲۶۰۶۰۴.pptx` (the linguist's) | His presentation on enabling Persian's word-making (June 2026) |
| `Konzept/Projektbeschreibung_Murfulu_DE.docx` | The project description in German |
| `Konzept/فارسی_ممکن_…_۲۰۲۶۱۰۱۹.pdf` (the project lead's) | The essay «فارسی ممکن» — the Persian that is possible |

## Research notes

| File | What it is |
|---|---|
| `Forschung/Persian-Open-Corpora-Reference.md` | Map of every open Persian corpus with sizes and licences. Read this before starting corpus work |
| `Forschung/Persian-NLP-Tooling-Reference.md` | Persian NLP tools and models, what each is good for |
| `Forschung/Publikationen/2026_GLEMM_*.pdf` | Multilingual derivational-morphology dataset, 7 European languages, CC-BY-4.0. Closest existing thing to our rule base |
| `Forschung/Publikationen/2026_A Computational Approach to Language Contact*.pdf` | Probing ParsBERT for traces of language contact in Persian |

## Code

| Repo | What it is |
|---|---|
| `~/code/karbon` (`kp-multiverse/karbon`) | Persian → Latin engine, Dehkhoda lexicon, stem derivation, OOV resolver, review web app. See FINDINGS.md |
| `~/Code/mosaic/murfulu` | **Earlier prototype**, April–May 2026. Pipeline, FastAPI backend, React frontend, Postgres. Holds the nine stem rules already seeded, 19 hand-picked derivation rules, and corpus fetchers for Ganjoor, Wikisource and Miras. Read the fetchers before writing PLAN task 4.2. Its rule ids contain a person's name and cannot be reused |
