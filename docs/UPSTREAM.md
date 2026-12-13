# Things that belong in karbon

**A running register, not a plan.** [OWNERSHIP.md](OWNERSHIP.md) draws the line
between the two repositories. This file collects the concrete items that fall
on karbon's side, so they can be sent as pull requests in batches instead of
being remembered one at a time.

Three kinds of item, and they need different handling:

**A — a fault in karbon's data.** We work around nothing; the wrong value is
carried exactly as karbon has it. Fix belongs upstream.

**B — something karbon is missing.** Not wrong, just absent. An extension.

**C — built here because we could not wait.** It works, it is tested, and it
should eventually move to karbon so it is not implemented twice.

Every item states what was measured, so a pull request can quote a number
rather than an impression.

## Re-checked against karbon 1.3.2 (2026-11-12)

karbon 1.3.2 (`lexicon-20261111`) is the linguist's final word bank. What it
settled of this register, and what the import turned up. The new items are
drafted as issues for the karbon maintainer, to be sent on the project lead's
word; the full measurement is in `data/compare-v14-v15.md`.

**Settled upstream.** A12 — no ـواره entry reads `-uāre` any more; the 16
found on 2026-11-10 are `-vāre` now. Three ـواره endings are still odd in
another way: کهواره `Kahvārh`, مهواره `Mahvārh`, درواره `Dorvārre`. B4 — آزردن
reads آزار and گسیختن گسل (the رُفتن reading is still missing, so that addition
stays). که as the conjunction is a row of its own (`ke`, پیوند‌واژه) beside the
adjective `keh`.

**B7, in part.** چرا (`čerā` پیوند‌واژه, `Čarā` کارنام), چون (`čun`,
پیش‌واژه + پیوند‌واژه) and بر (`bar`, پسوند + پیش‌واژه; `bar`/`bor`, کاربهر) are
headwords now. What B7 asked for is still missing: بَر the fruit as a نام, and
چرا and چون as چون‌واژه, which N-097 and N-095 need for چرایی and چونی.

**A13. Readings that lost a vowel between the releases.** آذر 3170, reviewed,
«آتش», `Āzar` → `Āzr`; بالشک 42861 `Bālešk` → `Bālšk`; آب‌بخش 2856 `ābabxš` →
`ābbabxš`. Found by spot checks, not by a full search.

**A14. 56 readings end in three consonants, 34 of them reviewed**, most
unchanged since 1.2.0: خرفسر `Xarafsr`, زبرک `Zabrk`, گوسفنددزد `gusfandodzd`,
تیزآهنگ `tizāhng`, پوست‌تخت `Pustatxt`. In the compounds the second part's
vowel has moved into the joint.

**A15. Five ـنیوش compounds are read `-niyvš`** (عذرنیوش `ozrniyvš`,
مدح‌نیوش `madhniyvš`, نصیحت‌نیوش، باطل‌نیوش، ثنانیوش), where the ten others read
the present stem of نیوشیدن correctly, *-niyuš*. All five are filed وام‌واژه,
so out of word formation, but shown in the word bank.

**A17. Three verb forms are filed as کارنام, and claim the verb's corpus
counts.** بود 59840 `Bud`, شد 63673 `Šod` (both «مص مرخم») and نیست 66662
`Nist` («فعل… نه هست»). In corpus v15 they newly link the verb forms *was*,
*became* and *is not* — 143,873, 100,612 and 81,302 occurrences — to a
کارنام, the way که did in v13 (data/compare-v14-v15.md).

**A16. آموزگار and its own derivative disagree.** آموزگار was `āmuzgār` in 1.2.0
and is `āmuzegār`; آموزگاری, new and reviewed, is `Āmuzgāri`, as the grammar's
example for N-095 writes it.

**B8. رخ «چهره» is not a headword.** The only row is 68742 `rex`, صوت,
unreviewed; رخسار `Roxsār` is there, so N-053's example cannot be rebuilt
from its base.

**Two questions rather than faults.** Three function words carry the ezafe in
the headword reading (بهر `bahré`, ازآن `azāné`, بی ز `bizé`). And a row in
two groups carries one case: چشم 5692 is نام **and** صوت and reads `češm`,
where a نام is capitalised.

---

## A — faults in karbon's data

### A1. Two transcription patterns read a vowel as a consonant

Measured 2026-08-11 against snapshot `lexicon-20260808`. Full detail in
[LEXICON_ANALYSIS.md](LEXICON_ANALYSIS.md) §4 and §4b.

| fault | primary readings | variant readings | example |
|---|---|---|---|
| **و read as `v`** where it is a vowel | 71 | 16 | ازدودن → *ozdvdan*, should be *ozdudan* |
| **ه read as `h`** where it is a vowel | 22 | 12 | چمچه‌ساز → *čomčhsāz*, should be *čomčesāz* |
| both in one word | 3 | 2 | خندهٔ دندان‌نمای → *xandahdndānnmāye* |

The ه one was **not previously recorded** — §4 named only the و pattern. Both
are single mechanical patterns and should be cheap to fix at source.

Detection used here: four or more consonants in a row. 215 primary readings
trip it, of 45,579.

### A2. 76 broken readings carry no `needs_review` flag

Of the 215 suspect primary readings, 139 are flagged. The other **76 are
invisible downstream** — nothing consuming the lexicon can tell they are
doubtful. Flagging them costs nothing and is worth more than fixing them.

### A2b. بلند is read two ways and the snapshot contradicts itself about which

Measured against `lexicon-20260808`. بلند has two readings: **`Baland`**,
filed اسم ذات, `needs_review = 1`, confidence 0.4; and **`boland`**, filed
صفت, clean, confidence 1.0. The same snapshot spells سربلند **`sarboland`** —
so it uses one reading in the compound and offers the other as the primary.

This is A2's point with a name on it: the flag is there and it is right, and
the compound is the evidence that settles which reading the dictionary itself
believes. **Worth stating as a fault only if the primary is meant to be the
trusted one** — if the row order carries no such claim, this is ours to
handle, and it now is: readings are ordered on the flag before they reach a
screen (DECISIONS, session 10).

**What it costs, measured 2026-08-17 so a pull request can quote it.** The two
readings do not build the same amount of Persian: *Baland*, the flagged one,
builds **2,335 words** at two steps and *boland*, the clean one, builds **498**.
So whichever reading is right, **2,335 built words currently hang off the
reading karbon itself doubts** — which is what makes this worth a maintainer's
attention rather than only ours. Also now question L19 for the linguist, because
which reading is right is his and not the maintainer's.

### A2c. karbon's own `notes` marker knows something `needs_review` does not

Measured 2026-08-13 (session 10). karbon writes provenance markers into
`notes`, and one of them is **`[v7:badbracket]` — 335 rows** where it knows the
Dehkhoda bracket it read was not diacritics at all. The bracket values in
those rows are plainly wrong: آب has `دریای چین`, آبادان has `هری`, آب‌چین has
`مرا` — definitions and place names where a harakat should be.

**60 of the 335 carry no `needs_review` flag.** آب‌انبار is one: bracket
`اَمْ`, marked badbracket, and served at `confidence = 1.0` with the flag
clear.

This is **A2 with a second signal attached**. A2 asks for 76 unflagged suspect
readings to be flagged; this says karbon already computes an independent
reason to doubt 335 rows and does not fold it into the flag that consumers
read. Cheapest possible fix upstream: set `needs_review` where a badbracket
marker exists.

**We had never read `notes` at all** — see B5 — so this was invisible from
here until the columns were listed.

### A3. A base and its own derived entries are read from different stems

Measured 2026-08-11 against snapshot `lexicon-20260808`, while building the
pass that says which rule formed which corpus word.

The clearest case is پهن:

| entry | reading |
|---|---|
| پهن (the base, صفت) | **`pen`** |
| پهنا | `Pahnā` |
| پهنه | `Pahane` / `Pahne` |
| پهناور | `pahnāvar` |

Three derived entries start *pahn-*; the base they are built on does not, and
it carries **no `needs_review` flag**. There is no `pahn` reading anywhere in
the snapshot.

Counted across the whole lexicon: **2,437 bases whose own longer entry starts
from a different Latin stem, 1,964 of them unflagged.**

**Not all 2,437 are faults**, and the list should be triaged before any of it
is applied. A sample shows at least three causes mixed together: the ه-as-`h`
fault already recorded in A1 (آبله = `Ābele` but آبله‌دار = `ābelahdār`);
ordinary vowel reduction inside compounds, which may well be correct; and
plain inconsistency like پهن.

**Why it matters here.** We build a derived word from the base's reading. If
the base is read `pen`, we build *Penā* while the corpus and the lexicon both
have *Pahnā* — so a real Persian word (141 occurrences in 126 poems) cannot be
shown to have been formed by the rule that forms it. It is one reason only
**1,573 of 24,161** attested generated forms could be confirmed.

The unflagged 1,964 are the useful part of this: flagging them costs nothing
and would let every consumer see that the reading is doubtful.

### A4. Diacritics are stripped in karbon but kept in the source document

karbon's stem-exception list writes رشتن، سفتن، گزیدن، رفتن. The source
document writes رِشتن، سُفتن، گُزیدن، رُفتن. Neither is wrong, but **any match
between karbon, the source and the lexicon must strip diacritics first**, or
four verbs silently fail to line up. Worth stating in karbon's own docs.

### A7. Three transliteration faults, found by compounding through the lexicon

Surfaced 2026-08-14 by the coining experiment, which read them off the API
rather than out of the database.

| word | karbon writes | expected |
|---|---|---|
| راه | `Rae` | `Rāh` |
| خودآگاه | `xodāgāe` | `xodāgāh` |
| این | `Ein` | `in` |

The first two are one pattern: **a final `-āh` is read as `-āe`.** The third is
separate and turns a demonstrative into what looks like a German diphthong.

**And one that leaks into built words rather than only being displayed.**
زیستن's present stem is stored with Latin `zi` and Persian **`زیه`** — the two
disagree — so every compound built on it carries the wrong Persian:
`/compound?word=جا&partner=زیستن` returns `jāzi` spelled **جازیه**. A Latin
form and a Persian spelling that disagree produce a word that is right in one
alphabet and wrong in the other, and Murfulu serves both.

Measured against A1's pattern faults: this is the same class and was missed
because nothing had ever joined a stem's Persian to another word's Persian
until the compounding route existed.

### A5. Eleven Latin fields carry a letter from another alphabet

Measured 2026-08-13 against snapshot `lexicon-20260808`, over all 45,579
active rows. Every character in `phonemic`, `past_stem_lat` and
`present_stem_lat` was checked against the Behnevis alphabet. Eleven fields
on eleven rows hold a character that **looks** like a Behnevis letter and is
not one.

| row | field | written | should be | the intruder |
|---|---|---|---|---|
| سپردن | `present_stem_lat` | `sepοr` | `sepor` | Greek omicron |
| چول | `phonemic` | `čοl` | `čol` | Greek omicron |
| خوک‌خور | `phonemic` | `xukxοr` | `xukxor` | Greek omicron |
| خویله | `phonemic` | `xοile` | `xoile` | Greek omicron |
| کو | `phonemic` | `kaο` | `kao` | Greek omicron |
| نو | `phonemic` | `nο` | `no` | Greek omicron |
| پایون | `phonemic` | `Pāyοn` | `Pāyon` | Greek omicron |
| اسور | `phonemic` | `Αsur` | `Asur` | Greek capital alpha |
| افسور | `phonemic` | `Αfsur` | `Afsur` | Greek capital alpha |
| کوشیدن | `past_stem_lat` | `koúšid` | `koušid` | u with acute |
| تباهیدن | `phonemic` | `tabāhهdan` | `tabāhidan` | Arabic **ه** |

`phonemic_variants` repeats each one, so the two columns agree and neither
can be used to correct the other.

**سپردن is the expensive one, because a stem is not one word.** *sepor* is
the present stem of an ordinary and productive verb, so the intruder is
copied into everything built on it: **2,582 forms in the generated index
carry the omicron**, and 10 more carry the alpha. None of them can be typed,
searched or matched against the corpus, and on screen they are indis­tin­guish­able
from a correct form.

A one-character replacement upstream fixes all eleven and clears 2,592
generated forms with them. Worth a validator in karbon's own ingest as well:
the Behnevis alphabet is a closed set, so a character outside it is always a
fault and never a judgement.

**Repaired locally 2026-08-13, and deliberately not as an override.**
`murfulu/lexicon/behnevis.py` maps the look-alikes back as readings are read.
An override records a value this project *believes differently* and is
unconfirmed until the linguist rules; nobody believes a Greek omicron, so
this is not that kind of act — and the override machinery would not take it
anyway, since its correctable fields are the four stems and `phonemic` is
identity.

**Only look-alikes are repaired.** تباهیدن is written `tabāhهdan`, and an ه
does not look like anything in particular, so what was meant is a guess. That
reading is left exactly as the snapshot has it and flagged `needs_review`
instead. The repair goes away when the fix lands upstream.

### A6. The اسم معنی class carries function words. Asking, not asserting

**A second reason to ask, found 2026-08-14 by building the compounding route.**
سخن is filed اسم معنی, which this project maps to `karnam`, and every slot
compounding rule takes a `nām`. So **سخن can form no compound at all** — while
سخندان, سخنور and سخنگو are ordinary Persian and the corpus has سخندان in 199
poems. Whatever the right answer is, the class as it stands makes the
commonest compounding noun in classical poetry incapable of compounding.

Measured against the same route: دل, filed اسم ذات → `nam`, builds 4,652
compounds of which the corpus has 220.

**This is a question for the maintainer, not a fault we are claiming.** The
category comes from Dehkhoda and a dictionary's part-of-speech field is a
judgement, so it is reported as measured and nothing here is filtered.

**Measured across the whole class, 2026-08-17.** It is not only سخن: **1,949
readings are a kārnām and not a nām**, and every one of them is shut out of
every slot compounding rule. Three of سخن's own compounds are ordinary Persian
and the corpus has all three — سخندان **199 documents**, سخنور **178**, سخنگو
**121**.

**And a caution about the wider number, because it would otherwise be quoted.**
We tried to measure the whole class against the whole corpus — every kārnām
against every present stem — and **the result is not usable**: it reports 1,781
"attested" forms whose top rows are روزگار read as روز + گار and بهاران read as
بها + ران, which are not compounds at all. Short strings collide. The three rows
above were checked by hand; the aggregate is not evidence and is recorded here
only so nobody re-derives it and believes it. The same question is L18 for the
linguist, from the rules' side rather than the dictionary's.

Murfulu maps the lexicon's `اسم معنی` onto its own `karnam`, and the search
query `type:karnam` is one of the four examples on the app's home screen. It
returns 1,074 words. Sorted by how often the corpus writes them, the top
twenty include:

| word | what it is | occurrences |
|---|---|---|
| **را** | the object marker, a postposition | 393,813 |
| **گر** | *if* — a conjunction | 71,424 |
| **مرا** | *me* — a pronoun already carrying را | 59,418 |
| **خوش** | an adjective | 22,006 |
| **پنج** | *five* — a numeral | 2,663 |

So the second row a reader sees after clicking the example chip is را. The
other fifteen are ordinary nouns and read correctly.

**Question:** is `اسم معنی` meant as a word class at all here, or is it a
default for rows whose class was never decided? If the second, a value
meaning *undecided* would let both repositories tell the two apart. Nothing
downstream can do so today.

---

### A8. وشتن's present stem is ور, and it makes a noun compound out of a suffix

**Measured 2026-08-18** on `data/lexicon-20260808.sqlite`.

Row 1916: `وشتن / وشت / ور`, `rule_applied 8`, `stem_rule 34`, `confidence 1.0`,
`needs_review 0`, no definition preview. The present stem **ور** is the same
letters as the suffix **-var** (`rules/affix_spellings.yaml`, N-080 *nām +
-var → barnām*, *dānešvar*). So every noun in the lexicon compounds with it
through V-078/V-079, and دست + ور arrives as a verb compound reading *dastvar*
— where the reading a Persian speaker gives دستور is دست + the possessing
suffix, and the corpus's 970 poems for that spelling are the vizier.

**The general shape, measured over the whole snapshot:** of 3,232 verbs with
both stems, **25 have a present stem spelled exactly like a suffix in the
pack** — مان ×5 (ماندن، مانستن، مانیدن), کار ×3 (کاریدن، کاشتن، کشتن), آسا ×2,
دان ×2, ستان ×2, ش ×2, تر ×2, and one each for چه، زار، گار، گر، وار، ور.

Two separable questions for karbon: whether وشتن's present stem is ور at all
(rule 8 produced it mechanically), and whether a stem that collides with a
productive suffix should carry a flag. The first is a data fault if the stem is
wrong; the second is B-shaped. Nothing is worked around here — the value is
carried exactly as karbon has it.

### A18. 447 readings carry another entry's own reading as their second reading

**Measured 2026-11-21** on `lexicon-20261111` (karbon 1.3.2): of 57,944
readings, 1,703 spellings have more than one entry, and **447 readings in 372
spellings** list as a `phonemic_variants` value the primary reading of another
entry with the same letters (compared without case). دل: *Dal* (11452/11453,
a tree in the Hamadan dialect) and *Dol* (11455, an ailment) both list *Del*,
which is 11456, the heart. Others: جنگ *Jong* (a young camel) → *Jang* (war);
سر *Sor* (rice wine) → *Sar*; خرد *Xerad* → *Xard*; گرد *Gerd* and *gord* →
*gard*; شکر *Šokor* (hedgehog) → *Šekar*, which is also where sugar's only
reading lives (see B11).

Built from, each such variant filed the other entry's words under the wrong
headword — the compound page for دل built 9,370 forms on the tree instead of
4,685. **Built here as a stopgap (C-shaped)**: `compounding.own_readings`
drops the borrowed variant on the compound page (DECISIONS 2026-11-21). The
fix belongs in karbon: a variant that is a sibling entry's own reading is
either that entry or a merge artefact, and should not be listed on both.

## B — gaps in karbon

### B1. نهفتن has no present stem

The stem document writes ؟ and karbon leaves the verb out of its exception
list rather than guess — the right call. But the verb then has no stems at
all. Needs the linguist, then a karbon PR. Also OPEN_QUESTIONS item I.

### B2. Common words missing from the lexicon

Found while measuring corpus coverage. These are written thousands of times in
classical poetry and have no lexicon entry, so their reading cannot be
confirmed:

| word | occurrences in Ganjoor |
|---|---|
| گفتار | 4,813 |
| رفتار | 1,206 |
| روش | 1,029 |
| رونده | 360 |

نویسنده and بینا are absent too. The full list is producible: it is the
unlinked spellings from the link pass, sorted by frequency
(`LinkResult.biggest_gaps()`).

**This is the single most useful thing we can send upstream.** It is derived
from real usage, ranked by how much it matters, and every entry added closes a
measurable gap.

**Four more, found 2026-08-14 by watching what a caller actually reached for.**
Two language models were given the same word-coining questions and the bases
they picked were checked against the lexicon. These are not rare words:

| word | | poems | in the lexicon |
|---|---|---|---|
| نزدیک | near | **4,609** | **no reading** |
| دانش | knowledge | **3,136** | **absent** |
| نابود | annihilated | 330 | yes, `barnam` |
| کتاب | book | — | **absent** |

نزدیک is one of the commonest adjectives in the language and the corpus writes
it 4,609 times with no reading behind it. **کتاب is the sharper one**: the
source grammar's own examples for two of its rules are *Ketābé u* and
*Ketābí*, so the rule pack cites a word the lexicon does not hold. Since
2026-12-05 it is also the first example of his rule 226 (L28), *Ketābxāne*,
which the compound screen therefore cannot build from کتاب and خانه.

**And the reason this matters more than the raw gap count:** a caller choosing
a base by *meaning* — which is what any word-coining tool does — reaches for
exactly these, and gets a 404.

**The list is smaller and better than it was, measured 2026-08-13 on corpus
v3.** The homograph pass (PLAN 6.5) puts a semantic check on every claim, and
the proposals fall from 10,877 to **9,716**: **1,331 spellings are dropped
because every rule that could have built them is doubted**, and 527 more keep
some rules and lose others. Those are words like شاهدان — real Persian, but
not what our rule said made them — so sending them would have asked the
lexicon to confirm a derivation we have measured against. What is left is the
same request with the weakest entries taken out of it.

**Now producible with a derivation attached.** The affix pass
(`murfulu/search/backfill.py`) keeps a `proposed` list: **10,877 corpus
spellings that our rules can build and that no lexicon entry confirms.** Each
carries the rule and affix that would form it, so the request upstream is not
"please add گفتار" but "گفتار occurs 4,813 times and is *goft* + *-ār* by rule
V-010". The list is raw and needs ranking by frequency before it is sent —
its tail includes single letters and degenerate forms.

### B2b. The gap list is inflated by inflection, and can be cleaned before it is sent

Measured 2026-08-13 (session 10), `tools/measure_inflection.py`. B2 above
proposes sending karbon the unlinked corpus spellings ranked by frequency.
**48,039 of the 409,916 spellings — 11.7% — are not missing headwords at
all.** They read as an **inflection** of something karbon already holds:
رفتی on رفت, کتاب‌ها on کتاب, نمی‌رفت on رفت.

| | spellings | occurrences |
|---|---|---|
| karbon has a reading | 16,714 | 11,644,767 |
| a verb stem karbon carries | 1,082 | 1,491,886 |
| **an inflection of one of those** | **48,039** | **3,211,202** |
| nothing we can account for | 344,081 | 9,149,334 |

**So a gap list sent raw would ask karbon to add tens of thousands of
conjugated verbs and plurals to a headword dictionary**, which is not what a
headword dictionary is for — the same mistake B3 warns about with function
words, at forty times the size.

**How trustworthy the filter is, measured rather than claimed.** Run over
karbon's own 43,225 headwords — every one a word by definition — the analyser
reads **3,262 of them, 7.5%,** as an inflection anyway. Per pattern that
ranges from **0.0%** for the `‌های` plural to **20.2%** for the Arabic `-ون`,
so a cleaned list should drop only what the safe patterns catch. **None of
this is a fault in karbon**; it is our list that would have been wrong.

### B2c. The cleaned list, and why it is still not sendable

**Built 2026-08-15 (PLAN 9.4), `tools/clean_gap_list.py`.** B2b said the gap
list is inflated by inflection and can be cleaned before it is sent. It now is,
against corpus v9, and the counts reproduce B2b's exactly:

| | spellings |
|---|---|
| unlinked corpus spellings, before | **392,120** |
| inflections of something karbon holds, removed | **48,039** (11.7%) |
| **after** | **344,081** |

**Which inflections come off is measured, not chosen.** Every karbon headword
is a word by definition, so a headword the analyser strips down to another
headword is a false positive; each pattern's error rate is measured on all
43,225 of them. Only patterns at or under a stated ceiling may remove anything,
the tool prints what other ceilings would have cost — at 0% it drops 9,300, at
1% 38,199, at 5% and above 48,039 — and **every dropped row is written out with
the pattern, the base and that pattern's error rate**, so the filter can be
argued with rather than trusted.

**It is still not ready to send, and the reason is B3, not inflection.**

| | |
|---|---|
| **60 of the 100 biggest surviving gaps** | three characters or fewer |
| 32 single-letter spellings | **15.6%** of all kept occurrences |

The head of the list reads و, ز, آن, او, چون, ای, ما, همه, هم, بی — the first
content word is عشق at position 11. Sent like this it asks a headword
dictionary for the hundred function words B3 already agreed are out of scope.
**Decided 2026-08-15 by the project lead: restrict it to the spellings our own
rules can build.** Not a function-word list — "and" is not built from anything,
so it drops out on its own and no list has to be written or maintained.

| | spellings |
|---|---|
| unlinked, before | 392,120 |
| inflections removed | 48,039 |
| our rules can build | **4,519** |
| of those, three characters or fewer | **99** (was 5,681) |

Produced by `tools/clean_gap_list.py --buildable build/affix-map-v9.json`.
**Every row now carries the rules and affixes that would form it**, so the
request is not *please add گفتار* but *گفتار occurs 4,813 times and is goft +
-ār by rule V-010*. The head of the list is ناله, اندیشه, خنده, **زندگی**,
پادشاه — and زندگی, پادشاه, اندیشه and خنده were each checked by hand and are
genuinely absent.

**The known cost, stated rather than hidden.** A borrowed word has no Persian
derivation, so کتاب — B2's sharpest example — is absent from this list as well
as from the lexicon. Those need a separate, shorter ask.

**And they go as issues, not pull requests** — the project lead's call, same
day. Text prepared for all ten in `build/upstream/ISSUES-for-karbon.md`, with
the four attachments beside it.

### B5. Twelve of karbon's twenty-seven columns reach nothing of ours

Measured 2026-08-13 (session 10) by `tools/audit_lexicon_use.py`, which exists
because برنا was not a missing-data fault: karbon held `bornā`, the reading
carried it, the API sent it, and no screen drew it. **Nobody had ever listed
what karbon holds beside what we consume.** The tool is meant to be re-run
against every new snapshot, because a column added upstream is unused by
default.

**This is not a fault list.** Every one of these is karbon doing more than we
asked for. It is our gap, recorded here because the maintainer is the one who
can say what each column means and whether it is safe to lean on.

| column | filled | what is in it |
|---|---|---|
| `vowelized` | **100%** | the headword with harakat — آبادانیدَن |
| `file_path` | 100% | provenance, one path per row |
| `tag` | 96.1% | a **second** grammar notion beside `pos`: اِ, اِ مرکب, ص مرکب, نف مرکب — 7 values |
| `definition_preview` | **96.1%** | **Dehkhoda's own definition**, 43,747 distinct |
| `bracket_raw` | 84.1% | the Dehkhoda diacritics karbon's phonemizer takes |
| `notes` | 50.7% | karbon's own markers — see A2c |
| `subgroup` | 13.1% | a domain: کشاورزی 4,005, جانوران 1,802, موسیقی 182 |
| `transitivity_source` | 3.9% | how transitivity was decided — 5 values |
| `transitivity_confidence` | 3.9% | how sure |
| `rule_applied` | 3.9% | 8 values; distinct from `stem_rule`, which we do read |
| `transitivity_reason` | 3.8% | a Persian sentence giving the reason |
| `stem_group` | 3.8% | 1, 2, 3 — and this is L2's question |

**Three questions for the maintainer**, none of them urgent:

1. **`definition_preview`** — is it fit to show a reader, or is it a raw first
   line that happens to read well in the rows we sampled? It is the single
   most valuable column here: the app can say what a **base** word means for
   96.1% of the lexicon, against the 1.8% of *built* words that carry a
   meaning today.

   **Measured 2026-08-18, and the answer looks like *a raw first line*.** In
   the served v11 index 17,471 word types carry a definition. The longest is
   exactly 200 characters and **9,353 of them (53.5%) sit at 199 or 200** —
   the cut, showing up as a spike. The other 8,118 are whole sentences.

   The worked example is **فنا**. Its `definition_preview` is 90 characters
   and complete: «دارویی است که آن را به فارسی روباه تربک خوانند و به عربی عنب
   الثعلب. (فهرست مخزن الادویه).» — a plant, a medicine. Dehkhoda's own entry
   for فنا opens **«نابودی»**, the Sufi term, and that is plainly the sense in
   use: the corpus has فنا **4,315 times across 3,095 documents and 182
   poets**, in عطار, مولانا, بیدل and جامی. Not one of them means the
   fox-berry.

   So the column is not *the* definition but *a* definition — whichever sense
   happened to be first in the source row. **Two questions rather than one:**
   is there an ordering that could put the principal sense first, and is the
   sense number recoverable at all, so a reader can be told this is one of
   several? `sense_count` already travels with the record and is often > 1,
   which is what makes the current display misleading rather than merely
   partial.
2. **`tag` against `pos`** — two grammar columns, both ~96% full, seven
   values against eight. Which is authoritative, and what is the other for?
3. **`transitivity_source` and `transitivity_reason` carry a person's name**
   in some rows. This repository is to be made public and does not put names
   in code or docs, so those two cannot be shown as they stand. Is the name
   meant to be data, or is it an editing artefact?

### B3. Function words are out of scope, and that should be stated

و, از, که, را, به, در and about a hundred others have no entry, which is
correct for a headword dictionary. But it drags measured corpus coverage from
what would be ~75% down to 45.7%, and anyone quoting that figure will
misread it. Either a small function-word list is added, or the exclusion is
documented. Agreed 2026-08-11: **later, not now.** OPEN_QUESTIONS item O.

### B4. Three irregular verbs where the lexicon and the grammar differ

Measured 2026-08-12. Different from the C1 cross-check below: that compares
karbon's stem-rule **code** with our transcription of the same document. This
compares the **stem values in the lexicon snapshot** with what the grammar
document says they are.

**karbon is downstream of the same authority.** It was built from the
linguist's rules and many of its results were checked by hand, so a difference
here is at least as likely to be his later correction as an error. That is why
none of these is called a fault, and why all three are also in
[FOR_THE_LINGUIST.md](FOR_THE_LINGUIST.md).

| | |
|---|---|
| exception verbs the lexicon agrees with | **33 of 36** |
| stems that differ | **2** |
| verbs absent from the lexicon | **1** |
| left unclear by the source document itself | 3 (گشادن، افراشتن، نهفتن) |

| verb | the grammar document | the lexicon |
|---|---|---|
| آزردن | آزرد / **آزار** | آزرد / **آزر** |
| گسیختن | گسیخت / **گسل** | گسیخت / **گسیل** |

**And one verb is absent.** The document lists **رُفتن** (to sweep), stems
رُفت / روب. The lexicon has no entry — only رفتن (to go), رفت / رو. Stripped of
harakat the two spellings are identical, so a lookup for رُفتن returns the
other verb and raises nothing.

We hold our own values meanwhile, in `rules/lexicon_overrides.yaml`, so this
does not block generation — and every one of them is marked unconfirmed and
carries the reading it overrode. When the linguist rules, either the override
is dropped or this goes upstream as a pull request.

---


### B11. Two common senses have no entry of their own: مهر *mohr* and شکر *šekar* (sugar)

**Measured 2026-11-21** on `lexicon-20261111` while checking homographs. مهر
has one entry, *Mehr*; *mohr* (a seal) is not in the bank under any spelling.
شکر has *šekar*, glossed as hunting, and *Šokor*, glossed as hedgehog, which
lists *Šekkar* and *Šekar* as its second readings — so sugar, one of the
commonest words of the poetry, exists only as a variant of the hedgehog. A
screen that picks among a spelling's entries cannot offer a sense that has
none.

### B12. The readings the reading screen waits for most often, ranked by the running words they would settle

Measured 2026-11-21 on corpus v22, `lexicon-20261111` (karbon 1.3.2) and the
served model with the metre on (`tools/measure_unsure_spellings.py v22`,
`data/behnevis-unsure-v22.md`). Every text read as the reading screen reads
it; a word is *left to a person* below 0.7. Rough, with its limits in the
report. **Two lists for karbon come out of it**, both ranked by how many
running words a reading would settle:

1. **Spellings with no reading in the bank**, among the 2,000 that leave the
   most to a person: about 1,400 spellings and some 2.6 million unsure
   running words (a tenth of the corpus). Most are inflected forms the stems
   already build (کنم *konam*, کنی *koni*, نباشد *nabāšad*) — B9's design
   question — and the rest headwords any dictionary has (الله، نور، شمع،
   علم، حسن، عاشق، شیخ).
2. **Spellings whose one bank reading the editions' marks contradict**, 45
   among the 2,000, some 0.46 million unsure running words: verb forms the
   bank holds only as nouns, as B9 found — بود *Bud* where 1,463 of 1,464
   marked places fit *bovad*; نبود *Nabud* (*nabovad*, 285 of 285); رود *Rud*
   (*ravad*); شود *Ševed* (*šavad*); برد *Bard* (*borad*); آرد *Ārd*
   (*ārad*).

**How it goes upstream.** Readers' decisions on the reading screen, for a
reading the bank lacks, already go on karbon's list
(`tools/export_reading_proposals.py`), now with what each was decided for
(everywhere, or after or before one word). The ranked list itself is the
file beside the model (`behnevis-unsure-v22.json`, not in git: it holds
karbon's readings) and can be sent with the next batch. Not opened; on the
project lead's word.

### B13. Eleven readings of function words the bank does not hold, and how confirmed readings now reach karbon

Measured 2026-11-22: `rules/function_word_readings.yaml` (45 readings of 43
spellings, this project's proposals, FOR_THE_LINGUIST L41) against
`lexicon-20261111` (karbon 1.3.2). The bank holds 34 and lacks 11:

| spelling | reading | the bank has |
|---|---|---|
| و | *va*, *o* | no reading |
| ز | *ze* | no reading |
| بی | *bi* | no reading |
| همی | *hami* | no reading |
| تا | *tā* | *Tā* |
| را | *rā* | *Rā* |
| مرا | *marā* | *Merā* |
| ای | *ey* | *i*, *ay* |
| مر | *mar* | *Mar*, *Mer* |
| هر | *har* | *Har* |

They are among the most frequent words of any text: in Hafez's ghazal 3 they
are 22 of 159 words (FINDINGS 2026-11-22 *second*). The reading screen stars them as
readings the bank lacks, and they stand on the list for the linguist
(`/texts?view=karbon`).

**How readings go upstream from now on** (the project lead, 2026-11-22). The
linguist confirms a reading on that list; `tools/export_reading_proposals.py
--confirmed` writes the confirmed ones as the text of one issue, in two
parts — spellings the bank lacks altogether, and readings it lacks for a
spelling it holds — each with what the bank has and one example line. Not
opened; on the project lead's word, with the linguist.

### B14. Frequent verb forms the bank holds only as a noun

Measured 2026-12-03 against the linguist's own Behnevis (FINDINGS 2026-12-03,
fourth; `docs/rule_changes/behnevis-gold.de.md`), on `lexicon-20261111`
(karbon 1.3.2). These spellings are verb forms far more often than anything
else in running text, and the bank holds no verb reading for them:

| spelling | the bank has | in the examples | read as the linguist |
|---|---|---:|---:|
| بود | *Bud* | 17 | 0 |
| آمد | *Āmad* | 4 | 0 |
| داشت | *Dāšt* | 2 | 0 |
| دارد | *Dārd* | 2 | 0 |
| دارم | *Dārem* | 2 | 0 |
| نیست | *Nist* | 1 | 0 |
| هست | *Hast* | 1 | 0 |
| شد | *Šod*, *Šadd* | 2 | 0 |
| شده | *Šade*, *Šadde* | 1 | 0 |
| کرد | *Kard*, *Kerd* | 1 | 0 |
| رفت | *Raft* | 1 | 0 |

Without است, 9 of 45 verb forms of the examples are read as the linguist
writes them. A noun is capitalised in Behnevis, so each also puts a capital
mid-sentence. **Built here as a stopgap**: است only, read *ast* from
`rules/function_word_readings.yaml` (the bank has *Ost*, *Est*, *ast* and the
corpus could not choose). The request for karbon: verb readings for these
spellings (*bud*, *āmad*, *dāšt*, *dārad*, *dāram*, *nist*, *hast*, *šod*, *šode*,
*kard*, *raft*), or a flag that marks the bank's reading as the noun beside a
more frequent verb form.

**2026-12-03, later: a second stopgap, by place.** `murfulu/behnevis/verbs.py` now
builds the verb forms from the bank's own stems and the endings of the book's
conjugation chapter (`rules/behnevis_verbs.yaml`, unconfirmed), and takes the
verb where the line shows one: at a clause's end, before an auxiliary, and in
verse the bare present stem. Without است, 41 of the same 45 verb forms are now
read as the linguist writes them (FINDINGS 2026-12-03, fifth). The request stands:
a verb reading in the bank would let the reading model weigh it everywhere,
not only where the place decides, and دارد (*Dārd*) and رفت (*Raft*) still go
wrong in the middle of a clause.

### B15. Spellings missing from the bank, measured against the linguist's examples

Measured 2026-12-03 on `lexicon-20261111` (karbon 1.3.2), with the causes of
`tools/measure_behnevis_gold.py` (`rules/behnevis_gold_causes.yaml`, cause
`a_bank_missing`). **71 of the 226 words that still differ** (32 in the
development half, 39 in the held-out half) differ because the spelling, or
the word under its ending, is not in the bank at all (or, for one verb, its
stem has another reading): the reading is guessed
letter by letter and, being no known noun, loses its capital. Most are
frequent Arabic and Turkic loanwords and names, which B2 already reported in
general; this list is the measured part:

| spelling | as the linguist writes it | times |
|---|---|---:|
| کتاب (with its endings) | *Ketāb*, *Ketābí*, *Ketābírā*, *Ketābhāyí* | 11 |
| عمر | *Omr* | 3 |
| یورو | *yuro* | 3 |
| رز | *Rozí* | 3 |
| میدهم | *midaham*: a verb form; دادن's present stem is *deh* in the bank, the linguist writes *dah* | 3 |
| اول (اولین) | *Avvalin* | 2 |
| قرمز (قرمزی) | *qermezí* | 2 |
| عالم | *Ālam* | 2 |
| دماوند | *Damāvand* | 2 |
| سهراب | *Sohrāb*, *Sohrābí* | 2 |
| one each | | 38 |

One each: واژه‌سازی *Vāžesāzi*, متر *Metrí*, حساب *Hesāb*, ماشین *Māšinírā*,
نوبت *Nowbatašrā*, خاطر *Xāter*, شناختمش *šenāxtamaš*, جا *Jāyí*, ادامه *edāme*,
گونه *Gune*, متافیزیک *Metāfisiké*, ارسطو *Arastu*, نما *Namāyí*, بی‌بهره
*bibahrei*, «با این وجود» *bāinvojud*, «با وجود اینکه» *Bāvojudeinke*, «هنگامی
که» *Hengāmike*, نوشته‌شده *neveštešode*, عزت *Ezzat*, رندان *Rendān*, خمار
*Xomār*, صحبت *Sohbat*, بعد *baˈd*, لیل *Leyl*, بلبل *Bolbol*, قافله *Qāfeleyé*,
دم *Damí*, طرب *Tarab*, حریفان *Harifān*, عاشق *āšeqam*, غنیمت *Qanimat*, صبح
*Sobh*, حلاوت *Halāvat*, شاهد *Šāhed*, ساقی *Sāqist*, ارادت *Erādat*, سعدی
*Sadiyā*, بقا *Baqā*.

**What it would gain.** These 71 words are 9 % of the 786; with the readings in
the bank most would come right through the existing path (bank reading, case,
writing rules), so this is the largest single gain left, larger than any fix
here. The three fixed conjunctions («با این وجود», «با وجود اینکه», «هنگامی
که») are rule 23's list and are ours to read; they are in this count only
because the bank lacks their parts.

**Re-measured 2026-12-03 (sixth)**, after the fixes on murfulu's side
(FINDINGS 2026-12-03, sixth): still 71 (32 and 39), now 71 of the 201 words
that differ, 35 %. **The bank holds the words built on a base word but not
the base word**: 13 words start with ساعت (ساعت‌ساز *sāatsāz*, ساعتی), 16
entries with کتاب, 30 with صبح, 13 with عالم, 13 with حساب, 10 with نعمت, 2
with عمر, and none of the seven base words is in the bank. An issue with this
list and A19's ع/ء count is drafted for the next batch, not posted.

**Reshaped into a request, 2026-12-04.** The project lead ruled that none of
these items is a fault in karbon's code and that the linguist gives the final
approval. **Posted 2026-12-04** on the project lead's word, as
kp-multiverse/karbon#9 (the text below the draft's notes, nothing else). The
draft (kept outside this repository) asks to
add **34 base words** to the lexicon, flagged for the linguist's review, one
row per word: the Persian, the linguist's form in the book, what the bank
holds (nothing), a sentence of the book, and how often. Re-measured after
murfulu began writing rule 3's ˈ (FINDINGS 2026-12-04): **70 words** have the
cause (32 and 38; سعدیا left it for `c_glottal_unwritten`), and **53 of them
are the 34 base words**: کتاب 11, عمر 3, یورو 3, اول/اولین 2, قرمز 2, عالم 2,
دماوند 2, سهراب 2, and once each متر, حساب, ماشین, نوبت, خاطر, ادامه, گونه,
متافیزیک, ارسطو, عزت, خمار, صحبت, بعد, لیل, بلبل, قافله, طرب, حریف, عاشق, غنیمت,
صبح, حلاوت, شاهد, ساقی, ارادت, بقا. ساعت and نعمت are added to the request
without a count: the bank lacks them too, though no counted word depends on
them. **Not in the request, the other 17:** forms murfulu builds itself from
a base word the bank holds (جایی, دمی, نمایی, رندان, بی‌بهره‌ای, شناختمش,
نوشته‌شده, واژه‌سازی: 8), رزی three times (the bank holds رز as *raz*, *rez*:
B16), the compound conjunctions (3, rule 23's list, ours to read) and میدهم
three times (the present stem of دادن, *deh* in the bank, *dah* in the book;
a question for the linguist, not a missing word). That the first 8 still
differ is murfulu's to fix (reading a known word with its ending, prefix or
second part); they are counted under this cause because the cause's test
(`rules/behnevis_gold_causes.yaml`, `endings`) does not try those endings.
The ع/ء section of the draft is gone (A19).

### B16. Readings the bank lacks for a spelling it holds

**2026-12-04: these wait for the linguist's answers** and are not part of the
B15 request. Now 15 words (6 and 9): ساعتی left this cause when murfulu began
writing its ˈ, since *Sāˈati* differs from the linguist's *Sāˈatí* only by the
-í.

Same measure, cause `a_bank_reading`: 16 words (7 and 9), where the bank has
the spelling but not the linguist's reading or not its case:

- another vowel: روزگار *Ruzgār* only, the poem has *Ruzegāré*; جانا *jānnā*
  only, the linguist writes *Jānā*; سیل *sil*, not *Seyl*; عیسی read *aisi*,
  not *Isā*; رز *raz*, not *Roz*; (ساعت, listed here until 2026-12-03, is
  not in the bank at all: B15);
- the case: بیمار, باران, شب, نهار and همسایه only small (*bimār*, *bārān*,
  *šab*, *nahār*, *hamsāye*), though the linguist writes them as nouns; کسی
  only as the noun *Kasi*, though rule 18's list writes *kasí*;
- a verb filed as a noun: بنگر only *Bangar*, not *bengar*; جهت without the
  preposition reading.

### B18. The words the Daneshnameh comparison lacks, and four readings

**Measured 2026-12-11** on the Daneshnameh sample (`/texts/compare`, 1,572
words of an AI Latin; FINDINGS of the same day). After this branch's two
fixes of ours, 183 of the 616 words still written differently are words the
bank does not hold, so the program guesses their letters. The most frequent,
with how often the sample shows them and how often the corpus writes the
spelling (`behnevis-counts-v22.json`):

| spelling | in the sample | in the corpus | the AI Latin |
|---|---:|---:|---|
| علم | 54 | 14,092 | Elm |
| گونه | 10 | 4,255 | Gune |
| جوهر | 10 | 4,535 | Jowhar |
| قبل | 9 | 1,897 | Qabl |
| عرض | 8 | 3,540 | Araz |
| حال | 7 | 17,299 | Hāl |
| فعل | 7 | 3,062 | Feˈl |
| موضوع | 7 | 133 | Mowzuˈ |
| جهت | 6 | 2,791 | Jahat |
| تدبیر | 5 | 2,985 | Tadbir |
| صورت | 4 | 11,885 | Surat |
| اصل | 4 | 4,704 | Asl |
| مثال, طبیعت, حرکت, نفس, حد, مادت | 3 each | 1,453–20,967 | Mesāl, Tabiˈat, Harekat, Nafs, Hadd, Māddat |
| فصل, حکمت, نظام, تصور, عقل, علت, معین, موجود, تشویش, جزئی, مطلق, حقیقت, صفت | 2 each | 116–17,109 | |

Most are common Arabic loans, as A21 and B9 found before; a word missing
here costs its reading, its class (the capital of a nām: capital differences
69 → 87 now that split words are compared alone) and the ezafe rules.

**Readings the bank lacks for a word it holds:** ورا *varā* (bank *verā*; 8
in the sample), برین *barin* «upon this» (bank *Berin*, *Borin*; 6), شود
*šavad* (bank *Ševed*; 5), افتد *oftad* (5 with the verb, 4 differences).
**A reading to check:** جنس *Janas* where the AI writes *Jens*.

**2026-12-12: measured, and drafted as an issue.** The sample lacks 102
base words, plus six of issue #9 (گونه, اول, اولین, عالم, کتاب, حساب; reviewed
in the workshop, not released). Added to the bank in memory with the
readings this branch proposes, the comparison goes from 966 to 1,109 of
1,572 words (reading differences 241 → 118, capital 91 → 34); issue #9's
rows alone take it to 977. The readings were drafted with the AI's Latin in
view, so the number shows what the missing words cost, not that the
readings are right. #9 holds اولین but not اول (*avval*, twice in the
sample). The issue text, with every word, its count, a sentence and the
proposed reading: [upstream/daneshnameh-words.md](upstream/daneshnameh-words.md),
issue A. Not posted; on the project lead's word.

### B19. Four frequent readings the bank lacks, found by the sentence rules

**Measured 2026-12-13** (FINDINGS 2026-12-13 *later*), `lexicon-20261111`,
corpus counts from `behnevis-counts-v22.json`. Each spelling is in the bank,
but not with the reading modern prose needs most, so no rule of ours can
choose it:

| spelling | in the corpus | the bank has | lacks |
|---|---:|---|---|
| چشم | 49,619 | *češm* (one row filed as نام and صوت, see above), *Čašom* | *Čašm*, the noun "eye" |
| گرد | 18,175 | *Gerd*, *Gard*, *gard*, *gord* | *gerd*, the adjective and adverb "round, around" (گرد آمدند، میز گرد) |
| مه | 12,869 | *Me*, *Meh*, *ma*, *meh* | *Mah*, "moon" (verse: «مه و خورشید») |
| بدو | 10,912 | *bedow*, *bedu* | *badv*, the Arabic "beginning" (در بدو ورود); Behnevis must write Arabic loans |

The function word برین *barin* (bank *Berin*, *Borin*) is in B18 and now in
`rules/function_word_readings.yaml`. Not sent; on the project lead's word.

### B17. The whole Dehkhoda definition, not its first 200 characters

**2026-12-05, from the linguist's answer L10c**: the meaning of a base word
comes from Dehkhoda. Ours carries `definition_preview`, which karbon cuts at
200 characters, and the flag `definition_truncated`.

Measured in `lexicon-20261111` (karbon 1.3.2): **19,311 of the 57,211
definitions (33.8%) are cut**, and 17,659 of those (91.4%) end on a letter,
not a space or a stop, so most break off inside a word. The flag and the length agree on every row (all cut rows are 199
or 200 characters long, no uncut row is). What it costs us so far is small,
because the meaning sentences use only a definition's first sense
(«{معنای پایه}», `engine/meaning.py`): in 18,960 of the cut definitions that
first sense ends inside the 200 characters, and only **351 (1.8%) are cut
inside their first sense**. Everywhere a definition is shown, a cut one now
ends in «…» and says that the rest is in Dehkhoda (`web/src/text/Definition.tsx`).
That is the honest mark L10c asks for, not a fix.

**Drafted issue text, not sent** (it goes upstream on the project lead's word):

> **Could the lexicon carry each definition in full?**
>
> `definition_preview` holds the first 200 characters of the Dehkhoda
> definition. In `lexicon-20261111` that cuts 19,311 of 57,211 definitions
> (33.8%); 91.4% of those end on a letter, not a space or a stop, so most
> break off inside a word. murfulu now builds meaning sentences from
> the base word's definition, at the linguist's request, and shows the
> definition on five screens, so the cut is visible to readers.
>
> What would help, in order of preference: (1) a column with the whole
> definition beside the preview; (2) the definition split into its numbered
> senses, so the first sense can be taken without parsing; (3) failing both,
> the cut moved to the end of the last whole sense within 200 characters,
> which would leave no definition ending mid-word.
>
> `definition_truncated` should stay as it is: it is what tells a reader the
> text goes on.

## C — built here, belongs in karbon eventually

### C1. The nine stem rules exist in both repositories

karbon implements them in `src/karbon/morphology/rules.py`, with Latin forms.
This repository transcribes them again in `rules/stem_rules.yaml`, from the
same source document, because the rule pack needs them as data a linguist can
edit.

**Cross-checked 2026-08-11: the two agree on all 36 shared exception verbs.**
The duplication is deliberate and currently harmless, but it is duplication.
When karbon exposes the rules as data rather than code, ours should become a
loader over karbon's copy.

### C2. Spelling normalisation

`murfulu/corpus/wordtypes.normalise()` folds Arabic ي ك ة أ إ ؤ to their
Persian equivalents and strips harakat. karbon's resolver has its own
normalisation with **deliberately different behaviour** — it documents that
the workshop's `headword_normalized` does not fold أ, and that 47 headwords
are affected.

Two normalisations that disagree will eventually cause a silent mismatch. One
of them should win, and it should live in karbon.

**2026-12-03:** the automatic Behnevis keys «ۀ» (U+06C0) and «هٔ» (ه + U+0654)
as ه (`murfulu/behnevis/transcribe.key`), since the bank keys سینه, not سینۀ.
Neither normalisation above does this; on four sample texts it gave one
word its reading back.

### C3. Reading `phonemic_variants`

7,212 lexicon rows carry a second reading that karbon's own consumers appear
not to use. We read them now. If that is the right behaviour, karbon should
expose them through its API rather than leaving each consumer to parse the
JSON column.

### C4. The rule pack mirror

Not a fault and not a gap: the thing DECISIONS already settled, now with a
command behind it. `tools/mirror_to_karbon.py` writes the pack into a
directory in the karbon checkout, **byte-identical, plus a manifest** naming
the rule-pack version, the commit and a hash per file.

Seven files — everything `murfulu.rules.pack` loads — so karbon can load the
copy with the same code.

`--check` compares and exits 1 when the copy is stale. That is the piece worth
proposing to karbon as well: a job on its side that fails when the mirror
drifts turns *one master, one mirror* from an agreement into something the
machine keeps.

**Nothing has been sent.** The command opens no pull request and cannot; a
test asserts it. The first mirror goes upstream on the project lead's word.
Measured: rule pack `0.1.0`, 7 files, written and re-checked as current.

---

### C5. A noun's capital for a word the bank lacks, guessed from its place (2026-12-12)

**What is built here.** A reading the bank does not hold is guessed and has
no word class, so it was written small: *az elm*, *in jowhar*. Since
2026-12-12 `writing._guessed_nouns` gives it a noun's capital straight after
a simple preposition or a determiner, or straight before «را». **Measured:**
on the Daneshnameh comparison +13 words written as the AI Latin writes them
(980 → 993), on the gold check +16 (588 → 604), no line worse. **Why it
belongs upstream:** the capital is the bank's to give. Every word it guesses
here is a word of B18's list (جوهر, فعل, حد, گونه, صورت, عقل) or of the
running-word list in B12; once the bank holds them with their class, the
guess is not needed. It should stay a fallback, not grow.

## How to use this file

When something lands here, write down **what was measured**, not just what is
wrong. A pull request that says "71 rows match this pattern, here they are"
gets accepted; one that says "the transcription looks off" does not.

Batch them. The karbon maintainer should get one pull request with a theme,
not five with one line each.

---

## Drafted issue text, ready to post

**Written 2026-08-17, on the project lead's word, and deliberately not posted.**
karbon's tracker is empty and these would be first contact, so the wording is
his to approve before anything is opened. Each is written to stand on its own —
a maintainer should not have to read this repository to answer it.

**Both are questions, not asserted faults.** Everything they rest on is a
measurement against snapshot `lexicon-20260808`, quoted with its number, and
nothing on our side is filtered or worked around while they wait.

### Issue 1 — `بلند`: 2,335 derived words hang off the reading the dictionary doubts

> **Title:** `بلند` has two readings and the snapshot disagrees with itself about which
>
> Working from `lexicon-20260808`, `بلند` has two readings:
>
> | reading | `pos` | `needs_review` | `confidence` |
> |---|---|---|---|
> | `Baland` | اسم ذات | **1** | 0.4 |
> | `boland` | صفت | 0 | 1.0 |
>
> The same snapshot spells `سربلند` as **`sarboland`**, with an *o*, and files it
> `صفت مرکب` with no flag. So the compound uses one reading while the simple word
> offers the other first.
>
> **Why we are raising it rather than handling it quietly.** We generate words
> from every reading, and the two do not produce comparable amounts: `Baland`
> builds **2,335** words at two steps and `boland` builds **498**. So most of
> what we derive from `بلند` rests on the reading the dictionary has itself
> flagged at confidence 0.4.
>
> We have not filtered anything. Readings are ordered by your flag and then by
> your confidence before they reach a screen, so a reader sees `boland` first and
> `Baland` is one press away — an order, not a judgement, because the flag reads
> to us as *check this* rather than as a verdict.
>
> **Question:** is `بلند` `Baland`, `boland`, or genuinely both? And if the row
> order is not meant to carry a claim about which is trusted, we are happy to say
> so on our side instead.

### Issue 2 — `اسم معنی` and compounding: 1,949 readings cannot form a compound

> **Title:** Is `اسم معنی` right for `سخن`? It stops 1,949 entries compounding
>
> Our word-formation rules take a noun on the front of a compound. We map the
> lexicon's `اسم معنی` onto our own *kārnām* class — the action noun — because
> the source grammar states that mapping outright, so an `اسم معنی` entry is not
> a noun as far as those rules are concerned.
>
> `سخن` is filed `اسم معنی`. The consequence is that **`سخن` can form no compound
> at all**, while these are ordinary Persian and the corpus has all three:
>
> | word | parts | documents in our corpus |
> |---|---|---|
> | سخندان | سخن + دان | **199** |
> | سخنور | سخن + ور | **178** |
> | سخنگو | سخن + گو | **121** |
>
> It is not only `سخن`: **1,949 active readings are `اسم معنی`** and every one of
> them is affected the same way. For comparison, `دل` — filed `اسم ذات` — builds
> 4,652 compounds of which the corpus has 220.
>
> **This is a question about a judgement, not a bug report.** The category comes
> from Dehkhoda and a part-of-speech field is an editorial decision; we have
> filtered nothing and are carrying your value exactly as it stands. It may also
> be that our mapping is what should change, and we are asking our own linguist
> that in parallel.
>
> **Question:** is `اسم معنی` the right class for `سخن`, and does it carry other
> entries that a reader would call ordinary nouns?
>
> *(A separate note, in case it saves you time: we also tried to measure this
> across the whole class by joining every `اسم معنی` entry to every present stem
> and checking the corpus. That measurement is unusable — it reports 1,781 hits
> whose top rows are `روزگار` read as `روز + گار` and `بهاران` as `بها + ران`,
> which are not compounds. Short strings collide. The three rows above were
> checked by hand.)*

### A9. A final ه that is pronounced is transliterated as *e*, and it reaches our output

Found 2026-08-20 by a coining run that could not analyse گلوگاه. Measured on
snapshot `lexicon-20260808`.

**A Persian word ending in ـاه ends in a consonant.** شاه is *šāh*, ماه is
*māh*, راه is *rāh*, گاه is *gāh*. karbon writes the *h* as an **e**:

| spelling | karbon's reading | what it should be |
|---|---|---|
| شاه | `Šāe` | *šāh* |
| ماه | `Māe` | *māh* |
| راه | `Rae` | *rāh* |
| چاه | `Čāe` | *čāh* |
| کلاه | `Kolāe` | *kolāh* |
| گاه | `Gāe` | *gāh* |

**How wide.** Of the **803 readings whose Persian ends in ـاه, 777 are written
`-āe`.** Only گیاه (`Giāh`) and گناه (`Gonāh`) among the common ones are right.
Taking the ـگاه family alone: **457 of 463** entries — دانشگاه، آرامگاه،
خوابگاه، زادگاه، جایگاه، درگاه — are `-gāe`.

**It is not cosmetic. It changes the Persian we build.** Murfulu decides
whether a final ه is the silent one by reading the Latin, and that is
deliberate: a silent ه is dropped before a گ — بنده + گی is بندگی — while a
consonantal one is kept, شاه + گان is شاهگان. The rule is written to read the
Latin *because* the Persian alone cannot tell the two apart. With karbon's
value it reads the wrong answer:

```
join_fa("شاه", "Šāe", "", "گان")  →  شاگان      ← karbon's reading
join_fa("شاه", "šāh", "", "گان")  →  شاهگان     ← the right one
```

And it reaches real output. Building one step from شاه gives **شاگان، شاگین،
شاگیدن، شاگانیدن**. Sampled over 40 of the 779 affected readings: **550 of
1,935 forms at one step — 28% — lose the ه.**

**A second consequence, on the reading side.** No ـگاه word can be taken apart
from its Persian spelling, because the rule pack's affix is `-gāh` and every
entry is `-gāe`:

```
/explain?word=گلوگاه   → rebuilt: false
/explain?word=Golugāe  → rebuilt: false     ← karbon's own reading
/explain?word=Golugāh  → rebuilt: true      ← گلو + -gāh, N-068
```

So a word karbon holds, written the way karbon writes it, is reported as a word
that cannot be built.

**The reading is carried exactly as karbon has it** — `Šāe` is still what the
lexicon hands us and what every screen shows. What changed on our side is our
own **orthographic rule**, not karbon's value: `join_fa` no longer deletes a ه
that stands after ا, whatever the Latin says, because a silent ه writes a short
*e* and a short vowel cannot follow a long ā. So we stop building شاگان while
still holding *Šāe*. Same day, `engine/glides.py`, with the tests beside it.

**Two things that stay broken until this is fixed upstream.**

- **The analysis side.** `/explain?word=گلوگاه` is still `rebuilt: false`, and
  so is every one of the 457 ـگاه entries, because the affix in the rule pack
  is `-gāh` and the reading is `-gāe`. Nothing on our side can bridge that: it
  is a value, not a rule.
- **ـوه and ـیه.** کوه is *kuh* and میوه is *mive*; both are written وه, and
  **204 of the 221 ـوه readings and 295 of the 297 ـیه readings end their Latin
  in *e***. Some of those are right and some are the same fault, and no rule
  over the Persian alone can tell them apart. We guessed at none of them.

What we would ask for: the final ه of a pronounced word transliterated as
**h** — ـاه first, since it is unambiguous and the largest single group.

---

**The other sixteen items above are not drafted.** They are older, several are
gaps rather than faults, and a first batch of two questions is easier to answer
than a tracker filled in one afternoon.

---

### A10. Two rows carry a leading space in a stem, and every form built from them inherits it

Found 2026-08-25 by the امکان coining run. Measured over all 45,579 active
rows of `lexicon-20260808`: **exactly two** have a stem that begins with a
space.

| headword | `present_stem_fa` | `past_stem_fa` |
|---|---|---|
| توانستن | `' توان'` | `'توانست'` |
| گرایستن | `' گرای'` | `'گرایست'` |

Two rows in 45,579 is a typo, not a pattern — which is why it is worth one
line of a pull request. **What makes it worth reporting rather than trimming
silently** is that the engine builds off the stem verbatim, so every form
derived from توانستن carries the space out with it: `' توانش'`, `' توانه'`,
`' توانمان'`. توانستن is not an obscure verb, and the ability sense is exactly
what a modal coining run reaches for.

Trimming on read would hide a data fault we would then never fix. Carried as
karbon has it, per the project's working rule.

### A11. درباید is filed as a وام‌واژه and is pure Persian

Found 2026-08-25 by the ضرورت run. karbon files **درباید** as `وام‌واژه` and
glosses it, in its own words, «لازم در کار. ضرور». It is **در + باید** — a
preverb and the present of بایستن, both Persian. 26 occurrences in 26
documents by 15 authors, 12th–17th century.

The cost is not cosmetic: a سره query filters on `pos = 'وام‌واژه'`, so the
misfiling makes a pure-Persian word invisible to exactly the search that wants
it.

**Also, and separately measured:** **روا** has one reading only — `Revā`,
اسم معنی, «بارداری. برومندی. || فراوانی». The ordinary روا, *permitted,
allowable*, is absent, although the compound **دست‌روا** is a headword glossed
«ممکن. مجاز. مختار». And **لزوم** is a headword filed اسم ذات meaning کباده,
an archery practice-bow; the Arabic لزوم is not in the lexicon, so a reader
searching for it gets a homograph with no warning.

### A12. A consonantal و before ā is written u, and sixteen ـواره words cannot be taken apart in their own spelling

Found 2026-11-10 by the هوشواره run (FINDINGS session 26). A1's mirror image:
there و is read as `v` where it is a vowel; here it is read as `u` where it is
a consonant, after a consonant and before ā.

**Measured on `lexicon-20260808`: 16 of the 50 ـواره entries** (the خواره
words left out) are written `-uāre` — سنگواره `Sanguāre`, گاهواره `Gāhuāre`,
گهواره `Gahuāre`, پشتواره `Poštuāre`, راهواره `Rāhuāre`, ده‌واره `Dehuāre`,
مهواره `Mahuāre` and nine more — while گوشواره, ماهواره, دیواره are `-vāre`.
Over the whole snapshot, **289 readings** have a consonant + `uā` where the
spelling has وا. That is an upper bound and was not read entry by entry: some
are right (خالوان is خالو + ان, `Xāluān`), most look like the fault
(آتشوار `ātašuār`, خروار `Xaruār`, حلوا `haluā`).

**It reaches the analysis screen.** `/explain?word=Sanguāre` returns
`rebuilt: false`; `/explain?word=Sangvāre` — N-078's own example — returns
`true` from سنگ by N-078 and N-079. So the dictionary's spelling of a word
cannot be taken apart and the grammar's spelling of the same word can.

### B6. Regular deverbal derivations are not headwords, and one of them has 4,488 occurrences

Measured 2026-08-25 across the three coining runs. karbon headwords
**compounds** and does not headword **regular derivations off a verb**:

| | a headword? | corpus |
|---|---|---|
| مرزبوم، سپهسالار، ساختمان، گلبن | **yes** | — |
| **دانش** | **no** | **4,488 occurrences, 3,136 documents, 186 authors** |
| **هستی** | **no** | **8,710 / 6,390 / 211** |
| کردار | no | 2,863 / 2,023 / 161 |
| کنش | no | 297 / 205 / 62 |
| کارگر | no | 461 / 405 / 111 |
| زندگی، کوشش، بینش، آفرینش، روش، پرسش، پذیرش، خستگی، رانندگی | none of them | — |
| دانا، توانا، بینا، رها، دانایی، توانایی، رهایی | none of them | — |

**This is a policy, not an oversight**, and it may well be the right one for a
dictionary. It is recorded because of two consequences on our side.

**It makes the tail test we rely on unusable for derivational suffixes.** ـایی
has 21 entries and they are the ones whose meaning *drifted* — دارایی is a
silk cloth, رهایی is a musical mode, بینایی is the eye, دایی is an uncle. A
count over that tail reads as evidence about Persian and is evidence about
lexicography. See the session-23 entry in FINDINGS.

**And it removes the worked examples of the rules that build.** V-024's
examples are دانا and دارا, V-025's is دانایی, V-027's is رهایی — and of those
only رهایی is an entry, filed as a term of music. So the L30 test — *does the
rule's own example exist as a headword?* — cannot be run on any V-rule, and a
run that applied it mechanically would reject the best-founded derivations in
the language.

An extension, not a fault: what would close it is lemmatised derivations
carrying a link to the verb they come from.

### B7. Three function words are not headwords, and one of them has 14,869 occurrences

Measured 2026-09-05 on `lexicon-20260808` and corpus v11, during L33.

| word | headword? | corpus (occurrences / documents / authors) | what it blocks |
|---|---|---|---|
| **چرا** | **no** | **14,869 / 9,897 / 228** | چرایی — Amid's word for علت — cannot be built; `/generate?word=چرا` is 404 |
| بر (بَر, the fruit) | no | not counted — the string is also the preposition | the folk pair بن و بر for علت و معلول cannot be checked against the engine |
| چون | no | not counted, same reason | چونی، چگونگی cannot be taken apart |

Length is not the filter — بن is a two-letter headword. What is missing
looks like what a part-of-speech filter would drop: the question words and a
noun spelled like a preposition. Dehkhoda has long entries for all three.

An extension. What would close it: the function words as headwords with a
category the class mapping can take — چرا and چون as چون‌واژه, بَر as اسم
ذات — so that N-097 and N-095 can reach چرایی and چونی.

### B9. The word bank reads a third of the running text one way, and has no reading for عشق, خدا, صبر — or for any inflected form

Measured 2026-11-13 on corpus v17 and `lexicon-20261111` (karbon 1.3.2), for
the reading screen, which shows every word of a text over its Behnevis
(`tools/measure_bank_gaps.py v17 --top 1000`; the full output is in
`data/compare-v16-v17.md`). Each corpus spelling falls in one of five kinds:

| | spellings | running words |
|---|---|---|
| one reading in the bank | 21,736 | 8,423,574 (33.0%) |
| more than one reading | 1,394 | 7,110,435 (27.8%) |
| no reading, a function word (و، ز، بی، همی) | 4 | 1,484,047 (5.8%) |
| no reading, **inflected** — strips to a bank word or stem | 55,685 | 2,876,176 (11.3%) |
| no reading, **uninflected** as far as our patterns tell | 331,136 | 5,637,827 (22.1%) |

**Among the 1,000 most frequent spellings, 236 have no reading and no
inflectional pattern reaches them**: عشق، غم، عالم، خدا، نفس، خلق، حال، تیغ،
نظر، عقل، آفتاب، عمر، حسن، جمله، علم, and ساقی، صبر، نعمت further down. None of
them has ever been a row in any snapshot we hold (`lexicon-20260808`,
`-20261012`, `-20261111`), so this is not a loss in 1.3.2. **128 more are
inflected** — باشد، گردد، کنم، خواهد، نباشد، گفتم، رسید — and the bank, a
headword list, holds none of them by design. (The patterns over-read: نور and
دولت are among the 128; آید, which they miss, is among the 236.)

**What it means on one text.** Hafez's ghazal 3 (159 words): 52 have one
reading, 42 several, 12 are function words with none, 20 inflected and 33
uninflected words have none. The Golestan's preface (2,442 words): 632, 615,
183, 273 and 739. So about **four words in ten of a classical text have no
reading in the bank**, half of them inflected.

**Two requests, different in kind.** The uninflected words are headwords any
dictionary has; the list ranked by corpus count is producible from
`word_types` (latin null, no inflectional analysis) and should be sent the way
B2c's was, with the count beside each. The inflected forms are a design
question for karbon, not a gap: whether the bank, or a layer beside it, reads
a conjugated verb and a noun with its clitic (بخشم، می‌رود، دلش). Until then
the reading screen shows «؟» for them and does not guess (the project lead's
brief of 2026-11-13: the inflection analyser's guesses are wrong too often —
جنت as جن + ت).

### B10. Readings the text's own vowel signs ask for, which the bank does not have

Measured 2026-11-14 on corpus v17 and `lexicon-20261111` (karbon 1.3.2),
`tools/measure_harakat.py v17`; the 150 most frequent cases are in
`data/harakat-v17.md`. In 42,868 running words, the word's own harakat fit
none of the bank's readings of its spelling. Some are Arabic quotations and
classical forms; others are everyday readings missing from the bank: ره has
only *Roh* (the text writes رَه, *rah*), مهر only *Mehr* (مُهر, *mohr*), خیر
only *Xir* (خَیْر), قوم only *Qum* (قَوْم), اهل only *Ohl* (اَهْل).

**Waiting for the linguist** (FOR_THE_LINGUIST L40) before it goes to the
karbon maintainer: which of these the bank should hold is his to say.


### A19. ع is written with a vowel letter, so a reading does not say how many syllables its word has

Measured 2026-11-21 on `lexicon-20261111` (karbon 1.3.2), while weighing
readings against the poem's metre (`murfulu/behnevis/metre.py`, FINDINGS
2026-11-21). **Of the 2,161 readings whose spelling has an ع, 1,170 have two
vowels side by side**, and only 5 write ع with Behnevis's mark `ˈ`
(چهارطبع `čahārtabˈ`, طبع‌فریب `tabˈfarib`). Most of the others write a vowel
letter where the ع stands: جعفری `jaafari` (*jaˈfari*), جماعت‌خانه
`jamāatxāne`, خوش‌عاقبت `xošaāqebat`, معرکه‌گیر `maarakahgire`, عالی‌همت
`aālihemt`, شریعتمدار `šariatmadār`.

**Why it matters here.** Persian has no two vowels side by side inside a word,
so `jaafari` reads as four syllables, *ja-a-fa-ri*, where the word has three,
*jaˈ-fa-ri*; `jamāatxāne`, written the same way, has its vowels right and the
ع unwritten between them (*jamāˈatxāne*). A reader of the syllables cannot
tell the two apart. The metre step reads such a vowel as the ع it stands for, by a
rule of thumb (`spoken()`: of two short vowels the second, before one
consonant; a short vowel ending the word after a long one; a short vowel
before a long one), which is a guess about karbon's intent, not its data;
943 of the 2,161 readings are read differently by it. The letter model learns
from the bank, so its guesses carry the same habit into the text (عالم
`aālam`, معلوم `maalum`, شمع `šama`).

**The request.** Write ع (and the hamza) with `ˈ` throughout, as the five
readings above do, so a reading says how many syllables its word has. A9's
`-āe` for ـاه is the same kind of fault for ه.

**The linguist's ruling, 2026-12-03.** Version 11 of the Behnevis book (the
one called final; `rules/document_versions.yaml`, family `behnevis`) makes
this a rule, with one exception the request above did not have: ع and ء are a
glottal stop written `ˈ` between vowels (*Soˈāl*, *Sāˈat*), after a vowel
before a consonant (*Maˈlum*, *baˈd*) and at a word's end (*Jamˈ*, *Nowˈ*),
but **not at a word's start**, where it is not heard (*Elm*, *Ālam*, *Amal*,
*Asr*); a final ء that is no longer heard drops (*Emzā*, *Enšā*). The letter
table (table 9) gained the row ع، ء → `ˈ`. So the request reads: `ˈ` for ع
and ء everywhere except word-initially; the letter model's عالم `aālam` and
معلوم `maalum` would then learn *Ālam* and *Maˈlum* (change list
`docs/rule_changes/behnevis-v10-v11.fa.md`).

**Version 1, 2026-12-03.** The linguist's «نسخه ۱» (the project's version 12)
makes this paragraph writing rule 3, word for word the same ruling, now with
«ˈ» in the quotes where version 11 had empty ones. **Measured on the sample
texts of 2026-12-03** (four corpus texts, 370 words,
`docs/rule_changes/behnevis-v12-sample.de.md`): 12 words have ع or ء after
their first letter and a bank reading without `ˈ` (*neamat* for نعمت,
*maašuqe* for معشوقه, *sāat* for ساعت, *anvāe* for انواع). murfulu marks each
with an open note for rule 3 and writes the bank's reading as it is.
**Looked at again 2026-12-03 (sixth):** only one of the 12 is a bank reading
(نعمتی *neamati*); the other 11 are the letter model's guesses for spellings
the bank lacks (نعمت three times, ساعت, معشوقه, انواع, کنعان, دائماً, طاعتش and
two words of an Arabic phrase, which L66 proposes to keep in Arabic script).
The letter model writes ع as a vowel because the bank does: of its 1,791
readings with ع, ء, ئ, ؤ or أ after the first letter, 6 write `ˈ`. Fixing the
bank fixes both.

**Solved on murfulu's side, 2026-12-04; no longer a request.** The project
lead ruled that rule 3 may be murfulu's writing rule. murfulu now writes ˈ
itself (`murfulu/behnevis/glottal.py`, FINDINGS 2026-12-04), from the Persian
spelling and karbon's reading as it stands: the vowel karbon writes for ع is
either the ع's own (ˈ goes before it) or a stand-in (ˈ replaces it). Of the
1,791 readings above, 972 now carry ˈ, and on the 564 places the dictionary's
own vowel marks can check, 550 are right. In the sample texts 8 of the 12
places are written, and 4 stay open with a note. What stays open (after a
consonant, between consonants, a compound's part start, a glide) is a question
of the rule, not of karbon's data, and goes to the linguist
(FOR_THE_LINGUIST L67). Nothing here needs karbon to change, and the karbon
draft dropped its ع/ء section. One thing a bank reading would still improve:
an Arabic form whose doubled middle consonant the reading lacks (تعجب *taajab*
becomes *taˈjab*, where the word is *taˈajjob*).

### A20. 142 spellings whose one bank reading an automatic reading contradicts, 73 of them backed by the editions' marks

Measured 2026-11-22 on corpus v22 and `lexicon-20261111` (karbon 1.3.2), with
the automatic suggestions for the 2,000 most frequent unsure spellings
(FINDINGS 2026-11-22; `data/behnevis-suggest-v22.md`, section 3). **Of the
264 listed spellings the bank holds one reading for, the suggestion gives
another for 142** (553,427 unsure running words), compared without case,
accents, ezafe or the mark for ع. The suggestion alone proves nothing (it is
right in about four in five on hard test words); weighed with the editions'
vowel signs on the same spelling's marked places:

| | spellings | unsure running words |
|---|---:|---:|
| the marks fit the suggestion better than the bank's reading (5+ places) | 73 | 357,726 |
| the marks fit the bank's reading as well or better | 20 | — |
| too few marked places to say | 49 | — |

The clearest, by unsure places (bank → suggestion; marked places fitting
each): شود *Ševed* → *šavad* 9 of 9 against 0; ره *Roh* → *rah* 152 of 157
against 0; علی *oli* → *ˈalā* 1,818 of 1,822 against 2; اهل *Ohl* → *ahl*
150 of 156 against 8; غیر *Qir* → *qeyr* 168 of 169 against 3; الا *alā* →
*ellā* 1,593 of 1,794 against 203; رود *Rud* → *ravad* 54 of 54 against 0;
افتد *afted* → *oftad* 31 of 31 against 0. **23 of the 73 are among B12's 45**
(verb forms read as nouns); the other 50 are new, most of them another
vowel: ره *Roh* for *rah*, گه *Goh* for *gah*, غیر *Qir* for *qeyr*, اهل
*Ohl* for *ahl*, آخر *Āxor* for *āxer* (64 of 108 against 17). Where the
bank's reading may be a real second sense, the fault is a missing reading
rather than a wrong one (B2).

**The request.** Check the 73 against the bank and add or correct the
reading; the full list with its counts is the suggestions file beside the
model (not in git: it quotes corpus words). Not opened; on the project
lead's word.

### A21. Readings the Daneshnameh sample shows wrong: علم, the tašdid, شود

Measured 2026-12-11 on the ten Daneshnameh pages that came with «نسخه ۲»
(`rules/behnevis_second_reading.yaml`), model v22, `lexicon-20261111`,
against a Latin made with an AI model, which is **not a reference**: these
are only the places where the program's reading is plainly wrong and a
person can see why. Of the 257 words that differ in their reading:

- **علم** is read *alam* (flag) 50 times where the text means *Elm*
  (science, knowledge): the most frequent wrong word of the sample. The
  reading of a word this common should not lose to its rarer sense.
- **The tašdid** is missing in 24 words: اما *amā* for *ammā*, مادت *mādat*
  for *māddat*, دوم *dovom* for *dovvom*, حد *had* for *hadd*. Behnevis
  writes a doubled consonant twice (rule 23's own list has *ammā*); the
  readings lack it.
- **شود** *ševed* (5 times here) for *šavad*: already in A20 (9 of 9 marked
  places against the bank's reading).
- Smaller, one to eight places each: ورا *verā* for *varā*, عرض *arz* for
  *araz*, موضوع *mvzuˈ* for *mowzuˈ*, برین *borin* for *barin*, حکمت
  *hekmt* for *hekmat*, ریاضت *ryāzt* for *riyāzat*.

Each is a reading karbon gives or the model picks; the full list per
paragraph is on the comparison screen.


### A22. Readings the editions' vowel signs reject, found while fixing the Daneshnameh misreadings

Measured 2026-12-12 on `lexicon-20261111` (karbon 1.3.2) and corpus v22:
"marked places" are the places where an edition writes the word's vowels,
and how many of them fit any of the bank's readings. Each is a word the
bank holds with a reading the running text does not use:

| spelling | the bank has | the text needs | marked places that fit the bank |
|---|---|---|---:|
| برهان | *Barhān* (کارنام) | *Borhān* (نام), "proof" | 0 of 26 |
| بلی | *Belli* (نام) | *bali*, "yes" | 0 of 56 |
| الا | *alā* (صوت) | *ellā*, "except" | 203 of 1,794 |
| پاره | *Pare* (نام) | *Pāre*, "piece" | none marked |
| جنس | *Janas* (نام) | *Jens* | 0 of 1 |
| جسمی | *Jasmi* (نام) | *jesmi* (برنام), "bodily" | none marked |
| گردی | *Gardi* (کارنام) | *Gerdi* (نام), "roundness" | 11 of 19 |
| بسته | *Boste* (نام) | *baste*, the participle of بستن | none marked |
| امیدوار | *ommidvār* | *omidvār*; the bank's own امید is *Omid* | none marked |
| دوم | *Dovom* (نام) | *dovvom*, the ordinal | 8 of 15 |

The last two are the bank's share of the four doubled-consonant
differences in the comparison (2026-12-12, step 4); the other two, مادت
*Māddat* and مربع *Morabbaˈ* (مربعی), are words the bank lacks, in issue A.
برین (*barin*, بر + این) and ورا (*varā*, و + را) are in B18. Since this
date murfulu **reads a rejected noun as the verb** where the stems build one
and the place allows it (FINDINGS 2026-12-12): شود *šavad*, رود *ravad*,
افتد *oftad* now read right in prose. A stopgap of the kind B14 describes;
the request stands, because a verb reading in the bank would count
everywhere. Drafted as issue B of
[upstream/daneshnameh-words.md](upstream/daneshnameh-words.md), not posted.

### A23. The bank has no origin field, and Arabic words reach every group unmarked

Measured 2026-12-13 on `lexicon-20261111` (karbon 1.3.2), for the linguist's
ruling of 2026-12-12 that word formation leaves Arabic words alone (FINDINGS
2026-12-13; `tools/measure_arabic_exclusion.py`). murfulu reads a word's
origin only from the group وام‌واژه, and that group is uneven:

- **Dehkhoda's tag is not carried.** Headwords Dehkhoda tags «ع» or «معرب»
  are left out of the bank (علم, حکمت, موضوع, کتاب are absent; see also B9),
  and for the words kept, the tag survives only inside the definition text:
  21 readings outside وام‌واژه begin with «(از ع، …)», all 21 Arabic
  (جهالت, بدیهه, شوم, زیاد).
- **Arabic words reach the other groups.** Of 250 readings outside وام‌واژه
  drawn at random, 27 are Arabic or have an Arabic part (سفره, ملت‌پروری,
  پرنور, فلک‌شناس, محمودسیرت). Neither the spelling nor the tag catches 24 of
  them.
- **The letter test stops at nouns and at five letters.** 668 readings in
  other groups are spelled with ث ح ص ض ط ظ ع (ح 560, ث 112, ط 3, ع 1):
  adjectives, adverbs, compounds, two verbs (طراریدن, طرازیدن). Of 60 drawn
  at random, 46 are Arabic or have an Arabic part, 3 are not Arabic (an Old
  Persian month name, a Syriac and a Berber plant name), 11 unclear.
- **Persian words sit in وام‌واژه.** شصت *šast* (sixty), and compounds whose
  parts are Persian: خداپرست, خداوندگار, خداکشان (خدا is not in 1.3.2), زودرس,
  دیریاب, دیرجوش (زود and دیر are; the reason was not traced). Four of them
  are the linguist's own table examples in murfulu's meaning sentences, and
  word formation cannot build or take them apart. آفتاب, چوب, تیغ, رزم and
  بانو are missing from 1.3.2 altogether.

**Built here meanwhile.** `rules/arabic_words.yaml` reads two marks off the
data: the seven letters on every reading, and Dehkhoda's tag at the head of
the definition. A stopgap for an origin field; no word list.

**The request.** (1) Carry Dehkhoda's origin tag as a field on every reading,
and keep the tagged headwords as readings marked by it, so that a compound's
Arabic part can be found; (2) refile the Persian words above out of
وام‌واژه. Not opened; on the project lead's word.
