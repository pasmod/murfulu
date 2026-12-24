# Decisions

Settled choices, with the reason. Append; do not rewrite history.

## 2026-12-11 — «نسخه ۲» followed: what was built, what was asked, and the Daneshnameh comparison

The linguist's «نسخه ۲» of 2026-12-10 (one book: script, punctuation, word
formation; `rules/document_versions.yaml`) was taken on the project lead's
brief through HQ: fix what is ours first, ask the rest on the questions
screen, compare the Daneshnameh sample, ship nothing before his OK.

- **The writing-rule keys stay version 12's**; the numbers «نسخه ۲» gives are
  shown wherever a number reaches a reader (`written_as` in
  `rules/behnevis_areas.yaml`, `writing.shown`). Renumbering the keys would
  have rewritten every recorded note and gold entry for no gain.
- **Built as «نسخه ۲» writes it:** the vocative «ey» apart (undoing the join
  of 2026-12-06), the ezafe after -e and -ā with y and after -i without
  (Xāneyé, Yārié), -émān/-étān/-éšān, ˈ for ع, capitals after ? and ! in
  verse too, and the perfect's «ast» joined to its participle (rafteast).
- **His rule over his example, not asked (unconfirmed):** «Nāme nevešte šode
  ast» (paragraph 188) writes the perfect's «ast» apart where every other
  example joins it; the gold check counts it as his slip. «Yoro» for یورو is
  kept as he wrote it and marked unsure.
- **Rule 23's list completed from «نسخه ۲»** (harčand, azbas, baske,
  vāngahi), and a pronoun of rule 11's list that Persian writes as two words
  is joined (هر چه harče, هیچ کس hičkas; به هر چه beharče, as his list
  writes it). Both were ours: the lists said so, the program did not.
- **Row 68 now holds nām + nām; -vār «worthy of» (N-075) is retired, not
  deleted**, and asked as L70 with our proposal to restore it.
- **The questions:** L62 narrowed to the -í after a vowel (the ezafe part is
  settled), L66 given the Daneshnameh blessing, L67 his «Jamˈbandi», L70
  new; the withdrawn reasons of L61, L63 and L64 rewritten to «نسخه ۲».
  Four new or changed questions for him.
- **The Daneshnameh sample's AI Latin is a second reading, not a
  reference.** It is compared word by word on a screen of its own
  (`/texts/compare`, `murfulu.behnevis.second_reading`), every difference
  sorted by the writing rule or question that decides it. Its headline counts
  agreement, never correctness, and the screen says so before any number.
- **Left as follow-ups, not built:** the readings (علم read *alam* 53 times,
  tašdid, شود *ševed*) go to karbon (UPSTREAM A21); punctuation, the
  classical pronunciation (*bovad* against *bud*) and the old spelling that
  joins «به» and «است» to the next or last word are OPEN_QUESTIONS S64.
- **After a review of the whole branch (Codex, 2026-12-11), eight faults
  fixed:**
  - One source for what the writing rules ask of the model
    (`serve.knowing`), so the reading screen, the sample document and the
    comparison write a line alike. The comparison and the sample had written
    without the verb stems and the word classes: «رفته است» came out
    *Rafte ast* there and *Rafteast* on the reading screen. The Daneshnameh
    numbers were measured anew (FINDINGS).
  - The perfect's «ast» joins the negative and continuous participle too
    (Narafteast, nayāmadeast): `Verbs.participle` takes na-, nemi-, mi- and
    hami- without offering the prefixed participle as a new reading.
  - The comparison counts the words only the program wrote (kind «missing»,
    marked on its side; the agreement stays a share of the AI version's
    words, as the screen says), tells the perfect from the copula (rafteast
    is rule 9 followed, ānst a misread old spelling), and calls a small
    letter where both versions start a sentence a sentence start, the side
    with the capital following rule 4.
  - The sample document for the linguist printed version 12's rule numbers
    and still claimed a capital on every couplet; the German change summary
    read a moved table's areas by its new place («جمله» → «واژه‌چین» in the
    terms table counted as touching nothing). Both corrected; the summary in
    `docs/rule_changes/` is regenerated.
- **A Latin run of four words or more may wrap; a form never does.** Found on
  the live site after the deploy (DEPLOY §42): L66's quoted prayer, fifteen
  words in one Latin island that never wraps, made the page 1,005 px wide on a
  375 px phone. A form or a short phrase (*Kārboné do*, *az va Jal*) still
  stays on one line; a sentence breaks at its spaces and keeps its order,
  as the island stays isolated (`web/src/text/Mixed.tsx`).

## 2026-12-05 (late night) — every undecided meaning sentence rewritten, each with its examples

The project lead's word in HQ, 2026-12-05, after eight rewritten samples:
«آره، همه را» (answering «همهٔ جمله‌های معنا را به همین شکل بازنویسی کنم؟»).
Before that: «توضیح معنی‌ها را دقیق‌تر کن و مثال‌ها را بهتر توضیح بده، با
مثال‌های بیشتر». Nothing on «معناها» is hidden.

- **A sentence says what kind of word comes out and how its meaning stands to
  the base**, and is precise to its rule: «دارای {پایه}», which seven rules
  shared word for word, said nothing about any of them. Where a rule's own
  examples mean different things, it gets one sentence per meaning (his
  answer to L10), under a new sense key; the first meaning keeps its key, so
  the loader rewords it instead of withdrawing it. **A meaning that belongs to
  another rule with the same affix is not added to this one**, nor a word
  another process builds (a plural, a compound with a noun): every split is
  checked against the rule's semantic tag and its siblings, and where the
  tag and the corpus disagree, the tag's meaning comes first (rule 44, sar-
  on a verb: "beginning" before "the head").
- **Two new placeholders, filled in code**: «{کارواژه}», the verb a stem
  belongs to (رفتن for رو), and «{می‌کند}», that verb in the present, third
  person (می‌رود): می, a half-space, the stem, and د, or ید after a stem
  ending in a vowel, read off its Latin (گو → می‌گوید, رو *rav* → می‌رود).
  They are filled only when the last step was applied to the verb's own stem
  or infinitive; a prefixed verb's stem (هم‌اندیش) leaves its sentence out
  rather than guessing its present. **Unconfirmed, ours**: whether a slot
  rule's «{کارواژه}» (the verb of the stem behind, گفتن in سخنگو) is what he
  wants, and the present of a verb like داشتن (می‌دارد).
- **Each sentence carries three to five examples**: the word, its Latin, one
  short plain explanation, and where it comes from — his table of 2 December
  first, then words the corpus attests, with how often, in how many texts
  and by how many authors, and whether Dehkhoda has the spelling. **Never an
  invented word presented as existing**: an example is in his table or the
  corpus has it, or the store refuses it; the `table` mark is checked against
  his table, not trusted. A word the sentence does not fit is
  kept and marked (`fits: false`, as بیگانه in the samples), not hidden.
  Under three attested examples a sentence must say why (`examples_note_fa`).
  Five at most of ours, but **every word of his table is shown**: where his
  table names six or seven (rules 111, 28, 82, 200), the sentence has them
  all; the store allows eight.
- **The counts are measured, not typed**: the examples file holds words and
  explanations; `tools/count_meaning_examples.py` writes the corpus (v22's
  `word_types`) and lexicon figures into `rules/meaning_examples_corpus.yaml`,
  and the loader joins them and refuses a word nobody counted. A count is of
  a spelling, not a reading; an example says so where it matters.
- **He decides on the sentence and its examples together** (migration
  0012). Accepting accepts both; correcting may reword the sentence and each
  explanation or drop an example, but not add one, since a word needs its
  source and counts; setting aside sets both aside. A decision records the
  examples it was made on, and is refused (409) when the examples or their
  note changed after the screen showed them, or when a screen names the draft
  but not the examples. The build screen still shows only accepted
  sentences; the examples are for his review and stay off it for now.
- **Decided sentences are untouched**: the loader leaves an accepted,
  corrected or rejected sentence and its examples exactly as he left them.

## 2026-12-06 — his principle applied to the open questions: four withdrawn, three added, L69 not asked

The project lead's word, relayed from HQ on 2026-12-06: «Ja, bereinigen», to a
proposal to withdraw what his own rulings settle, load the questions written
only in FOR_THE_LINGUIST, and put it live. His standing word of 2026-12-05
still holds: ask him nothing his documents or rulings already answer.

**The principle.** His rulings on L58–L60 (2026-12-05) each held the rule
over his example; on L59 he wrote «نام همواره در بهنویس با نویسه نخست بزرگ
نوشته می‌شود، نمونه‌هایی که برشماردی از سوی من اشتباه نوشته شده بودند». Where
a rule's own words decide a question, the question is withdrawn with the rule
quoted, the program follows the rule, and his examples that disagree are
corrected in `rules/behnevis_gold.yaml` (`book` keeps his letters, `ruled`
names the question), as on 2026-12-05.

**Withdrawn, each with the rule that settles it:**

- **L61** (capitals in a poem without full stops). Rule 24 says it in so
  many words: «رفتن به سطر تازه یا آغاز بیت تازه به‌تنهایی زمینه بزرگ‌نویسی
  نیست». Our proposal, a capital on every couplet, was built on 2026-12-03 and
  is taken back: a verse line now starts with a capital only where the poem
  starts (the text's first unit, or a verse unit after prose, as a poem inside
  the Golestan), and after a full stop the text has. On the four sample texts
  that is the ten couplet starts L61 counted, now small. His three poems in
  the book are punctuated by him («سجاوندی، پیشنهاد این بازنویسی است») and the
  corpus's are not, so the gold check's verse share falls (FINDINGS); the
  cause `b_verse_capital` is now kind a, owner «corpus»: the input's, not his
  rule's or ours.
- **L63** (rule 18's list, basí and xeylí, against basi and xeili). The list
  is the rule, and «xeili» is a slip twice over (rule 1 writes ey). Three
  words corrected: r19-046 and the Hafez poem twice. The program already
  wrote the list.
- **L64** (the vocative «ای», joined or apart). Rule 12: «پسوند «آ» و پیشوند
  «ای» در کارکرد ندایی‌شان به واژه می‌پیوندند», with Eydust as its own example.
  Our proposal was apart, against the rule, on the ground that «ای» calls the
  whole phrase; that is our reading, and the rule is his. The program now
  joins the vocative to the next word (`writing._joins`): capital where a nām
  follows (Eydel), small otherwise (eyke), save at a sentence's start. Three
  words corrected: r23-082 «Eyke az Mehr bibahrei!», Hafez «Eydel», Saadi
  «Eydust». L64's count for the corpus texts was 3 words.
- **L65** (rule 23's list joins azinruy; the examples write «az in Ruy»). The
  question's premise was wrong: rule 21 lists «az in Ruy» among the compound
  adverbs with a noun that are written apart, and rule 23 joins a compound
  only where it works as one conjunction. His examples agree with both. The
  program now leaves «az in ruy» and «az in ru» apart unless «ke» follows
  (`apart_phrases` in `rules/behnevis_writing.yaml`); «Azinruyke» stays
  joined. No example corrected.

**Stay open:** L62 (the glide y before the ezafe): rule 2 writes y where the
Persian script shows it, but rule 17's own examples write Gofteé and Xāneé,
so two of his rules disagree and the principle does not decide. L66 (Arabic
sentences): no rule.

**Added to the app** from FOR_THE_LINGUIST, where they were written on
2026-12-04 and never loaded: **L67** (ˈ after a consonant and at the end of a
compound's first part, 422 places in the bank's readings), **L67b** (ع at the
start of a compound's second part: a word's start or not, 43 places), both
blocking; **L68** (the vowel marks around a silent ع), not blocking.

**Not asked, because his documents answer them:**

- **L69** (pāyin, qavi, šenavāyi before a light verb). Rule 3 capitalises a
  word that is a nām or used as one; these are an adverb, an adjective and an
  adjective with the indefinite -í. The book writes them small and is right;
  the program's capital is our fault (the bank lacks قوی and پایین and reads
  شنوایی as the noun), recorded under OPEN_QUESTIONS S63.
- **L67, points 4, 6 and 7.** Point 7: rule 3 writes ˈ between two vowels and
  after a vowel before a consonant, so his Šāeré and Sadiyā are corrected to
  Šāˈeré and Saˈdiyā (r19-041, the Saadi poem). Point 6: rule 3's own example
  writes تأثیر Taˈsir. Point 4: rule 2 keeps the glide y for Persian words
  only («تنها برای واژه‌های فارسی است، نه در وام‌واژه‌های عربی»), so ئ in an
  Arabic word is rule 3's ˈ, as in its own example رئیس Raˈis: Dāˈem,
  Fāˈede. The program does not yet write 4 and 6, because the bank's readings
  lack the vowel or the place (dāym, tāsir); that is our and karbon's work
  (OPEN_QUESTIONS S63), not his question. Point 5 (which final اء is kept)
  stays in FOR_THE_LINGUIST for the one conversation at the end: it touches
  15 places and blocks nothing.

**L36 and L48 were answered** on the evening of 2026-12-05 (his «دو سنجه جدا و
همین‌گونه بمانند» and «همین اندازه بماند: واکه‌های کوتاه و تشدید، بی ساکن»),
each as proposed; nothing changes.

The app's questions screen now waits on five questions: L62, L66, L67, L67b,
L68.

## 2026-12-05 (night) — his four answers of the evening are built: rule 226, and his examples corrected by his rulings

The project lead's word in HQ, 2026-12-05: «آره، پیاده کن و ببر», for L28,
L58, L59 and L60 exactly.

**L28 is his rule 226, nām + nām = nām (N-145).** His words: «این دستور را
به عنوان دستور ۲۲۶ ثبت کنید». A row he adds by a ruling, not in a table of a
document, goes into a section of its own, `ruled`, in
`rules/affix_rows.yaml`: the four cells written as his table writes them, his
number, the question and his words. The id register and the pack are built
from it like any row, so the rule is generated, not hand-edited. When a later
version of his document carries the row, the map gives that row N-145 as a
continuing id; the `ruled` entry stays as the place the id was issued, and
the pack builds the table's row with the ruling attached (a test runs it).
Pack 0.3.1. The examples are the question's (Ketābxāne, Golāb, Ruznāme, Šabnam).
Sarāsar (N-104) stays retired: he chose `new_row`, not the option that
brought it back.

**It is bounded the way every rule with two free sides is.** Over the
dictionary it is every nām against every nām: 33,246 readings, 1.1 billion
words in one step. So it is reached only when both nouns are named
(`/compound?word=…&partner=…`), as N-104 was; a noun alone is not paired
with every other noun, and the build screen, which runs only the affix
rules, builds exactly what it built before (FINDINGS, this date). **No screen
names a second word yet**: the compound screen sends only the one word, so
rule 226 builds through the API and shows on the rules screen and on
«معناها», but no screen builds a compound with it (OPEN_QUESTIONS S61).

**A compound is written as one word.** The bank writes a nām with a capital,
so a template now drops the capital of every part after the first (*Ruznāme*,
not *RuzNāme*), and closes a silent ه with a zero-width non-joiner when
another part follows (خانه‌باغ), as a suffix already does. A verb template's
parts are stems in small letters whose final ه is a consonant, so they are
untouched. **Unconfirmed**, ours: آ at the start of the second noun is kept
(گلآب where the corpus writes گلاب), because both spellings are written and
no rule of his says which (OPEN_QUESTIONS S60).

**L58, L59 and L60 needed no change to the system**: each answer is what rule
11 and rule 3 say and what the system already wrote. What changed is his
examples. `rules/behnevis_gold.yaml` keeps the book's line in `book` and puts
the line as ruled in `behnevis`, with `ruled` naming the questions: 20 words
of 17 lines (L58 one, L59 eight, L60 eleven). Six of them his questions did
not list, because the system wrote them small too: his rule says *always*,
so *Yuro* after a numeral, *Edāme dād* and *Dard mikonad* are corrected as
well, and a test now checks every prose line for a small word after a
numeral. The three causes the gold check
sorted these under are marked `answered` and no longer given, so a
difference the old test would still find is sorted among our own faults. The
counting tools for the open Behnevis questions drop the three.

**Three words the L60 count named are not the nām of a compound verb**, and
the ruling is not stretched to them: *pāyin āmad*, *Gušé šenavāyi nadārad*,
*Del qavi dār*. They stay as the book writes them, and the difference is
ours (قوی and پایین are not in the bank; شنوایی is read as the noun). Put to
him with the rest (FOR_THE_LINGUIST L69).

**The four questions stay answered.** The loader leaves an answered question
alone and the screen shows only waiting ones, so nothing is withdrawn or
reworded; `rules/questions_fa.yaml` notes that they are built.

## 2026-12-05 (evening, later) — «معناها» shows only the drafts still waiting for him — **withdrawn the same evening**

*Withdrawn.* The request was misread: «tu bakhshe manaye dasturha» began a
question about rule numbers, and the project lead then said that nothing
should be hidden on the meanings screen. The change was reverted and the
revert put live (DEPLOY §36); «معناها» lists every sentence and its three
boxes again. The questions screen keeps the change of the entry below. What
follows is the withdrawn decision, as it was written.


The project lead made the same request for the rule-meanings screen («tu
bakhshe manaye dasturha»). `/meanings` asks the API for `state=draft` alone,
lists and counts only those, and no longer offers the boxes «پذیرفته» and
«کنار گذاشته» as filters or says how many he has decided. One box says how
many drafts wait. A sentence he decides stays where it was until he leaves
the screen, no longer counted; the next visit does not show it. Nothing is
deleted and the API is unchanged: `/api/meanings` returns every sentence but
the withdrawn, each with every decision, and `?state=accepted` or
`?state=rejected` narrows it, for us.

## 2026-12-05 (evening) — the questions screen shows only what still waits for him

The project lead, 2026-12-05: «what has been answered, hide it». The
linguist comes to `/questions` to answer, so it lists, counts and opens only
the questions in state `open` or `blocked`. The box «پاسخ داده شده» and its
filter are gone, not switched off; one box says how many wait and is a
figure, not a button. A link to an answered, withdrawn or deferred question
(`?q=L2`) opens on the first that waits, and the withdrawal and deferral
reasons are no longer shown on his screen. The one exception: the question he
has just answered stays on screen until he moves on, so he can read his
ruling back. **Nothing is deleted and the API is unchanged**: every ruling
stays in the store and is read by us through `/api/questions?state=answered`
and `/api/questions/{reference}`, which carries every ruling ever given. This
replaces the two boxes of 2026-11-20.

## 2026-12-05 — version 4 imported; what his own documents settle is done, not asked; meaning sentences are his to accept

The project lead, 2026-12-05: we follow the linguist, and ask him nothing his
own documents already answer. Settled here:

- **Ids and numbers.** Our V-/N- id is permanent and keyed to his fixed
  version-3 row; the number his latest version writes (`source.number`) is
  what every screen shows. A Persian text that cites a rule writes
  `{{rule:V-024}}`, filled with his current number at pack build, so it
  cannot go stale with his next version.
- **Withdrawn because his documents settle them**: L25, L26 (with L18 and
  L35), L43, L44, L45, L46, L47. Each withdrawal names the document
  («بهنویسی فارسی», the table of 2 December) and the program follows it.
- **The be- glide** (L25): be- takes y before ā, a, u or o, **only on a verb
  class** (nābesudkārvāže, kārbon-e yek, kārbon-e do), since the book's
  rules 2 and 5 speak of verbs. The decomposer removes it again. The scope is
  ours, unconfirmed (FOR_THE_LINGUIST).
- **kārnām counts as nām** (L26): `karnam_counts_as_nam` is on, at the cost
  measured in FINDINGS (one step +36%, the depth-2 pool ×13).
- **Numerals** (L47): a class `somar` with 28 words in `rules/numerals.yaml`,
  ours, unconfirmed, until the word bank has the group. صد, شصت and the
  hundreds stay loanwords as his bank files them.
- **-ār and -āk words in the participle group** get both kinds their rows
  build, since their ending alone does not say which; ours, unconfirmed.
- **A rule's base condition is read from the pack it was loaded with**, so
  two packs in one process do not share one table.
- **Meaning sentences** (L10, L10b, L10c): two tables, the sentences and an
  append-only record of his decisions (migration 0011). A sentence belongs to
  a rule and a meaning (`sense`); several per rule are allowed. States:
  draft, accepted, rejected, withdrawn. **Only accepted sentences reach a
  reader**; a word whose rule has none shows no meaning, as before. The
  drafts live in git (`rules/meaning_sentences_fa.yaml`) and the loader
  (`tools/load_meaning_sentences.py`, dry run unless `--apply`) never
  rewords or withdraws a sentence he has decided on. A sentence may use only
  «{پایه}» and «{معنای پایه}»; anything else in braces is refused, so no
  raw placeholder reaches a reader. The semantic tags' shared templates
  (`gloss_template_fa`) are no longer used.
- **A decision is on the wording he saw.** The screen sends the draft it
  showed; if the loader reworded it meanwhile the decision is refused (409)
  and he is told to reload. The loader and a decision lock the rows they
  change, so neither overwrites the other.
- **A meaning belongs to a word and its word class**, the key forms are
  grouped by: *raftār* built by V-011 and by V-012 are two words, and a
  sentence accepted for one says nothing about the other.
- **«{معنای پایه}» is the first sense of the base's Dehkhoda definition**,
  filled only for a word built in one step from a dictionary word; a sentence
  that needs it and cannot have it is left out rather than half-filled.
- **A cut definition says so** on every screen that shows one: «…» and a
  line that the rest is in Dehkhoda and karbon holds the first 200
  characters. The full definition is asked of karbon (UPSTREAM B17), not
  sent.

## 2026-12-04 (evening) — the vowel marks take rule 3's ˈ before they line up a reading

The project lead approved the fix the same day («Ja, beheben»).
`vowels.vocalise` runs each reading, and each variant, through
`glottal.place` before lining it up with the letters, so karbon's stand-in
vowel for ع is not read as the ع's own (شِعر, not شعَر). Reasons:

- **The fix is murfulu's, not karbon's.** The stand-in is karbon's
  convention, and UPSTREAM already records rule 3 as solved on murfulu's
  side; karbon needs no change. The written line and the marks now read ع
  the same way.
- **Open places stay as they were.** Where rule 3 does not name the place
  (after a consonant, at a part's start), the reading is lined up as it
  stands; the linguist's answer to L67 moves them. A placed reading that does
  not line up falls back to the reading as given; in Hafez that happens
  twice, both with ؤ, which the marks cannot line up either way.
- **ئ and ء follow along.** Rule 3 places ˈ for them too; in Hafez this
  changes one word, مسائل, to مُسائِل.
- **An own *a* that rule 3 takes for the stand-in loses its mark**
  (مُعربِد for مُعَربِد). Accepted: a missing mark only leaves the word as it
  was, a wrong one misleads; L68 asks the linguist.
- **Bounded work.** `vocalise` places only a reading that lines up as given,
  on at most 60 characters, with أ, إ, ؤ read as their seats; the walk in
  `glottal_ways.py` remembers dead ends. Found by the Codex review; the ways
  found are the same as before on every word of the Divan.

Ours and unconfirmed: FOR_THE_LINGUIST L68. Built on its own branch from
`main`, so it can be deployed without the ebook; the live app gets it only
after the project lead's OK.

## 2026-12-04 (third) — a red dashed box means one thing in both rows of the reading screen

On the live Golestan preface the project lead saw «منت» boxed red in the word
row (read unsure) and plain in the written line under it, where only words
with an open writing rule were red, and asked twice why: the two reds read as
contradicting each other. Ruled the same day («بله، درست کن»):

- **The written line boxes a form wherever the word row boxes a word it
  holds**, as well as where a writing rule is left open on it. Reason: red
  then says "look here" everywhere, and a reader (and the linguist) never
  has to learn two meanings for one mark. A reading a reader saved takes the
  word's box away above, so it does here too.
- **The box names its reasons**: «خوانش نامطمئن», «دستوری باز: …», or both.
- **Only the red is shared.** The written line keeps no green line or amber
  dots: it shows how the words are written, and the levels stay with the
  readings above it.
- **Each written form names all its words** (`words` in the API), so a word
  joined into another brings its doubt along. Before, a part named only its
  own word, and a joined را or می was invisible to the mark.

## 2026-12-04 (second) — the Behnevis work goes live before the linguist's answers, and the karbon request is posted

The project lead approved four actions in HQ the same day: push `main` with
the Behnevis work, deploy it, load questions L58–L66 into the live store,
and post the request for 34 base words in karbon's tracker. Done that day
(DEPLOY §30; the issue is kp-multiverse/karbon#9).

- **Live before the answers**, where S55 had planned to wait for them.
  Reason: the linguist answers L58–L66 in the app and sees the written line
  on the reading screen there, so both have to be live first; the messages
  to the linguist and the karbon maintainer go out afterwards and point at
  the app and the issue. The project lead sends them, not an agent.
- **Only the nine questions were loaded**; the dry run showed nothing else
  to change in the store.

## 2026-12-04 — murfulu applies Behnevis rule 3 itself, and the missing base words go to the linguist's review as a request

HQ relayed the project lead's ruling (2026-12-04): none of the bank's items
is a fault in karbon's code; the linguist gives the final approval; rule 3 may
be murfulu's writing rule; the missing base words go to the linguist's
approval queue in karbon.

- **murfulu writes ˈ for ع and ء** in the writing step
  (`murfulu/behnevis/glottal.py`, called from `writing.py` before the other
  word rules), from the Persian spelling and karbon's reading, instead of
  asking karbon to change its readings. Reason: karbon's readings already say
  where the ع stands (a vowel letter, rule D4 of its engine), the placement
  agrees with the dictionary's own vowel marks on 550 of 564 places (FINDINGS
  2026-12-04), and the measure lost no word in either half. Unconfirmed: our
  reading of rule 3, for the linguist (FOR_THE_LINGUIST L67).
- **A vowel karbon wrote for ع is its stand-in unless something shows it is
  the ع's own**: a vowel sign in the text, a vowel other than *a*, a long
  vowel before it, a doubled consonant after it, or a syllable that would be
  impossible otherwise. Reason: on the dictionary's marks the stand-in is the
  likelier reading of a lone *a*; the syllable check catches *taˈlq*.
- **Every final اء whose reading ends in *ā* is dropped**, though rule 3 says
  "some". Reason: all three of the rule's examples are of this shape, and the
  rule gives no test for which words keep the hamza. Asked in L67.
- **ئ read *y* before *i* counts as rule 2's glide** (پائیز *Pāyiz*), and gets
  a note for rule 2, not rule 3. A final ئی read without *y* stays open, since
  rule 2 says the yi spelling is for Persian words only.
- **What the rule does not place stays open, with a note on the reading
  screen**: ع or ء after a consonant or between consonants, at the start of a
  compound's part or after the article ال, a glide either rule might claim, a
  seated hamza read as *ā*, and any letter the ways of lining up disagree on.
  Reason: the project's rule that unclear cases go to the linguist as
  questions, not into a guess. The readings are left as karbon wrote them
  there.
- **An example that leaves out a ˈ rule 3 writes is the example against its
  own rule** (cause `c_glottal_unwritten`), when nothing else differs; with
  other differences, the rest decides the cause as before.
- **The karbon issue becomes a request**: add 34 base words to the lexicon,
  flagged for the linguist's review, one row per word with the linguist's form
  and a sentence of the book. Left out: forms murfulu builds itself, the 16
  readings the bank holds differently (B16, waiting for the linguist), the
  compound conjunctions and the present stem of دادن. The ع/ء section is
  dropped. Not posted; it goes upstream with the next batch on the project
  lead's word.

## 2026-12-03 (sixth) — the bank's families order the readings, the unmarked ezafe is written in prose only, and the reading screen shows the written line

HQ relayed the project lead's word (2026-12-03): fix the Behnevis errors that
are ours before anything goes to the linguist; general mechanisms only; a step
that helps the development half and hurts the held-out half is reverted.

- **The bank's word families are a second witness for a reading**
  (`murfulu/behnevis/families.py`, `ChoiceModel.probabilities(family=…)`).
  Reason: the editions mark vowels where a reading is unusual, so the marked
  corpus alone prefers *Gel* to *Gol*. The family is worth as many answers as
  it has words, at most as many as the marked corpus gives, at least the
  model's prior strength. Capped at its size because an uncapped family made
  silence count as a tie (a reading marked 30 of 30 times fell to the middle
  level). It **orders** the readings and never raises the number shown: the
  confidence is the lower of the weighed and the answers-only estimate, since
  the family counts are not calibrated against anything. Switch:
  `Transcriber.use_families`.
- **Verbs by place take three more cases** (FINDINGS 2026-12-03, sixth): a
  letter guess takes the stems' verb form, a pronoun with a copula ending at
  a clause end, the vocative «ای» as a clause boundary. Reason: each is a
  general test on the place, measured on both halves with no word worse.
- **Rule 13 in prose writes the preposition** where the transcriber read the
  noun spelled the same way, unless a determiner stands before it or a finite
  verb after it; verse keeps the open note. Unconfirmed, a proposal for the
  linguist (FOR_THE_LINGUIST, the proposals of 2026-12-03, sixth).
- **The unmarked ezafe is written in prose only, noun or adjective plus
  adjective** (`murfulu/behnevis/ezafe.py`, `unmarked_ezafe: prose`). Reason:
  the measure of false ezafes. Prose: 6 of 6 right on the examples, none on
  the corpus. Verse: 2 of 3 wrong on the corpus. A noun after a noun was
  dropped from the analysis after 5 wrong of 9. A wrong é in a correct line is
  worse than a missing one (DECISIONS 2026-12-03, third), so recall is given up.
- **The reading screen shows the line as the rules write it**, under each
  line, left to right, each Latin form isolated, and marks a word with an open
  rule as it marks an unsure reading; the word's panel lists its rules. The
  API gives `written_parts` per line and a Persian label per note. Reason: the
  linguist will test the system on this screen, and the rules' output was
  invisible there. The line follows the program's readings, not a reading a
  person saved.
- **The counts behind the Behnevis questions are re-measured after every
  round of fixes with one command** (`tools/behnevis_questions.py`, recorded in
  `rules/behnevis_question_counts.yaml`, workflow in `docs/RULE_PACK.md`). It
  fails when a count moved, a question's difference is gone, or the Persian no
  longer states a count of the book's examples. Reason: HQ relayed the project
  lead's point that fixes change the questions. The Persian stays written by a
  person; the tool says what to reword, it does not reword.

## 2026-12-03 (fifth) — the differences from the examples sorted by cause, the examples split in two halves, and the Behnevis questions asked one problem at a time

HQ relayed the project lead's word (2026-12-03): send the linguist nothing
for now; first fix what is ours, then put the rule's problems into the app,
each with examples and a proposal that generalises.

- **The examples are split into a development and a held-out half**
  (`rules/behnevis_gold_causes.yaml`): rules 20, 21 and 23 and the poems of
  Khayyam and Saadi are held out, whole rules and whole poems on one side.
  Fixes are designed on the development half only; the held-out half is
  measured and quoted. The split was fixed after one full listing had been
  printed, which is said wherever the numbers are.
- **Every difference gets one cause, by a general test** on the word, its
  neighbours and the bank (`murfulu/behnevis/gold_causes.py`), in three kinds:
  a (ours or karbon's, with the owner), b (the rule is unclear or does not
  cover the case), c (the example contradicts its own rule). No list of the
  examples' words, so the sort repeats on the next version of the book.
- **Verbs are told from nouns by their place** (`murfulu/behnevis/verbs.py`),
  with the book's conjugation chapter as data (`rules/behnevis_verbs.yaml`,
  unconfirmed). In prose the letters of a reading change only at a sentence's
  end or for a participle before an auxiliary, elsewhere only the case; in
  verse never the letters. A settled verb's confidence is capped at 0.8, so
  the reading screen shows it at the middle level, never as sure.
- **-í is written where the place shows it** (before a relative «که», after
  «یک», before a numeral), and **the ezafe before a personal pronoun** unless
  «را» follows the pronoun. **The unmarked ezafe in general stays unwritten**:
  a noun before a noun or an adjective looks the same as a noun at a clause's
  end followed by the next clause, and without a sentence parser no test on
  the words alone keeps false ezafes rare. The pronoun case is the one where
  the place decides; the rest is counted (30 words of the examples), not
  guessed.
- **A fixed conjunction of rule 23 is written as its list writes it**
  (*barāyeinke*), not assembled from its parts.
- **Two proposals are built until the linguist answers** (the working rule):
  L61, each couplet of an unpunctuated poem starts with a capital, and L62, the
  glide y as the Persian spells it. Both are marked unconfirmed in the code.
- **Settled here rather than asked** (from the sample file's questions of
  2026-12-03, which block nothing): the second rule 3 stays «3b» in the code
  and «۳ (دومین)» in the lists until the book renumbers it; rule 24's reference
  to "rule 17" for the comma is read as rule 19, the comma rule of version 1;
  «Bārf» (twice in rule 23) is read as a typo for *Barf* and not counted; the
  sample file as a whole goes to the linguist with the lists when the project
  lead says so, not as a question in the app.
- **The rest became L58–L66 in the app**, one question per problem, each with
  examples from the book and the corpus and the words each option would
  change, counted in code (`tools/behnevis_proposals.py`). They replace L56
  and L57, which were never in the store, so nothing is withdrawn. L55 stays:
  it is about the word-formation rules of 2026-12-02 and blocks their import,
  which stays undone.
- **karbon's gaps stay karbon's**: the 87 words the bank lacks or reads
  otherwise go to UPSTREAM B15 and B16 as measured notes; no reading list is
  made here from the examples.
- **The work stops at the next component**: a reading prior and a sentence
  parser are described with their expected gains (FINDINGS 2026-12-03, fifth),
  not built.
- **The questions are readable on a phone** (HQ, after looking at the
  screenshots): a question's examples are written as a Markdown table in its
  text and shown as a table, at phone width a two-line block per example; every
  Latin run in a question or an option is set left-to-right, with the Latin
  comma and full stop of a quoted Behnevis sentence inside it
  (`web/src/text/latinRuns.ts`); the proposal paragraph stands on a tinted
  ground. At phone width the feedback button sits at the end of the page
  instead of floating over the text; on wider screens it stays in the corner.
- **The questions name the linguist's document as the linguist does**
  (the project lead): not «کتاب» but «بهنویسی فارسی». The examples' column
  is «نمونهٔ شما در بهنویسی فارسی», the questions and proposals say
  «نمونه‌های شما در بهنویسی فارسی», and the choices, which the linguist
  picks in their own voice, say «نمونه‌های بهنویسی فارسی». The English
  docs keep "the book" as their short name for it.

## 2026-12-03 (fourth) — «است» is read as a function word, «ۀ» is keyed as ه, and the system is measured against the linguist's examples

HQ relayed the project lead's word (2026-12-03): fix «است» and measure
version 1 against the linguist's own examples before the sample goes out.

- **«است» goes into `rules/function_word_readings.yaml` as *ast*,** not into
  `rules/function_words.yaml`. The first list is the transcriber's only; the
  second also decides how the corpus counts a spelling, and leaves verb forms
  to the inflection analyser on purpose — which does not read است. The tie
  rule (`ranked`: alphabetical, capitals first) stays: changing it would move
  every tied word, not this one. The reading is the book's own (*Ketāb ruyé
  Miz ast.*), so it is not only this project's proposal. Only است: the other
  verbs read as nouns are measured, not changed (FINDINGS 2026-12-03, fourth).
- **`transcribe.key` keys «ۀ» and «هٔ» as ه.** At the key, not in
  `corpus/wordtypes.normalise`, which would change the corpus counts and the
  index. The writing rules still see the ezafe, from the word as written.
- **A gold set and a measure, kept for every new version of the book.**
  `rules/behnevis_gold.yaml` (examples and their Persian),
  `murfulu/behnevis/gold.py` (the comparison, tested without a model),
  `murfulu/behnevis/gold_read.py` (the system's side, through
  `serve.annotate` only, so an older state can be measured with these two
  files copied into it) and `tools/measure_behnevis_gold.py` (`run`,
  `report`). Choices in it: only sentences, not word lists; the Persian of a
  prose sentence the book does not give is written here in ordinary
  unvowelled Persian — half-spaces, «را» apart, no kasra for the ezafe, the
  hamza over a final ه before an ezafe as the corpus writes it, the
  linguist's commas — and marked `reconstructed`; a word the book seems to
  have wrong is listed as `unsure` and not counted; each differing word gets
  one verdict, in the order reading, ezafe, capital, rule (joining where the
  word boundaries differ), and the ezafe is counted a second time across all
  verdicts, since not guessing it is a decision whose cost should be seen.
- **The unmarked ezafe stays unguessed** (DECISIONS 2026-12-03, third).
- **The sample file is made anew, not overwritten**: in Drive
  `بهنویسی_نسخه_۱_روی_نمونه‌های_کتاب_و_نمونه‌متن‌ها_۲۰۲۶۱۲۰۳.docx` beside the
  afternoon's, opening with the linguist's examples (the system's line, the
  linguist's in green, differences bold) and nine questions at the end.

## 2026-12-03 (third) — the linguist's version 1 numbers the Behnevis book, and its writing rules are applied to running text

The linguist sent «نسخه ۱» of the Behnevis book on 2026-12-03 at 17:19 to be
applied (filed as version 12). Built as follows, locally; nothing is
deployed. The parts marked *unconfirmed* wait for the linguist (L56).

- **What the linguist reads uses the linguist's labels.** From version 1 the
  linguist numbers the book's versions. The register keeps the project's
  numbers (8–12) so that every version has one, and records the linguist's
  name beside them (`linguist_label`: «پیش‌نویس ۱–۳» for 9–11, «نسخه ۱» for
  12). Persian change lists and the Drive file names use the labels; the
  copies of the three drafts in Drive were renamed from «نسخه_۹–۱۱». Reason:
  a «نسخه ۱۰» beside the linguist's «نسخه ۱» would read as a later version.
- **Version 1's writing-rule numbers are the fixed ones.** It moved the
  drafts' 24 rules to 3–26, so the drafts are compared with it by content
  (`tools/diff_behnevis_document.py --by-content`); a paragraph of the book's
  text that became a numbered rule is reported as such, not as a new rule.
  `rules/behnevis_areas.yaml` is numbered as version 1 and maps the drafts'
  numbers through `draft_numbers`. The second rule numbered 3 is «3b» until
  the linguist gives it a number (*unconfirmed*; we propose 27).
- **The writing rules are applied where the words and their order show
  them** (`murfulu/behnevis/writing.py`, lists copied from the rules'
  examples into `rules/behnevis_writing.yaml`): «را» and the endings written
  apart join the word before (rules 10, 8, 14, 20); a verb's prefix and a
  particle before it join the verb (4); «به», «از», «برای» join a pronoun
  (11); a preposition takes *é* (13); the rule-18 list writes *-í*; fixed
  conjunctions are one word (23); a sentence starts with a capital (3b in
  prose, 24 in verse). Where the words alone cannot decide, the word gets an
  **open note with the rule's number**, never a silent guess. `serve.annotate`
  sets each line's `written` and each word's `written` and `rules`; the
  reading screen does not show them yet. *Unconfirmed* as a whole.
- **The ezafe is written only where the text marks it** (a kasra, ـٔ or ۀ).
  Finding an unmarked ezafe needs the sentence's structure; writing none is
  visible and honest, guessing would put wrong *é*s into correct lines.
- **The sample marks what the system calls unsure, below 0.7** (`serve.MID`),
  so the linguist sees the words the reading screen marks; the 0.7–0.9 band
  is counted in the German summary only. At 0.9 half the words were marked,
  too many to read through.
- **The German summary of a book version moved** to
  `murfulu/rules/document/behnevis_summary.py`, to keep files under 400
  lines.

## 2026-12-03 — the version of 2026-12-02 is read by content, and the Behnevis book by writing rule

Two documents arrived on 2026-12-02 and 2026-12-03 (filed as word-formation
version 4 and Behnevis versions 9, 10 and 11; `rules/document_versions.yaml`).
Built as follows; the parts marked *unconfirmed* wait for the linguist
(FOR_THE_LINGUIST L55).

- **Version 4 of the word-formation rules is matched by content, not by
  number.** It was written the day before the numbers were fixed: rules were
  put in where they belong and every number after them moved (66–114 became
  69–117, 206–208 became 66–68, and so on). Compared by number, only 64
  rules match: 139 read as renumbered and 13 numbers as given to another
  rule. `tools/diff_rule_document.py --by-content` matches the rules by what
  they say instead (`murfulu/rules/document/realign.py`):
  every rule keeps its fixed number from version 3, the document's number is
  shown beside it and, on import, recorded as `written_as`; a new rule takes
  the next free number, 230. *Unconfirmed*: the linguist may prefer that the
  next version write the fixed numbers back, or that the project accept the
  document's numbering once; the change list asks.
- **The stress accent does not hide a rule.** Version 4 writes the stressed
  suffix *-í* where version 3 wrote *-i* (Behnevis rule 16). Similarity for
  pairing ignores the acute accent (`read.unstressed`); the accent is still
  reported as a change. A pair matched only by resemblance (below 0.8) is put
  to the linguist as a question, never taken as settled.
- **Version 4 is compared, not imported.** A trial import on 2026-12-03 went
  through mechanically and was reset. It would leave 9 rules flagged for an
  expert's check: 5 by the new class name *Čonidekārbahr*, which the parser
  does not know, 1 by a typo (*Čonvāče*), 1 by the merged rule's base
  (*kamtar bā Konunkārbon*) and 2 by new semantic tags. Those are the
  linguist's to settle, with the five resemblance pairs and the rules folded
  into the new rule 230, before an import makes sense.
- **The Behnevis book is compared by writing rule, paragraph and table cell**
  (`tools/diff_behnevis_document.py`, `murfulu/rules/document/behnevis.py`).
  From version 9 the Behnevis document is a whole book: terms, declension,
  conjugation, and chapter 4 with the letter table and 24 numbered writing
  rules. The writing rules are compared by their numbers, which the same
  agreement fixes; the rest paragraph by paragraph; the nine tables cell by
  cell. Nothing is imported: the book feeds no stored transcription.
- **What the Behnevis book feeds, decided from the code**
  (`rules/behnevis_areas.yaml`): the letter table and the sounds of the
  letters belong to karbon, which makes the word bank's Latin forms
  (docs/OWNERSHIP.md); version 11's rule that ع and ء are written *ˈ* is the
  ruling UPSTREAM A19 asked for, except that it leaves the mark out at a
  word's start (*Elm*, *Ālam*). The writing rules land mostly on murfulu's
  automatic Behnevis for running text, which writes one Latin word per Persian
  word and so applies none of the rules that join words Persian writes apart:
  «کتاب را به من … از آنجا که رفته است» comes out as twelve words, where rules
  6, 8, 9 and 21 ask for *Ketābrā*, *beman*, *azānjāke*, *rafteast* (checked
  on 2026-12-03 with `search.texts.tokens`); rules 3, 13, 14, 15 and 16
  also touch the word formation; rules 17, 23 and 24 touch nothing here.
  Chapters 1–3 are the grammar's terms and paradigms: the class names in
  `murfulu/rules/source_text.py` and the verb forms in `behnevis/inflect.py`.
  Nothing in the code changes now; each change is taken up when it is
  confirmed.

## 2026-12-03 — the linguist's rule documents are versioned, and a new version is read rule by rule

The linguist sends the whole rules document again with every change, and each
version so far was transcribed from scratch. The project lead approved on
2026-12-03 a way to read a new version as a list of changes instead:

- **A rule's number is fixed.** It is never reused and never renumbered; a
  new rule takes the next free number (after 229, 230); a dropped rule stays
  on record as dropped. The document of 2026-11-19 is the first that numbers
  its rules, so the numbers count from it.
- **Every version is filed, never overwritten.** In the archive's
  `Forschung/`, one folder per document family (`Wortbildungsregeln/`,
  `Behnevis-Regeln/`) holds each version as a copy with its number and date in
  the file name, and a register beside them (`Versionsregister.md`): version,
  dates, sha256, what it replaces, which rule-pack release uses it. Where the
  linguist numbers a version («ویرایش ۸») that number holds; otherwise the
  project numbers in the order received. The repository's side is
  `rules/document_versions.yaml`, which also names the document versions each
  rule-pack release is built from (`tests/test_document_versions.py`). A
  version is found by its sha256, never by its file name.
- **Only what changed is imported.** `tools/diff_rule_document.py` matches a
  new .docx against the stored transcription by rule number and reports new,
  changed, dropped and renumbered rules: in Persian for the linguist, one line
  per rule (old → new), and in German for the project lead. With `--import`
  it takes only the new and changed rows; every other row stays byte for
  byte, and a dropped row stays, marked `dropped_in`.
- **A renumbering is never accepted silently.** The same rule under another
  number, a number given to another rule and a new rule without a number each
  stop the import until a person decides: `--keep-numbers` holds the fixed
  numbers and records the document's own as `written_as`; `--accept OLD=NEW`
  takes one renumbering. Rules that only look alike are offered as hints and
  never acted on.
- **A new rule's id family follows its base**: V when every base it names is
  a verb class, N when it names a nominal class, and a person decides
  (`--family`) when it names none. This agrees with 54 of the 55 ids issued on
  2026-11-19; the 55th, row 99, names no base.
- **Once a week, then the linguist confirms.** New versions are gathered and
  imported in one batch about once a week, and the linguist confirms the
  change list after each import. Nothing goes live before the linguist has
  confirmed it and the project lead has said so.

The first test was the draft of 2026-11-18 against 2026-11-19 (FINDINGS
2026-12-03); the change list is `docs/rule_changes/`. The draft carries no
numbers, so the tool matched it by content and refuses to import from it.

## 2026-11-23 (second) — no funding details in the public docs

The project lead asked that the public repository carry no funding details:
which applications were made, amounts, deadlines, and where the papers are
kept. FINDINGS lost the section that summed up an application, and IDEAS lost
its paragraph on one and its funding wording. What those passages said about
the work itself stays: a language-agnostic core with swappable rule packs and a
small German pilot were part of the plan from the start. Six more docs
(FRONTEND, OPEN_QUESTIONS, RESEARCH_SCORING, REVIEW, SEARCH, USER_JOURNEYS)
no longer name the application; where they cited it for a goal, such as open
outputs, accessibility or compounding, they now give the goal as the project's
own. The git history still holds the old text.

## 2026-11-23 — the README: a language-independent engine, told through one example

The project lead asked for a README that a first-time reader understands in
two minutes: what murfulu describes (how words are built, stem and affixes as
rules), that the description is meant for any language, and what the
knowledge feeds. **It now opens with one pattern side by side**: *lesen*,
*lesbar*, *Lesbarkeit*; *read*, *readable*, *readability*; خواندن، خوانا،
خوانایی. The Persian chain is what the engine builds today (*xān* V-024 *xānā*,
then V-025 with the glide G-02, *Xānāyi*), and V-024's and V-025's own
examples (*dānā*, *Dānāyi*, *Tavānāyi*) are the ones the README cites.

- **What it must not claim.** Persian is the only rule pack; German is said
  to be planned and not to exist; English is an illustration. The uses are
  said to be mostly unbuilt, with the prototype's first versions named (the
  reading screen, the Windtelefon run of FINDINGS session 24). Speech: murfulu
  proposes the readings the grammar allows and does not choose; the README
  says that a language model read more words right than the reading screen's
  own model in the first test (FINDINGS 2026-11-22), without the figures.
- **The *Try it* block is unchanged**, because it is a test
  (2026-11-07, `tests/test_readme_example.py`); its sentence now says 36, the
  count the block prints, where the old text said 38.
- **The AI-use sentence no longer says commits carry a `Co-Authored-By`
  line.** None of the public history does; the sentence that remains says we
  use AI assistants and who answers for each change.
- **Counts brought up to date**: the word bank (58,983 words, karbon 1.3.2,
  for the 45,600 of the old lexicon) and the tests (more than 4,000, for
  about 2,900).
- **The README presents Murfulu as a language-independent word-formation
  engine** (project lead, the same day): its first paragraph says so, and
  *Why it is fundamental* says why one engine with one rule pack per language
  serves many tools. The limits stay beside the claim: Persian is the only
  language that works; the rule format still names Persian word classes and
  the engine still writes the Persian script with joins only Persian needs.
- **The README is in English only** (project lead, the same day). The short
  German summary that stood in it is gone.

## 2026-11-22 (sixth) — the pish before *ow* stays

The entry below left one point to the project lead: whether *ow* keeps the
pish (نُو) or takes the zabar back (نَو). Asked, the project lead left the
choice to the agent: «You pick yourself». **The pish stays.** No code changes;
this is what has been served since DEPLOY §29.

- **It is the same rule as the zir before *ey*.** The project lead took وَی
  over *vey* for a wrong pronunciation. نَو over *now* is the same sight: a
  mark that says *a* over a reading that says *o*. One rule for both — the
  mark is the vowel the reading writes — is easier to trust than a rule with
  an exception.
- **Inside the app the pish cannot be misread as a long *u*.** A long vowel
  takes no mark: *nu* is نو and *dur* is دور, *now* is نُو and *dowr* is دُور.
  So a pish before و only ever stands for *ow*. (In fully marked Arabic a
  pish before و is the long vowel; here the Latin reading stands beside every
  marked word.)
- **Nothing in the bank needs the zabar to tell two readings apart.** *ey*
  had *ay* beside it (*vey*, *vay*); for *ow* the bank holds one reading
  written with *aw*, a name (*Nawid*), against 1,029 with *ow*.
- **Against it**, and why this is not the last word: the dictionary's own
  marks in the bank print a zabar before *ow* on 792 entries and a pish on 55
  (FINDINGS 2026-11-22, *third*). That is the older convention, and the
  linguist may want it. L48's third point asks him; his answer overrules
  this, and the zabar goes back in one line of `murfulu/behnevis/vowels.py`.

## 2026-11-22 (fifth) — before a diphthong, the mark of the vowel the reading writes

The project lead sent the reading screen's وَی with *vey* under it and asked
whether it was a fault: «pronunciations. it should be vay — or with kasre».
It was the rule of 2026-11-21 doing what it said (a zabar before *ow* and
*ey*), and the rule was wrong by its own second condition, that the marks
come from the reading so the two scripts always agree: a zabar stood over a
reading that says *e*.

- **The reading stays.** *vey* is the bank's reading for the pronoun (جانام);
  *vay* is in the bank too, as a suffix and as a cry (FINDINGS 2026-11-22,
  *third*). karbon's readings are the recorded ones and are not changed here.
- **The mark follows the reading** (`murfulu/behnevis/vowels.py`): a zir
  before *ey* (وِی، پِیوَند), a pish before *ow* (نُو، دُولَت), a zabar before
  *ay* and *aw* (وَی *vay*, کَی *Kay*). So the bank's two words no longer look
  alike, and shown side by side as variants they take no mark, as any two
  readings that disagree.
- **The pish before *ow* is our extension.** The project lead spoke of *ey*;
  the same contradiction stood over every *ow*, so both are changed. The old
  dictionaries mostly print a zabar there (FINDINGS), and it goes back in one
  line if the project lead or the linguist wants it.
- **Reading a source's own marks is unchanged** (`search/harakat.py`): a
  text that writes وَی or نَو with a zabar is still matched to *vey* and *now*,
  as editions print them.
- **Unconfirmed**, as the whole rule is: L48 carries it as a third point, and
  the question's wording in the app says the new rule
  (`rules/questions_fa.yaml`; loaded on the server with the deploy).

Display only, as before: nothing marked is stored or matched, and the API
makes the marks at each request, so no data file changes. **Served since
2026-11-22** on the project lead's «Yes, publish» (DEPLOY §29), the question's
new wording loaded with it; before that, the Python tests green and the
reading screen looked at with a local api against the local stack at phone
width.

## 2026-11-22 (fourth) — the reading screen's legend opens on its marks, without the three sentences above them

The project lead asked for the paragraph above the legend's marks to be
removed: «زیر هر واژه، خوانشی آمده که برنامه برای همین سطر پیشنهاد می‌کند.
شکلِ آن نشان می‌دهد برنامه چقدر مطمئن است. روی هر واژه بزنید تا خوانش‌های
دیگر را ببینید و خوانش درست را برگزینید یا خودتان بنویسید.» No reason was
given, and none is guessed here. It is gone from the legend shown where the
automatic reading is on (`Reader.tsx`); the four marks with their ranges and
the star's sentence stay as they were. That a word can be pressed is still
said once, in the screen's introduction («روی هر واژه بزنید تا خوانش‌هایش را
ببینید»). The legend of a text without the automatic reading is unchanged.
**Served since 2026-11-22** on the project lead's «آره، منتشر کن» (DEPLOY
§28); before that, the unit tests green and the reading screen looked at
against the local stack at phone width.

## 2026-11-22 (third) — a spelling's count says what it is worth, and «شواهد» opens on the lines on both tables

The project lead read «همین حروف در ۱۶۵ متن» in the «در پیکره» column, could
not tell what it meant, and asked for clearer wording and for the evidence to
be visible in that part of the screen too. Two choices, in the interface only
— no API change, no new data. **Served since 2026-11-22** on the project
lead's «آره، منتشر کن» (DEPLOY §27); before that, the unit tests green and
both tables looked at against the local stack at desktop and phone width.

- **The cell.** A count that is only the spelling's (`level: spelling`) reads
  «۱۶۵ متن» and under it, smaller, «شاید واژه‌ای دیگر با همین املا» (one line
  on a phone, where the cell has the row's width): the count first, as on
  every other row, then what it is worth. The old wording said whose count it
  was — the letters' — and left what follows from that to the reader.
- **One word for it, «املا».** «حروف» and «املا» stood side by side on the
  two tables and behind their «شواهد». Now: the chip «فقط همین املا», with a
  sentence in its ⓘ saying what that is and why (the script does not write
  the short vowels); the field's «۱۶۵ متن، شاید واژه‌ای دیگر»; the reason's
  «املای این واژه در ۱۶۵ متن آمده است، ولی شاید آن‌جا واژه‌ای دیگر با همین
  املا باشد»; «شمار برای همین املا است»; the note above the lines. Left as
  they were, because they say something else and were not asked about: the
  search screen's «فقط با همین حروف» and the word page's «حروفشان با این
  واژه یکی است».
- **The build table: «شواهد» opens on the lines.** Where the corpus has
  lines for the word (`hasLines`: not level *none*, not a function word's
  letters) the «پیکره» field is open already. Before, «شواهد» gave a sentence
  and three closed fields, and the lines were a second press on one of them —
  a reader pressing a button named *evidence* did not find any. Still one
  request per row a reader opens and none as the table loads (tested); the
  other two fields stay a press away.
- **The compound table: the same lines.** Its «شواهد» said «املای «دلبر» در
  ۲٬۹۲۳ متن از ۱۹۱ نویسنده آمده است» and listed nothing to check that
  against. It now lists the build screen's own panel under its sentences
  (`CorpusLines`, which takes any spelling with its count).

## 2026-11-22 (second) — a star on a reading the bank lacks, and the linguist's confirmation before a reading goes to karbon

The project lead, 2026-11-22: the aim is a reading screen that is green
everywhere after a while; karbon's readings are the official ones, so the
screen must show whether a reading is recorded there; and of what the
linguist confirms in murfulu, the readings karbon lacks — the spelling
altogether, or only this reading — are gathered with an example and given to
karbon as an issue after a while, done officially with the linguist. «هر دو
را بساز». **Served since 2026-11-22** on the project lead's «آره منتشر کن»
(DEPLOY §26); it needed no new data file and no new setting (FINDINGS
2026-11-22 *second*; OPEN_QUESTIONS S54).

- **The star.** `/texts/{id}` says for each word which readings the bank
  itself holds (`auto.bank`, beside `known`, which also counts the
  function-word list). A reading shown under a word that is not among them —
  the model's, or one a reader saved there — carries a star, *\*konam*, in
  the reading's own colour; the word's label says «در بانک واژه نیست», the
  legend says what the star means, and the word's panel says it in a
  sentence. An API that does not send `bank` marks nothing.
- **The list** (`GET /texts/karbon`, `/texts?view=karbon`, linked under the
  opener, from the legend and from the panel's sentence;
  `behnevis/proposed.py`): one row per spelling and reading the bank lacks —
  a reading readers typed or decided that neither the bank nor the
  function-word list holds, and the function-word list's own readings the
  bank lacks. Two groups, by what the bank lacks: the spelling altogether
  (`missing`), or this reading of a spelling it holds (`reading`, with what
  the bank has). A row shows how often it was saved, what it was decided
  for, and up to three lines with the word underlined and «در متن ←»; a row
  with no line of its own borrows the measured list's examples for its
  spelling. A row leaves the list when the bank comes to hold the reading.
- **The confirmation.** A row's button, «زبان‌شناس تأیید می‌کند», writes one
  more feedback record on `spelling:latin` (`verdict: good`, `kind:
  reading_confirmed`); «برداشتن تأیید» writes one marked `withdrawn` (with
  `verdict: unsure`) that names the confirmation it takes back. The newest
  for a spelling and reading counts. The list filters by confirmed or not.
- **Only what was confirmed goes to karbon.**
  `tools/export_reading_proposals.py --confirmed` writes the text of one
  issue: the confirmed readings in the list's two groups, each with what the
  bank has, how often it was proposed, what it was decided for and one
  example, and the lexicon it was checked against. The tool's list without
  the flag is as before, for looking at everything proposed. Opening the
  issue stays on the project lead's word.
- **A saved reading carries its line** (`line_text`, the line's words joined
  by spaces as the screen counts them), so the example is the line it was
  read in. A reading saved before has the word between its two neighbours.

**Decided here, under the working rule, unconfirmed:**

- *The star marks the exception.* Asked for was a sign of what karbon holds;
  the star marks what it does not, because the mark should be what is left
  to do — a text all of whose readings are recorded shows none — and because
  an asterisk before a form is the linguist's own sign for one that is not
  attested. In one ghazal it stands on 47 % of the words (FINDINGS).
- *A function word's own reading is starred, and is a row of the list*,
  where the bank lacks it (11 of the list's 45). The rule of 2026-11-14
  stands beside it: a pick of such a reading still teaches the model and is
  not put on karbon's list by the pick; it is there because the list holds
  it. Confirmed, it goes into the issue marked *function word*.
- *A confirmation is a button, not an identity.* The app has one account
  (2026-08-17) and cannot know who presses; the button says in words whose
  confirmation it records, and it is kept apart from the proposals so that a
  reader trying a reading out does not send it to karbon. Whether that is
  enough is S54.
- *It can be taken back, so it does not ask twice* — unlike «این خوانش
  نادرست است», which cannot.
- *The Persian words* of the star, the list and the button are ours
  (FOR_THE_LINGUIST L53).
- *The automatic suggestions* (the entry below, served the same night) put
  a reading the bank lacks into the field where a person types one; saved,
  it is a row of this list like any typed reading, and waits for the
  linguist's confirmation like the rest.
  — project lead (show what is karbon's; gather what the linguist confirms
  and karbon lacks, with an example, for one issue); engineering (the star
  on the exception, the function words, the button, the record, the list)

## 2026-11-22 — an automatic suggestion beside each of the most frequent unsure spellings, shown and never applied

The project lead asked for a reading made offline for each of the 2,000
listed unsure spellings, with its measured confidence, shown on the list and
on each spelling's panels so a person can accept it with the existing decide
controls (FINDINGS 2026-11-22). **Built on a branch, not deployed**; the
plan is DEPLOY §25 (OPEN_QUESTIONS S53).

- **Shown, never applied.** Nothing is decided, picked or saved by a
  suggestion. A row of the list (`/texts?view=unsure`) shows «پیشنهاد
  خودکار: *reading* (۸۸ از ۱۰۰)»; the row's panel and the reading screen's
  word panel show a box with the reading, «در آزمون، از هر ۱۰۰ پیشنهاد با
  این اطمینان ۸۸ تا درست بود», the three words it was read in, what the
  editions' marks say of it, and, folded, how it was made and its limits.
  The box's button only fills the panel's own controls; the person still
  chooses the reach (only here, after or before a word, everywhere) and
  presses ثبت. Decisions act at a model rebuild someone starts, as before.
- **Taken up through the controls a person already has.** Where the panel
  offers the reading, it is marked «پیشنهاد خودکار» among the choices and the
  button picks it; where it does not, the button puts it in the field where
  a person types a reading — as the bank writes it, where the bank holds it
  (*Bud* for *bud*, so the model learns it), else as suggested, and then it
  goes to karbon's list like any typed reading. Where several offered
  readings match (*Xod*, *xod*: the suggestion writes no capitals), there is
  no button and the box says the person must choose.
- **Matched** without case, accents, the line's ezafe (*sar-e* → *sar*) or
  the mark for ع (`suggest.folded`, and the same in `suggested.ts`), since
  within one spelling the letters are the same.
- **The confidence shown is the band's measured share**, rounded to a number
  of 100; the 95 % lower bound is served and in the report, not on screen.
- **The editions' marks** are quoted where the reading can be lined up with
  at least five marked places, with a warning when it fits fewer than half;
  not repeated where the panel's own note already gives the same count for
  the same reading. Where the bank holds one reading and the suggestion another, the
  box says so.
- **The file** is `behnevis-suggest-v22.json` beside the model, gitignored
  (its rows quote corpus words), written by `tools/import_reading_suggestions.py`
  from the offline readings after checking each row against the list —
  spelling, rank, kind, the example line, the certainty's band — and
  measuring each reading on the marked corpus (`behnevis/offline.py`); the
  report is `data/behnevis-suggest-v22.md`. `deploy/server.sh data` sends it
  with the list. `MURFULU_BEHNEVIS_SUGGEST=off` hides the suggestions without
  removing anything; a file for another corpus version than the list's, or
  one that cannot be read, is not served and the list works as before.
- **No model or vendor is named**, on screen or in the repository: the
  screens say «پیشنهاد خودکار», the docs *a language model, offline and
  blind*.
- **Two files over 400 lines were split first**, unchanged: the list's
  decide panel (`DecidePanel.tsx`, `DecideParts.tsx`, `ExampleLine.tsx`) and
  the word panel's top (`Here.tsx`, then `HereParts.tsx`).

- *The review of 2026-11-22* (Codex): the ezafe is taken off after case
  and accents are folded (*Del-E*, *del-é* are *del*); the box's marks are
  hidden only where the panel's note gives the same count for the same
  reading (خود: 14 of 14 there, 14 of 40 here, and the warning stays);
  contexts, places and marks of the wrong kind are refused by the import and
  the reader; calibration bands must run in order within 0 to 100.

**Decided here, under the working rule, unconfirmed:** showing the
suggestion in the reading screen's word panel too, marked as read in another
line where it was; the half-of-the-marks threshold for the warning; ignoring
the ع mark when matching; the Persian words of the box (FOR_THE_LINGUIST
L52).

## 2026-11-21 (fifth) — a reading decided once for every like place, and a list of the most frequent unsure words

The project lead asked whether the reading screen learns from corrections and
how to cut the work by hand; picks teach the model only one place at a time
and only at a rebuild, and the metre took about two words in a hundred out
of the red. The metre test and the project's planning both named a list of
the most frequent unsure words as the bigger lever, and the project lead
said to start it. **Built and measured** (FINDINGS 2026-11-21, *the most
frequent unsure words*; `data/behnevis-unsure-v22.md`); **served since
2026-11-21** on the project lead's «Ja, ausliefern» (DEPLOY §24).

- **The list** (`tools/measure_unsure_spellings.py`, `behnevis/unsure.py`):
  every text of the corpus read as the reading screen reads it, the metre
  on as served, and per spelling the running words it shows red; ranked by
  those, the top 2,000 kept beside the model as `behnevis-unsure-v22.json`
  (gitignored: it holds karbon's readings) with their readings, their twelve
  most frequent neighbours on each side and three example places. The
  counts are kept too (`behnevis-unsure-tally-v22.pickle`, gitignored), so
  the report can be written again without reading the corpus.
- **Three kinds of decision**, by what the bank holds: *a choice among its
  readings* (several), *its one reading, doubted* (one), *missing* (none).
  The report splits the second once more: where the editions' marks fit
  another reading (بود: *bovad*, not the bank's *Bud*), the decision is
  karbon's too.
- **A decision** (`behnevis/decided.py`) says a spelling reads so
  **everywhere**, or wherever it stands **after one word**, or **before one
  word**. It is a feedback record like a pick (`kind: reading_decided`, the
  scope in `context`), append-only; the newest for a spelling and scope is in
  force, and one marked `withdrawn` (with `verdict: unsure`) takes it back.
  `tools/export_reading_proposals.py --jsonl` passes them whole;
  `tools/build_behnevis.py` keeps those in force whose reading the bank or
  the function-word list holds, in the model file (`decided`); the rest go
  on karbon's list with what they were decided for.
- **How the model reads one**: wherever a decision applies, its reading comes
  first, at `decided_confidence` 0.95 — *sure* — with the model's other
  readings offered after it, without a number. The word's own vowel signs
  overrule it, and a wider decision they allow then holds. The narrower
  scope wins; between an *after* and a *before* decision that both apply,
  the newer. The metre fits the line with the decided reading alone and
  leaves it as decided.
- **Where a person decides**: in the reading screen's word panel, «برای
  کجا؟»: only here (a pick, as before), after the same word, before the same
  word, everywhere — each with the number of places it reaches; and in a
  list of its own on the reading screen (`/texts?view=unsure`, linked under
  the opener), where a row opens the readings, the reach (after or before one
  of the spelling's twelve most frequent neighbours, with their counts),
  three lines where the model was unsure with the word underlined, how often
  one reading fits the editions' marks, and the decisions in force, each of
  which can be taken back. `GET /texts/unsure` and
  `GET /texts/unsure/{spelling}` serve the list and the decisions.
- **Nothing on screen changes before the next build**, and the screens say
  so. A decision is not the pick of the word it was made from: it is not
  drawn under that word, and `/texts/marked?kind=proposed` leaves decisions
  out, so one taken back does not linger there.
- **For the deploy**: `deploy/server.sh data` sends `behnevis-unsure-v22.json`
  beside the model when it is built; without it the list says it has not been
  measured, and the panel still saves.

**Decided here, under the working rule, unconfirmed:**

- *0.95 for a decided reading* is an assumption, not measured (OPEN_QUESTIONS
  S52).
- *A decided reading the bank lacks waits for karbon*, as a typed reading
  does (2026-11-14, *a typed reading goes to karbon*) — even where the
  editions mark it a thousand times. That halves the lever until karbon
  takes the readings (S52).
- *The scopes*: everywhere, after one word, before one word — the two
  neighbours the model already counts. Not "between the same two words".
- *The Persian words* of the panel and the list are ours (FOR_THE_LINGUIST L51).
- *The review of 2026-11-21* (three rounds, Codex): withdrawals are exported
  with their `unsure` verdict; a decision taken back names the one it takes
  back (`replaces`) and leaves a newer one for the same reach in force; the
  list's file never takes the model's own name; a decision the signs rule out
  gives way to a wider one; the metre fits a decided word with its reading
  alone and returns it unchanged; the tally counts by the level the screen
  shows, not the rounded number; karbon's list keeps every reach of a
  reading; the screens keep the newer of two answers by the store's id.
  — project lead (start the list, decide once for many places); engineering
  (the kinds, the scopes, the confidence, how a decision is stored and read)

## 2026-11-21 (fourth) — the compound page gets the build table, with a build value of its own

The project lead asked for the build screen's score on the compound page,
both screens alike; then, once measured that it would be one number for every
row (a noun's page is built by three rules, none measured since corpus v8),
chose **«measure a real ساخت first»**, and then **its own scale** (FINDINGS
2026-11-21, *a build value for compounds*).

- **«ساخت» for a compound is its second half's record**: per slot rule and
  per half (letters and reading), how many of the rule's words it joined into
  a word the dictionary labels a compound under exactly the joined reading
  and the corpus has. `tools/measure_compounding.py --heads` writes it
  (`data/compound_heads-vN.json`, gitignored and carried by `data` like the
  productivity figures); `murfulu/scoring/compound_heads.py` reads it
  (`MURFULU_COMPOUND_HEADS_PATH`).
- **Its own scale, one for every slot rule**: 100 is the best rate measured
  («‑دار» after a noun, 73 compounds of 21,688), log scale over the counts
  against the largest pool; one compound is 16, none is 0. Anchored once, not
  per rule: V-016 holds 30 confirmed compounds in all and would otherwise give
  three of them 100. **Not measured is «—», never 0**: a template rule, a
  one-letter half (ر، ش، م), a stem the run never saw.
- **The rest is the build screen's**: the corpus answer (`corpus_kind`), the
  default order (best built, then the corpus, then texts — decided by the API,
  which pages: the page asks for the best thousand, and a row with no value
  ranks with the zeros so every attested word stays in it), and the table — view
  switch, class tabs, the two filters, the sort, fifty rows, the legend. Its
  parts are shared, not copied: `scoring.ts` and `Score.tsx` take any row with
  a score and a corpus answer (`Scored`), and `Chips` is exported. The two
  buttons «آنچه در پیکره آمده» / «همه، با واژه‌های نو» are gone: the view
  switch and the «پیکره» filter do their work.
- **Unconfirmed**, like the build screen's values (`confirmed: false`, L36).
  — project lead (the score here, measure first, own scale); engineering (the
  measure, one scale for all rules, «—» for unmeasured, the ranking)

## 2026-11-21 — the poem's metre weighs the reading screen's verse halves

**The project lead's decision, the same day as the proposal below: «Einbauen,
abschaltbar»** — build it in, with a switch to turn it off, and deploy it if
the deploy is clean. Built as proposed (`behnevis/serve.py`, `metre_of`,
`annotate`):

- *Where a verse text's metre is known, each verse half is weighed* before
  its words are shown; prose, notes and texts without a label are read as
  before. `/texts` names the label it used (`behnevis.metre`).
- *The labels are a file beside the model*: `behnevis-metre-v22.json` beside
  `behnevis-v22.json` (`tools/extract_metre_lines.py`, 115,443 poems), so
  `release` of another version takes that version's file, and no `.env`
  line was needed.
- *The switch*: `MURFULU_BEHNEVIS_METRE=off` in the server `.env` and the api
  recreated turns it off; removing the file does too (DEPLOY §22).
- *A reading built from the stems still shows no number* in the word's
  panel; the word's own confidence, which sets its level, is the metre's.
- *Cost*: measured on the server after the deploy (DEPLOY §22), Hafez's
  ghazal 3 takes 90 ms more to annotate, a 200-couplet window of the
  Shahnameh 1.2 s more; a رباعی's twelve patterns cost the most per line.
- *On the server*: Hafez's ghazal 3 went from 91 sure, 22 mid and 46 unsure
  to 100, 16 and 43. Khayyam's first رباعی from 20 / 1 / 9 to 18 / 1 / 11 —
  the metre can lower as well as raise.

## 2026-11-21 — PROPOSED, decided the same day (above): the poem's metre as a step of the automatic Behnevis

**Proposed by engineering after the experiment the project lead chose that
day** (FINDINGS 2026-11-21, `data/behnevis-metre-eval-v22.md`). Nothing is
served; the decision and any deploy are the project lead's.

**What would be built.** The reading screen would weigh each verse half's
words against its poem's metre before showing them, with the step built and
measured here (`behnevis/metre.py`, `Metre.weigh`): a reading the line
cannot hold loses its confidence, a rival it rules out gives its share to
the readings that fit. Two things it needs that the server lacks: the metre
label per poem (a small table from Ganjoor's labels, joined as
`tools/extract_metre_lines.py` joins them, or a field of `documents` at the
next corpus build) and a switch beside `MURFULU_BEHNEVIS_PATH`, off by
default, so the screen is unchanged until it is turned on.

**What it would bring, measured on v22** (rough, on poetry; "right" means
the word's own signs fit the reading). About two words in a hundred fewer
below 0.7 in poems with a metre (35.0 % → 33.2 %), three fewer below 0.9
(47.8 % → 44.6 %), and the reading shown right more often: on the held-out
poets' hard marked words 46.2 % → 51.0 % overall, 68.4 % → 71.4 % at 0.9 or
more. **Against it**: at 0.95 the accuracy falls (77.8 % → 75.7 %), so 0.95
should not be a level while it is on; and six errors in ten are of a kind
the metre cannot turn right, so it is a small step, not the remedy for the
red.

**Decided here, under the working rule, for the experiment only:**

- *The metre is Ganjoor's label*, joined by poem id and kept only where the
  first verse half agrees, every section labelled alike.
- *The licences are those of Sokhan's metre catalogue* (first فعلاتن long,
  last فعلن as فع لن, every فعلن in متدارک, قلب in the two catalogue metres,
  the رباعی's twelve patterns), not the handbooks' broader ones, which let
  wrong readings fit too.
- *Their costs were set before measuring* (`Licences()`): ezafe and a long
  final short vowel 0.5, a short final long vowel 1, another reading 3; each
  unit halves a candidate's weight.
- *The metre only raises a confidence by ruling out a named rival*; readings
  the model never offered keep their share at full weight.
- *A vowel letter the bank writes for ع is read as the consonant* by a rule
  of thumb (`spoken()`, UPSTREAM A19), unconfirmed (FOR_THE_LINGUIST L50).
## 2026-11-21 (third) — the compound page: one entry at a time, the best-evidenced first

The project lead sent the compound page for دل headed «دل Dol» (the local
copy opened on *Dal*, a tree in a dialect) with دلبر and دلدار under it, both
built on *Del*, the heart. Three choices, in `murfulu/compounding.py`,
`murfulu/api/compound.py` and the compound screen (FINDINGS 2026-11-21):

- **A second reading that is another entry's own goes to that entry.** karbon
  gives دل's *Dal* and *Dol* the second reading *Del*; built from, it filed
  the heart's words under the tree and the ailment too. `own_readings` drops
  such a variant (compared without case, as the corpus check compares) from
  the entry that borrows it, compared against every entry with the same
  letters (fetched by spelling, so a lookup by Latin is cleaned too) and
  never across spellings; the owning entry still builds the same letters and
  Latin. A variant no other entry has (گل's *Gal*) is kept. Compound page
  only; the build screen is S50. The fault is karbon's (UPSTREAM A18); this is
  the stopgap.
- **The entries are ranked by evidence, never by karbon's row order.** The
  measure is the number of words built on the reading that the dictionary
  holds under exactly that Latin and the corpus has (`confirmed`, per form):
  Del 24, the other three 0. It is a proxy — compounds the dictionary spells
  on this reading — not a frequency of the base word, which the corpus cannot
  give, since its counts are the spelling's. **It comes before karbon's `needs_review`
  flag**, because a flagged reading whose own compounds the dictionary spells
  that way is confirmed by the dictionary itself — the same reasoning that
  settled بلند (2026-08-13, *sarboland*); گور now opens on *Gur* (the grave,
  flagged, 3) rather than *gowr* (0). Ties, including no evidence at all,
  keep the old order: unflagged, then karbon's confidence, then row order.
  The reading model's counts were measured and rejected for this: they count
  where an edition's vowel signs settled a reading, editors mark the
  unexpected one, and they put *mord* before *Mard* and *Gel* before *Gol*.
- **One entry at a time, with a switch; not separate pages.** The page showed
  every entry as a stacked card, so the reader met the first and the heart
  three cards down. Now it shows the first, with a row of buttons above —
  each entry's Latin and the first words of its definition («Del قلب و فؤاد»,
  «Dal در همدان اِشَنَک را…») — and a sentence saying why the first is first
  («اول آن یکی آمده که ۲۴ واژهٔ ساخته از آن هم در همین واژه‌نامه هست و هم در
  پیکره»), or that the corpus cannot choose (شیر). The open entry's definition
  is shown under its heading, as on the build screen. **A switch rather than
  pages** because the reader typed a spelling, not an entry: one address per
  spelling keeps every entry one tap away, and `?entry=11455` (karbon's row
  id; the Latin cannot name an entry, *Allākolang* is two) names one for a
  link. A spelling with one entry shows no switch. The sentence has three
  forms: one entry leads (with its number); several tie at the top (شیر), and
  the corpus cannot choose between them; none has any, and the order is the
  dictionary's. **A corpus that did not answer gives no number at all**
  (`confirmed` null), never a zero, and then no sentence. — project lead (the
  report, the evidence-not-row-order rule); engineering (the measure, the
  switch)

## 2026-11-21 (second) — the short vowels on every screen that shows a word with its reading

The project lead approved putting the marks wherever a Persian word stands
with a known reading, not only on the build, compound and bank screens. Now
also: the search results and the word page (`spelling_fa_marked`,
`form_fa_marked` on `/search` and `/word/{id}`), and the reading screen —
a word with exactly one reading in the bank (`fa_marked`), or the reading the
model shows under it (`auto.fa_marked`), and the review list of marked
readings. **Search, matching, links, ids, keys, `data-*` and `aria-label`s stay
on the plain spelling.**

- **Only marks every shown pronunciation agrees on.** Where a page shows a
  reading with its variants (برنا *barnā* / *bornā*), a mark the variants
  dispute is left off (the review of 2026-11-21); `vocalise` takes the
  variants.
- **A source's own marks are never replaced** on the reading screen: a word
  written with marks inside it stays exactly as written, because those marks
  are evidence and they rule readings out. Marks after the last letter (the
  ezafe's kasra, the hamza of خانهٔ) are kept.
- **Left plain on purpose**: quoted lines and their highlight (a line is
  evidence for the spelling, not for one reading), a word with several
  readings on the reading screen, the word panel's heading (it lists every
  reading), and a reading picked during the visit until the text is loaded
  again (the API has no marks for it yet).

## 2026-11-21 (second) — two values in place of one score: how well built, and what the corpus says

**The project lead's choice**, the same day the single score went live:
«if a word does not appear in corpus automatically gets a low score? because
the intention is also to identify such words and use them maybe as new words
if they are good.» Under the score an unattested word could reach at most 30
of 100, so the good new words — what the project is for — sank to the bottom.

**Two values, kept apart** (`murfulu/scoring/score.py`):

| value | what | how |
|---|---|---|
| ساخت | how well the word is built, 0–100 | the chain's weakest rule, *r* = attested / built: 100 · clamp((log10 *r* + 4) / 3, 0, 1); the same for attested and unattested words |
| پیکره | what the corpus says, in words | `reading` (under this reading, in *n* texts), `letters` (only the letters, which may be it), `other` (another word's letters: a function word, the bank's other headword, an inflection), `none`, or not asked |

**An unmeasured step counts at the median rate, never skipped.** The first run
on real data gave کَمرَوه a full 100: *kam-* was not measured, and its one
measured step was strong. Silence neither lifts nor sinks a word.

**The default order is ساخت first** (then the corpus's answer, then texts):
a coiner looking for a word wants the best-made ones whether or not the poets
used them, and the corpus column says which are known. Measured on رفتن (corpus
v17 locally): the top of the list still holds رَفت، رَوان، رَوِش, because their
rules are strong; what changes is that a well-made unattested word now stands
above a weakly made attested one (وادان above زیردانا).

**«واژه‌های تازه»**, a view switch above the class tabs: only the words the
corpus does not have at all, best-built first. **Not the letters-only ones**
(engineering's choice): asked for as "not attested under this reading", the
view opened on رفته, its letters in 4,796 texts, and on روه, another word's
letters — words written already, which cannot be offered as new. Its own corpus filter replaces the general one
there. Both values have range filters or a filter of their own and sort from
the head row. The caveat stays under the table: the corpus is mostly old
poetry, and both values are rough measures. L36 is reworded for the two values
and loaded with the deploy. — project lead (the split, the candidates view);
engineering (the formula, the default order, the median for unmeasured steps)

## 2026-11-21 — choices made overnight, without asking

The project lead asked for the score, the table, the texts and the short
vowels to be finished and deployed overnight with reasonable decisions and no
questions («finish it … dont ask any questions. make reasonable decisions»).
These are the choices engineering made on its own, each with its reason, for
the project lead to undo if any is wrong:

- **Fifty rows first**, then a button for the rest. The table's rows are a
  line or two high where the cards were four; fifty is a page to scan.
- **The score's weights 70 / 30** (above): any word the corpus has under its
  reading stays above any it does not, as under the levels.
- **Below 60rem the table becomes two-line rows** with the sorts as chips: the
  six columns need about 880px, and a tablet in portrait cut off the buttons.
- **The class tiles became tabs** that narrow the table, with the class's
  explanation under them; every word is on the table when it opens.
- **The filter chips are native radio buttons** and the tabs move with the
  arrow keys: the review found the first draft unreachable by keyboard.
- **A row's buttons keep one label when open** (شواهد، راه ساخت), the open
  state in colour: «بستن شواهد» wrapped in the column.
- **The buttons say the menu's verbs**: بساز، بچسبان، بشکاف, the verbs the
  linguist approved for the menu (L21); one text helper had made them
  «ترکیب کن» and «تحلیل کن». The explain screen's title is now «شکافتن واژه»
  and the affixes screen's «وند از روی معنا», to match.
- **Short vowels where a word is shown with its reading**: the build table and
  its heading, the compound rows, the word bank. The word page, search
  results and the reading screen still show the plain spelling; they are the
  next step if the marks are kept.
- **The vowel rule** (above, L48): every unwritten short vowel and the tashdid,
  never a sokun or a mark on a word's or part's last letter, nothing where the
  alignments disagree.
- **L36 reworded and L48 added** to the linguist's questions and loaded with
  this deploy, both not blocking.

## 2026-11-21 — the app's own texts are rewritten in plain, relaxed Persian

The project lead read the app and found its own explanatory texts stiff:
«Artificial sentences. Fluent, relaxed. The user has to understand what you
mean.» Every purpose, invitation, hint, tooltip, empty state, error and
explanation sentence across the screens was rewritten — 277 strings — with
the meaning and every protective caveat kept (the corpus is old poetry; a
count may be another word's; a word missing from the corpus is not a wrong
word). **Not touched**: the linguist's terms and the menu names he ruled on
(L21), the rule pack's and the dictionary's own sentences, and «متن» /
«نویسنده» (L37). The before/after list went to the project lead before the
deploy. Two screen titles follow the menu now (شکافتن واژه، وند از روی معنا),
and the build buttons say the menu's verbs (بساز، بچسبان، بشکاف). «یافت نشد»
is gone from the whole app. — project lead (the ask; the wording to be
approved), engineering (the wording)

## 2026-11-21 — Persian words carry their short vowels, made from the reading

**The project lead's decision of 2026-11-21: «build it directly»**, without
asking the linguist first. Now that every word has a Behnevis reading, the
Persian is shown with zabar, zir and pish as Dehkhoda and Moin print them.
Three conditions came with it:

1. **Search and matching ignore the marks.** Nothing marked is stored or
   matched: the API serves `form_fa_marked` / `spelling_fa_marked` beside the
   plain spelling, for display only.
2. **The marks come from the reading, never by hand**
   (`murfulu/behnevis/vowels.py`): the letters are lined up with the reading
   by the letter table the harakat check already uses, and an unwritten short
   vowel becomes its letter's mark. Where two ways of lining up disagree about
   a mark, it is left off; a reading that does not line up leaves the word as
   written.
3. **The marks a reader needs**: every unwritten short vowel, on ا or ع when
   they carry it; a zabar before *ow* and *ey*; a tashdid where Behnevis
   doubles a letter; never a sokun, never a mark on a written long vowel, the
   last letter of the word or of a part before a joiner, or the silent ه.

**Unconfirmed**: the script is the linguist's. Under the working rule it is
built now and put to him as L48, not blocking.

## 2026-11-21 — the build screen gives each word a score from 0 to 100, in a table

**The project lead's choice of 2026-11-21**, replacing the three levels of
2026-11-13 (آشنا، خوش‌ساخت، کم‌پشتوانه). The project lead found the names
unprofessional, and a list could not be sorted or filtered by them: «Instead
of this naming, write a score, with sorting and filtering». The design is
**direction A of three rendered drafts** (a table, against a refined list and
a side panel of filters).

**The score** (`murfulu/scoring/score.py`), from the same evidence the levels
used, in two parts:

| part | points | formula |
|---|---|---|
| corpus | 0–70 | under this reading in *n* texts: 30 + 40 · min(1, log10 *n* / 3); the letters only, and nothing says they are another word (no other reading but this one in another case, not an inflection, not a function word, not the bank's other headword): half of that; otherwise 0 |
| rule | 0–30 | the chain's weakest measured rule, *r* = attested / built: 30 · clamp((log10 *r* + 4) / 3, 0, 1); an unmeasured chain counts at the median measured rate |

**Why these numbers.** 70 and 30 put any word the corpus has under its reading
(30 or more) above any word it does not have (30 at most): the corpus outranks
the rules, as under the levels. A log scale, because the counts run from one
text to ten thousand and the rates from 1 in 10,000 to 1 in 3. The weakest
rule decides the rule part, as it decided *weakly backed* (2026-11-13).
Measured on دانستن at two steps (corpus v17): 594 forms, 12 at 70 or more, 12
from 40 to 69, 570 below 40; دانا 100, داننده 89, دانگر 22.

**It is a rough measure, and says so.** No score where the corpus was not
asked; a dash, never a zero. The line under the table says the corpus is
classical poetry and the score a rough measure, not a verdict on the word.
Served with `confirmed: false`; the question is L36, **reworded** for the
score (`rules/questions_fa.yaml`), loaded into the store with the deploy.

**The table.** Every word on the table when it opens, best first, fifty rows
and a button for the rest; the class tiles of 2026-08-18 are tabs that narrow
it; chips filter by the score's range and by whether the corpus has the word;
«واژه»، «امتیاز» and «در پیکره» in the head row sort. The sentence of reason
moved behind «شواهد», which now shows the corpus part out of 70 and the rule
part out of 30; the meaning keeps its dots and is not in the score. The rule
sentence says a rate as «از هر ۱٬۰۰۰ واژه‌ای که می‌سازد، حدود ۵ تا», not as a
percentage. The rows are a list laid out on a shared grid
(`--build-columns`), not a `<table>`, so what opens under a row belongs to it.
— project lead (score, sorting, filtering, direction A); engineering (the
formula, the weights)

## 2026-11-21 — the menu says ساختن، چسباندن and شکافتن

The linguist ruled on L21 (2026-11-20, option `verbs`, our proposal): the three
menu items are now «ساختن» (/build), «چسباندن» (/compound) and «شکافتن»
(/explain). Only the menu labels change; the screens' titles, their addresses
and the gloss line under each name stay. The browser layout tests pass with
the longer names, the narrowest phone width included. — linguist, on the
project lead's word to put it live

## 2026-11-20 — the menu-name question goes to the linguist after all

L21 (are ساخت، ترکیب and تحلیل the right menu names) was withdrawn by default
on 2026-10-17 because it blocks nothing. The project lead asked again what
separates ساخت from ترکیب, which is the complaint L21 was written for, and
asked for it to be put to the linguist. It is in `rules/questions_fa.yaml` with
`blocks_work: false`, like L36; listing it reopens the withdrawn row. Our
proposal is the verbs ساختن / چسباندن / شکافتن; the menu stays as it is until
he rules. — project lead

## 2026-11-20 — the search and build screens say it in plain Persian

The project lead went through the search and build screens with a comment
tool on 2026-11-20 and approved thirteen changes as proposed. The wordings
are the approved ones; where a line had to be written that the list did not
give, it is noted below as ours.

**Texts.** The search screen's purpose line names everything the search now
reads (letters, affixes, stems, class, frequency, century). The build screen's
says what the reader does and sees. The pattern shapes read as wishes — «با
این تمام شود», «با این شروع شود», «این را در خود داشته باشد», «درست همین
واژه». «کجا پیدا شده» is «این واژه از کجاست», answered by «در متن‌ها آمده»,
«در واژه‌نامه هست», «ساختهٔ دستور، هنوز دیده نشده»; the short labels on the
result rows stay (`POPULATION_CHOICE` beside `POPULATION_LABEL`). The build
headings are sentences: «از «رفتن» ۵۹۴ واژه ساخته می‌شود» with the Latin
reading small beside it, and «۱۵۷ واژه از این بن ساخته می‌شود» on a stem.

**Two lines are gone.** The filters' opening explanation, and the line at
their foot that repeated the query after «می‌نویسد:». The box above shows
the query; the line taught nothing the box does not.

**The class list shows both names.** «کارنام (اسم مصدر)»: the linguist's term,
then the traditional one in brackets, from `traditional_fa` in
`rules/word_classes.yaml`, which `/rules` already served. Not repeated where
the label is itself the traditional term (the vocative).

**The examples are the search box's suggestions.** The table of examples
behind the ⓘ is gone, and the ⓘ with it. Stepping into the empty box opens
every example under it, typing narrows them (by the query or by its Persian
line), and the bank's words or authors follow as before. Each example says in
one Persian line what it finds; those lines are ours, apart from the one for
*eš, which the approved list gave. `Suggest` gained `openOnFocus` for this:
stepping in is the reader's own act, so *only the reader opens the list*
still holds. The two error messages that sent the reader to «راهنمای نحو» now
send them to the empty box (our wording). The dictionary-category example is
`category:مصدر`, one word: the old `category:اسم ذات` was written unquoted and
searched for something else.

**The build box is right to left and suggests on stepping in**: the five
example verbs when it is empty, the bank's words that build once something is
typed. Still only words that build — the search box offers every word, but a
loanword here builds nothing. The row of example buttons under it stays: it
is the screen's empty state.

**The number fields are Persian, right to left, and filled.** Text fields
that take digits from either keyboard and show Persian ones; the query keeps
Latin digits. Frequency opens on «بیش از ۰», the centuries on the corpus's
first and last century. **What is shown is not written.** A field changes
the query only once the reader moves it, and moved back to what it showed,
the term goes again: written on arrival, `count:>0 century:…` would have
dropped every built word not yet seen in a text from every search. A century
range typed backwards («۱۰ تا ۹» on the way to «۴ تا ۹») is not written, so
the box never holds a query the parser refuses; the typed end is held, marked
and explained in the search's own words («سدهٔ آغاز از سدهٔ پایان بزرگ‌تر
است.») until the other end makes the range whole. An emptied end stands for
the corpus's bound, or, with no range served, takes the century filter away.
A figure typed into a field gives way when the search itself changes (the
Back button). The rows live in `NumberRows.tsx` and `DigitField.tsx`.

**The screen now asks one thing on arrival**, the corpus's century range, from
a new `GET /corpus/centuries` (min of `first_century`, max of
`last_century`, the fields `century:` reads). This changes *the screen asks
nothing until there is a query* (2026-08-18), for one small answer the filled
fields need before anyone touches them; the word classes are still fetched
only when their control is reached. An API without the route leaves the
century fields empty, as before.

## 2026-11-19 — false claims of the short affixes: letters that are another word's

The project lead, after corpus v18: fix the false hits before the release.
The corrected rules' short affixes (-u, a-, kam-, be- on a کارنام, -ā) built
forms whose letters are a word of their own, and the attestation credited
them with that word's count: *saru* with سرو (13,181), *ber* with بهر (26,156),
*kamr* with کمر, *Alae* with اله, *azu* with ازو. Measured on v18 record by
record (`data/compare-v18-v19.md`). Two kinds, two fixes, both in
`murfulu/scoring/attestation.py`, decided on the spelling alone as the
function-word rule is, so every form written with the same letters gets the
same answer:

- **The bank reads the letters, and only as other words** — *headword
  homograph*. سرو is *Sarv* and *Sorv* in the bank and nothing else; a built
  *saru* is not it. The record keeps the spelling's counts and says whose they
  are (the build screen already wrote «شمار برای این املاست؛ به‌گونهٔ … خوانده
  می‌شود»); **nothing is credited**: no corpus mark on the build screen, not
  attested in a rule's productivity, not ground for the chain, contested in the
  affix map, ranked with the doubted sisters. A capital is a word class
  showing, not another word: *nami* against the bank's *Nami* is credited.
  **This applies to every rule, old and new**: the August pack had the same
  fault (*šae* for شاه, *jehān* for جهان), and a ruling about letters cannot
  depend on which rule built the form.
- **A function word joined to a pronoun** that the bank holds no reading of —
  ازو (از او), بما (به ما), باو، زتو، وزو: a `joined` block in
  `rules/function_words.yaml`: 38 spellings, kept only where the bank holds no
  reading or only the contraction itself (ازو is *azu*, پیش‌واژه), so a word of
  its own written the same way (درو, the harvest) is never doubted by it; a
  test checks the list against the lexicon. Treated as a listed contraction
  is.

**What is not changed, deliberately.** Letters the bank holds no reading of
at all and that are not a joined function word — گفتا، هلاک، جزو، سهو, inflected
forms and loanwords missing from the bank — keep their credit, marked and
ranked down by the inflection reading where it applies (DECISIONS
2026-08-13): a spelling with no reading is a gap in the bank, not proof of
another word, and hiding its count was ruled out then. The linguist's rules
and rows are untouched; nothing is dropped. The words the old N-098 lost
(چیزی، کاری، یاری) are lost rightly: the bank holds Čizi, Kāri and Yāri as
words of their own, and N-098 had claimed them as «worthy of» adjectives with
those words' counts; چیزی's count is mostly the indefinite «a thing», which is
inflection.

**Corpus v22 is v18 with these fixes** and the release candidate (an index
cannot be rebuilt in place). v19–v21 were intermediate builds while the
review's findings were folded in — alternate readings the bank records
(*jehān* beside *jahān*) count as the same word, the live lookup pages until
it has every reading of a spelling, بهمن left the joined list (a month and a
name), and a sister keeps the two kinds of doubt apart. v18–v21 are unreleased
and superseded; their local indices can be dropped.

## 2026-11-19 — the linguist's corrected rules replace the August rule tables

The linguist sent the corrected word-formation rules on 2026-11-19
(`Dasturhāyeé Vāžesāzi.docx`, sha256 `f74bd9ad…`); the project lead: import
it. It replaces the August grammar's two rule tables and nothing else: it has
no glide table and no stem rules, which keep their own sources.

- **Corpus v18 before the deploy** (OPEN_QUESTIONS S48, the project lead):
  v18 is built on the new pack first, and pack and corpus are deployed
  together later. Built on the Mac, not released (`data/compare-v17-v18.md`).
- **A transcription of its own.** `tools/extract_affix_tables.py` copies the
  three tables (prefixes, suffixes, without an affix) verbatim into
  `rules/affix_source_rows.json`, keeping the linguist's running number 1–229
  as written — including row 48, which he numbers 46 a second time.
  `rules/source_rows.json` stays: it is still the glides' source and the
  retired rules' rows.
- **Which row is which rule is authored, in `rules/affix_rows.yaml`.** A row
  keeps an existing id when it is the same rule — same affix, same meaning,
  same base, judged by its own examples; a row that relabels its base or
  result but keeps the August examples is the same rule corrected and keeps
  its id (its `change` note says what moved). **172 rows keep an id, 55 get a
  new one** (N-106 … N-144, V-083 … V-098, appended in the document's order),
  and two repeat another row (10 = 9, 132 = 120) and build nothing of their
  own. **14 August ids are retired**, each with a reason in English and
  Persian: V-006, V-015, V-065, V-066, V-073, N-005, N-007, N-019, N-020,
  N-023, N-104 have no row; V-026, N-039, N-094 were merged into another
  row. `tools/assign_rule_ids.py` checks the map against both
  transcriptions and writes the new ids into `rules/rule_ids.json`; an id's
  `source` stays the August row it was issued for, and the rule's `source` in
  the pack is its row in the new document, with `former_source` beside it.
- **New result classes mapped onto the closed set** (`source_text.py`):
  *Barjākārbahr* → `karidekarbahr` (the same rows and examples as August's
  Kāridekārbahr: a rename); *Kārpazirnām* → `nam` and *Šāyestbarnām* →
  `barnam` (each is a kind of the class it names, and August built the same
  words as that class). Two are **not clear and asked** (L46): *Čonyāftekārbahr*
  → `karandekarbahr` and *Āyākārbahr* → `barnam`, the classes August gave the
  same words — the conservative reading, since anything else changes what
  feeds later rules.
- **Two classes added to the closed set**, `somar` (Šomār, the numeral) and
  `karvaze` (Kārvāže, the inflected verb): his own terms, and no word-bank
  group feeds either. Mapping Šomār onto برنام would build *xubom* and *xubtā*
  from every adjective; as its own class, rows 209–211 build nothing until
  the bank has a numeral group (L47).
- **Rows that inflect are transcribed and not run** (`decisions.yaml`): the
  plurals (-hā, -ān (Biši), -gān on a participle), the -i of one, of a
  relative clause and of exclamation, and the five -i rows on an inflected
  verb (raftami). Eleven ids, retired for the reason N-090 and N-099 are —
  the reading the project lead settled for the clitic rows (L8). Unconfirmed;
  one line each brings it back.
- **The source now says what three August rulings said**: *-mand* (not
  -mānd), *bāž-* as a prefix (which also settles the باژ/واژ doubt: the verb
  prefix is bāž-, row 31, the noun prefix vāž-, row 61), *andar-* as a prefix,
  *na-* on a stem. The rulings stay in `decisions.yaml` and change nothing.
  It also corrects the August *-ā (Nāyi)* (N-001, V-051) to the prefixes
  *a-* and *ā-*, and gives vā-, var- and zir- (V-070 … V-076) the infinitive
  as their base, like every other verbal prefix: those verbs are now reached
  in two steps (goft → goftan → vāgoftan), no longer one.
- **Row 99, «-van (Mānandi)», names no base**: read as نام from its example
  *setarvan*, flagged. Row 127 names «Farmānkārvāžw», which no class matches:
  flagged, the rest of its bases kept.
- **be- on a verb is spelled ب** (V-087, row 33: bexordan, بخوردن), by a
  ruling that sets the Persian spelling for that one rule; before a noun it
  stays به. `decisions.yaml` can now correct `affix_fa` per rule. Found by
  the Codex review.
- **The pack is version 0.2.0.** Rules retired, added and changed: nothing
  built under 0.1.0 — a stored derivation, an affix map — may pass for this
  pack's. Found by the second Codex review.
- **N-124's «Nām (Zamān)» is recorded as a condition** (`input_conditions.yaml`,
  test `meaning`, needs_expert_check): the source restricts *-i (Zamān)* to
  nouns of time, the lexicon cannot tell which those are, so the rule takes
  every noun and the screen says the condition was not established.
- **Quotations are kept apart from example words.** Four -i rows illustrate
  with sentences («če Goli!», a line of verse); they go into
  `example_sentences`, served by `/rules` and shown on the Rules screen
  beside the words, and are never turned into a test case.
- **The example baseline is re-measured, not shrunk by an engine change**:
  120 of the pack's own examples rebuilt by their own rule before, 126 after,
  on `lexicon-20261111`; the seventeen that left are listed with the reason
  in `tests/example_baseline.json`. Measured with `tools/check_examples.py`.

## 2026-11-14 — a pick is plain to see: one or the other, and under its word

The project lead, once picks taught the model: make it clearer when a
reading is picked; picking and typing must not both be possible; test that
it really works.

- *Pick or type, never both.* The offered readings are radio buttons; the
  picked one is filled in the accent colour with a check mark, and a second
  press keeps it. Typing clears the pick, picking clears what was typed.
- *The panel says what will be saved before it is.* One line names the
  reading, whether it was picked or typed, and its fate: one the bank or the
  function-word list holds teaches the model at the next build; any other
  goes on the list for karbon. The button names the reading too.
- *A saved reading stands under its word*, in place of the model's, with a
  check mark on an accent wash, and stays after a reload: the screen asks
  `/texts/marked?kind=proposed&document_id=…`, and a proposal now names its
  line and word (an older one is found by spelling and neighbours).
- *A function word's own reading counts as held* (و *o*, *va*): the model
  already learned such picks, but the list for karbon asked for them. Found
  while testing; the api now sends each word's held readings (`known`).
- *From the review of 2026-11-14*: the readings are native radio buttons
  drawn as buttons (one tab stop, arrow keys move the pick); saves are kept
  per text, so one that completes after the reader moved on never shows on
  another text, and a save made while the list was still loading stays; the
  list is asked for the window's units only, page by page; a saved place is
  trusted only where the word there is still the one saved, an older save
  without one only where its context is unique; each place keeps its
  newest save by the store's id, however late an answer arrives; and the
  export passes only the newest save for each word in a line on — the same
  word between the same neighbours, at the same place — to the model and to
  karbon alike, so a corrected pick is not learned too (a save from before
  places were sent is never taken as replaced: it cannot say which of two
  like words it was for, and the server held none). A long typed reading
  wraps inside the panel at phone width.

**Tested end to end on 2026-11-14**, on a database of its own beside the
Mac's (the stored proposals untouched), in the app's browser: in Hafez's
ghazal 3, «کنار» picked as *Kenār* and «رکن‌آباد» typed as *Roknābād*; both
stood under their words with a check mark, and again after a reload. The
export put only *Roknābād* on the list for karbon. A build with the
exported picks learned one pick; «کنار» before «آب» went from *Kanār* 30 %
(three readings alike) to *Kenār* 66 %, and *Kenār* led elsewhere too
(52 %). One pick moves a word, but not yet out of red.

**Served since 2026-11-14**, after the project lead's OK, together with the
search suggestions; the server's check passed, the api sends `known` for
«کنار» in ghazal 3 and answers the window's saved readings (none yet), and
the served page carries the new panel.

## 2026-11-14 — every search box suggests while typing

The project lead asked for it in one line: *the search fields all should
support auto suggest*. Settled:

- **One component for all seven boxes** (`web/src/suggest/Suggest.tsx`), the
  WAI-ARIA combobox with a list, rather than seven variations or the browser's
  `datalist`: a `datalist` cannot be walked with the keys the other boxes take,
  shows nothing on some phones, and cannot say how many texts or affixes a
  suggestion holds. FRONTEND.md has what it does.
- **Two small routes, not a change to the search routes**: `/suggest/words`
  and `/suggest/texts`, at most ten answers each (the boxes ask for eight).
  `/texts/suggest` would have been read as a text named *suggest* by
  `/texts/{document_id}`.
- **A word is suggested in the script typed**, one suggestion per spelling
  (Persian) or per reading (Latin), so دل is one line with *Del، dall، Dol*,
  not three. **Stems are not suggested**: the bank search finds a word by its
  stem, but a stem is not a word to pick. Latin is compared without its marks,
  so *kar* reaches *kār*.
- **Prefix first, then the words holding the letters**, from an index built
  once per snapshot (1.1 s, on top of the bank's own list) — 10 to 30ms an
  answer on the 57,944 readings of the current lexicon.
- **A group of texts is offered only when its own name holds every word
  typed**, the last as a prefix: «حافظ غز» offers *حافظ · غزلیات* (495 texts)
  and never *حافظ* alone. One Elasticsearch request answers both the groups
  (aggregations over author → work → section) and the single texts, 10 to 70ms
  on corpus v17.
- **Build and compound only offer words the rules build from**: a loanword
  there would build nothing and look like a fault.

- **The word search offers only a word's first reading** (`primary=true`):
  `/search` matches a Latin word against the first reading alone, so *Kenār*,
  کنار's second, would find nothing there. Build, compound and take apart
  look a word up through every reading and are offered all of them. That the
  search screen cannot find a second reading at all is older than this and
  is left as it was (OPEN_QUESTIONS).
- **Reviewed by Codex before it went anywhere**; its eight findings were all
  real and are fixed, each with a test: a suggestion marked before more
  letters were typed could still be taken by Enter; an input method's Enter
  took a suggestion; ← and → left a suggestion marked; the word search
  finished its last term while the reader was editing an earlier one, and
  read a single quote as no quote; *Kenār* above; the text suggestions asked
  the index in folded letters, so «سؤال» found nothing (ؤ is folded here, not
  there); and a heading too long for a search was cut mid-word, so the text
  picked was not in its own list. A second pass over the fixes found three
  more, also fixed: a caret moved back into the line could still complete the
  last term with ↓ and Enter; an apostrophe inside double quotes was read as
  an open quote; and the sixteen bank spellings with an Arabic yeh (مسکينی)
  were offered to the word search as written, where the index holds them
  folded (مسکینی) and found nothing.

Not done: the query builder's own boxes (a pattern's letters, counts and
centuries) are fragments of a query, not searches, and suggest nothing.

**Served since 2026-11-14**, after the project lead's OK: public `main`
`85e3c98`, deployed from its own worktree; the server's check passed, and on
the server `/suggest/words` and `/suggest/texts` answered in 30 to 90ms (the
first word request after the restart took 4.3 s, building the bank's list
once), and the served bundle carries the combobox. Not viewed logged in,
because of the site password.


## 2026-11-14 — a pick teaches the model, a typed reading goes to karbon

The project lead's question: is a reading not a matter of context? It is,
and that splits what the reading screen collects in two.

- *A reading picked among the bank's own* («دل» *Del*, not *Dal*, in this
  line) is a choice in context; the bank needs nothing. It is learned like a
  marked place — by spelling and by the words before and after, which the
  screen now sends with it — at the automatic Behnevis's next build:
  `deploy/server.sh proposals` fetches them into `data/`, and
  `tools/build_behnevis.py` adds them to the answers and counts them as
  covered. Nothing changes before a build. Three rules from the review of
  2026-11-14: a pick is checked against the bank being built, not the flag
  saved with it; it keeps the text's poet, so the evaluation holds it out
  with the poet; and picks are counted apart from the editions' marks, so
  they move even a function word, whose marks never do (به picked *Beh*
  after از often enough becomes *Beh* there).
- *A reading typed that the bank lacks* (آرد *ārad*) is a gap in the bank,
  for karbon only: `tools/export_reading_proposals.py` lists just those, the
  line as evidence. It teaches the model nothing until the bank has it.
- *The api reads a rebuilt model without a restart*: the cache is keyed on
  the file's modification time as well, so `deploy/server.sh data` is enough.

**Served since 2026-11-14**, after the project lead's OK; the server's check
passed, and `deploy/server.sh proposals` ran (no picks saved yet). The model
on the server is unchanged until the next build, so Hafez's ghazal 3 still
reads 91 sure, 22 mid and 46 unsure.

## 2026-11-14 — fewer red words: measured verb patterns, و by verse, a yellow middle

The project lead, after the first look at the live screen: too many words
red, the middle level not visible, and «نگشود و نگشاید» read with *va*.

- *A built reading is as sure as its pattern family measured*: over the
  corpus's marked words with one built reading, a verb without prefix fits
  the signs 1,070 times in 1,448 (74 %, so *mid*), with می 38 in 51, with
  ب 153 in 281, with ن 77 in 164, a nominal ending 2,401 in 6,754 (35 %).
  Smoothed, shared among a word's built readings, stored with the model
  (`inflected_fit`). Marked words are the hard ones, so these are low; «نگشود»
  is marked «نَگْشود», the older *nagšud*, against the built *nagošud*.
- *و inside a verse half is *o*; at its start and in prose *va*.* A rule of
  thumb, not measured: 0.8, so mid (yellow), never green.
- *The middle level has a yellow wash* behind its amber text
  (`--level-mid-wash`, 4.5:1 checked), so it is seen at a glance.

**Where the red is** (corpus v17, each spelling read without neighbours):
36.8 % of running words — letter guesses for words the bank lacks 13.7 %,
choices among the bank's readings 9.0 %, inflected forms 8.2 %, a single
bank reading the corpus contradicts 5.8 %. The 100 most frequent red
spellings are 10.2 % of all words, the 300 most frequent 15.1 %, the 1,000
most frequent 21.6 %: a reading decided once for each, as for the function
words, takes away more than half of the red (FOR_THE_LINGUIST L42).

**Served since 2026-11-14**, after the project lead's OK; the server's check
passed. On the server, Hafez's ghazal 3 now has 91 sure words, 22 mid
(before: 7) and 46 unsure (before: 50); its و inside a verse half is *o*.

## 2026-11-14 — the verses under a built word's corpus figures, and index.html asked again on every visit

**The design, as set for the task**: wherever the build screen's panel shows
the corpus figures of a built word («پیکره» under «شواهد»), it shows the
evidence too. Below the figures: up to three texts of the spelling from
`/evidence`, each by another author, each with author, work, title and every line
holding the word, underlined as on the word page, with «در متن ←» to its unit;
fetched when the field opens, never one request per row as the screen loads.
Where there are more, a control opens all of them in place, reusing the word
page's list with its author filter and pages, compact on a 390 px phone. A
word the corpus does not have keeps its sentence and lists nothing. The note
that the lines are evidence for the spelling, not one reading, appears here
too, briefly. Built on the branch `build-evidence`, not deployed
(`screens/build/CorpusLines.tsx`; FRONTEND §3, *The verses*).

**Decided here, under the working rule:**

- *The list is shared, not copied.* The word page's fetching became a hook
  (`evidence/useEvidence.ts`) and its body a component
  (`evidence/EvidenceList.tsx`), beside the text entry and the author filter,
  in `web/src/evidence/` because two screens use them. The word page keeps
  its choice in the address, as before; the panel keeps it in the row's own
  state, because a build screen holds hundreds of rows and the address
  already holds the build. A row that comes to hold another word starts its
  list afresh.
- *The first three are three voices*: one text from each of the list's
  first three authors, each the text that opens that author's part of the
  list (`/evidence?voices=1`) — the six citations' rule, since three poems
  of one poet can be one rhyme. Fewer authors, fewer texts. A first version
  showed the list's first three texts, which for بنده were three ghazals of
  the Divan-e Shams; now it is Molana, Meybodi and Shah Nematollah. Done in
  the evidence module rather than through `/word`'s citations, which take a
  word type's id, not a spelling, mark no word and order by relevance.
- *Ten texts to a page in the panel, and three lines of a text before the
  rest*, against twenty and six on the word page: a panel is a panel.
- *One button, above the list*, «نشان دادن همهٔ شواهد» and, open, «بستن
  همهٔ شواهد», the word page's words: a button that moved as the list opened
  would drop the reader's focus (the Codex review of 2026-11-14).
- *The button carries no number.* The figures above are the counting's and
  the list's count can differ by a few texts (FINDINGS 2026-11-14) — بنده:
  8,656 in the list, «در ۸٬۵۸۲ متن» above — and two numbers side by side
  read as a contradiction. The open list gives its own count and says why
  in its one sentence.
- *The letters of a function word list nothing*: their uses are that word's,
  and the panel already says so instead of a count. *The letters of another
  reading* (level *spelling*) are listed: they are what the figures above
  counted, and the note says the lines are the spelling's.
- *A text's line list takes its id from `useId`*, no longer from the document
  id: one text can stand in two open panels at once.

**index.html is sent with `Cache-Control: no-cache`** (`web/nginx.conf`), by
every way a reader reaches it — `/`, an app path through the fallback, its own
name — and nothing else is: without it a browser could keep the old start page,
and with it the old bundle, after a deploy. `no-cache` still answers 304 when
nothing changed. The hashed assets keep their year. `tools/check_web_cache.sh`
asks a running web container for the headers, and CI runs it on the image it
builds; against the old configuration it fails on all four ways in.
## 2026-11-14 — the reading screen shows one reading per word, coloured by how sure it is

**The project lead chose direction A** of three drafts: under each word the
model's one reading (the automatic Behnevis, DECISIONS below), drawn by its
level — **sure** (0.9 or more: a green line), **mid** (0.7 to 0.9: amber
dots), **unsure** (below 0.7: a red dashed box). A press opens the panel with
the reading, its estimate, the readings to pick from and a field to type
one. **This replaces the decision of 2026-11-13** that every reading shows
alike and none is proposed, now that the proposal says how sure it is.

**Decided here, under the working rule:**

- *What is picked or typed is a proposal for karbon, never data here*: a
  record in the feedback store (`verdict: good` on a `lexicon_entry`, "this
  reading is right here", the model's reading and estimate in `context`),
  owned by karbon. The bank and the model do not change; a proposal does not
  even change what the screen shows. `GET /texts/marked?kind=proposed` reads
  them back, `tools/export_reading_proposals.py` gathers them into **one list
  per karbon issue**, not one issue a word.
- *Probable alternatives are offered beside the bank's readings* (the
  project lead, 2026-11-14): readings built from the bank's stems and an
  ending (`behnevis/inflect.py`: رود *ravad*, *rovad* beside the bank's
  *Rud*; آرد *ārad* beside *Ārd*), and the letter model's next-best guesses.
  The built ones carry no estimate — they are not measured — and on an
  inflected word neither do the letter guesses, whose numbers were measured on
  headwords. An inflected word now proposes its built reading (بخشم *baxšam*,
  not *baxšm*), still held below every threshold. With it, marked inflected
  words come out right 52 % of the time instead of 39 % (signs hidden, the
  pessimistic measure). After a vowel the written ی is the glide: گویم is
  *guyam*.
- *The shape carries the level as well as the colour* (WCAG 1.4.1): line,
  dots, box. Sure reuses the confirming green and mid the amber of the
  evidence colours; unsure is a new red, `--level-unsure`, held to the text
  contrast ratio.
- *The levels' edges come from the API* (`behnevis.sure`, `behnevis.mid`), so
  moving them (OPEN_QUESTIONS S47) is one change.
- *Without a configured model* (`MURFULU_BEHNEVIS_PATH`) the screen is what it
  was: every reading alike.

**Unconfirmed**: the words «مطمئن»، «کمابیش»، «نامطمئن»، «در این سطر»،
«ثبت پیشنهاد» — the linguist's (FOR_THE_LINGUIST L41).

**Served since 2026-11-14**, after the project lead's OK to deploy, with the
model `data/behnevis-v17.json` on the server and the api given 1.5 GB (it
uses about 550 MB with the model). The server's check passed; its Hafez
ghazal 3 comes with levels, and آرد offers *ārad* beside *Ārd*. The first
text read after a restart waits about 8 seconds while the model loads; every
one after it, a tenth of a second.

## 2026-11-14 — automatic Behnevis: a reading and a confidence for every word

**The project lead's choice**: count, with an n-gram model, rather than look
for rules (the four letters have rules, the short vowels do not; FINDINGS
2026-11-14), and give every word a **confidence**, so a person checks only
the words below a threshold. Built in `src/murfulu/behnevis/`; measured by
`tools/evaluate_behnevis.py v17` (`data/behnevis-eval-v17.md`). No screen
uses it yet.

**Decided here, under the working rule:**

- *Four sources, in order*: a function word's reading
  (`rules/function_word_readings.yaml`, proposals for the linguist, L41); the
  bank's one reading; a choice among the bank's readings, counted from the
  14,341 places where a Persian line's own signs leave one of them, by
  spelling and by the word before and after; a guess from the letters, an
  n-gram over letters with up to three neighbours a side, learned from the
  bank.
- *A line with signs on more than 30 % of its words is a quotation* — mostly
  Arabic, vowelled throughout — and is not learned from (174,770 signed
  words): its «مِن» is not the pronoun *man*.
- *Confidence is the probability times the spelling's coverage*, the share of
  its marked places where any of its candidates fits the signs. بود is
  marked «بُوَد», *bovad*, again and again, and the bank holds only the noun
  *Bud*; so بود is not a sure word although it has one reading.
- *A function word keeps its prior*: editions mark به where it is *bah*,
  almost never where it is *be*, so its marked places are the exceptions;
  counted, they made به *bah* in Hafez's «به دست آرد». Nor is its coverage
  learned from them: که is marked where it is *koh*, در where it is *dorr*.
- *An inflected form is guessed but held at 0.4*, below every threshold
  offered: the letter model learned from headwords and is sure of بخشم as
  *baxšm*, like چشم *čašm*. The inflection analysis decides which words are
  inflected, and it over-reads (شیرازی, بخارا), so some sure words wait for a
  person too — until the bank's stems give inflected forms readings of
  their own.
- *A word's own signs narrow its candidates*; signs that fit none of them send
  the word to a person.
- *The sign check reads Behnevis's mark for ع and ء* (*tabˈ*): without it, a
  reading with the mark could not be judged and kept its confidence against
  the text's signs (the review of 2026-11-14). The reading screen's pale
  readings use the same check, so a few more of them can now be judged.
- *Two numbers are assumptions*: a function word's reading starts at 0.9, and
  so does the coverage of a spelling the corpus never marks. The corpus has no
  unbiased sample to measure them on — its fully vowelled Persian lines are
  the Quran's and one dialect poet's — so the linguist's timed sample is what
  replaces them (OPEN_QUESTIONS S47).

**Measured, held out**: among several readings, at confidence 0.8 or more
(64 % of places) 92 % right, at 0.9 (51 %) 94 %; an unknown word, at 0.8
(26 %) 88.6 %, at 0.9 (18 %) 91 %. Marked words with their signs hidden come
out 39 % right overall — pessimistic, because editions mark the hard words.
**The threshold is the project lead's** (S47).

**The largest fault it shows** is the bank's, not the model's: frequent verb
forms read as nouns — بود *Bud*, رود *Rud*, شود *Ševed*, برد *Bard* —
because the bank holds headwords, not inflected forms. Readings for them from
the inflection analysis (`corpus/inflection.py`) are the next step.

## 2026-11-14 — every text of a spelling on the word page

**The design, as set for the task**: the six citations stay one line per
author — many hits in one poem are often a rhyme. Below them a control «همهٔ شواهد» with the total opens, on
the same page, a paged list of every text holding the spelling, each with
author, work, title and every line holding it, the word marked, each line
linked to its unit on the reading screen as the citations are. A filter by
author, authors listed with their counts, most first. A stable, documented
order. It must work for و, که, از, را (100,000+ texts) with no timeout and
page past Elasticsearch's 10,000-hit window. Its counts agree with the word's
or the page says why in one sentence. The lines are evidence for the
spelling, not for one reading, and the page says so. No new visual language.
Built on the branch `word-evidence`, not deployed (`GET /evidence`,
`search/evidence.py`, `search/evidence_lines.py`, `screens/word/AllEvidence.tsx`;
FRONTEND, *Every text of a spelling*).

**Decided here, under the working rule:**

- *The order*: authors by how many of the list's texts are theirs, ties by
  name (code point order); within an author `documents.order` — Ganjoor's
  poem id, the order the reading screen lists an author's texts in — then the
  document id. Twenty texts to a page, paged by number.
- *Paged per author, never past the window.* One terms aggregation gives every
  author's count, so which author the n-th text belongs to, and how far into
  their texts, is arithmetic; a page asks each author it covers for a slice
  with `from`/`size`. An author with more texts than the window is walked
  with `search_after` — none in v17, where the author with the most texts of
  all has 9,874, and **each deep page of such an author walks from the start
  again** (a cost, not a fault; OPEN_QUESTIONS S46).
- *The list's counts are the index's, and differ from the counting's by a few
  texts* (FINDINGS 2026-11-14): the six citations already come from the
  same `match_phrase`, so the two find the same texts — the citations skip a
  text with no line the counting credits, where the list keeps it, marked.
  Exact agreement with the counting would need every text read on each
  request, or a field holding each text's counted spellings (S45). The page
  says why in one sentence where the two differ.
- *Every line is the counting's*: found with `wordtypes.tokenise`, so a line
  shown is a line counted. A text the index found only through a letter it
  folds — امد for آمد — is shown with those lines and the sentence «این متن
  واژه را تنها با املایی نزدیک دارد که شمارش جدا می‌شمارد.»; a
  text with no line the counting credits at all says so and shows none.
  Dropping them would leave the author counts disagreeing with the list.
- *Counted in texts and authors*, not poems and poets (FRONTEND, 2026-11-13),
  though the design said poems.
- *The lines are counted only for a list of at most 1,000 texts*, and once per
  list (`count_lines`), not on every page: counting reads every text, 0.55 s
  at 1,000 and the whole corpus for و. Above that the card says the lines of so
  long a list are not counted; every text still gives its own count.
- *The word is marked as the reading screen marks it* (an underline in the
  accent, in a `<mark>`): the six citations mark nothing, and they stay as
  they are.
- *A text shows six of its lines and the rest on a press*; all are in the
  answer (the heaviest page measured, Ferdowsi's texts for و, is 162 KB).
- *A stored line with a line break in it is two lines*, as `text_fa` has it
  (the Codex review of 2026-11-14).
- *The total shows before the list is opened*: the card asks for the counts
  alone (`size=0`) when the page loads.
- *A select, not chips*, for the authors: a common word is in 237 authors'
  texts.
- *The dispersion chart was not made a filter*: it has bars for centuries
  only, no author bars, and the design allowed only that.
- *Texts with no author* are one more entry, «بی‌نام», chosen with
  `unnamed=1` (none in v17).

## 2026-11-14 — a reading the word's own harakat rule out is shown paler

Was OPEN_QUESTIONS S44. **The project lead chose the middle way of three**
(keep every reading alike, show the contradicted ones paler, or hide them):
under «تُرکِ» *tork* stays as it was and *Tarak* and *Tark* go pale, in the
line and in the panel, which says why. Hiding was refused because an
edition's harakat are sometimes wrong; alike, because the reader then sees
readings the text itself rules out.

**Decided here, under the working rule** (`search/harakat.py`):

- *A sign says which vowel follows its letter*: fatha *a* or *ā* (and the
  diphthongs *ow*, *ey*), kasra *e* or *i*, damma *o* or *u*, sukun none. The
  written word is lined up with the reading letter by letter; a reading is
  against the signs when it lines up without them and not with them.
- *Every doubt says nothing*: a reading that cannot be lined up at all, a
  letter the table does not know, a shadda (Behnevis writes most doubled
  letters single), a tanwin — none of them greys anything.
- *The last letter's signs are not read*: a kasra there is the ezafe.
- *A reading fits when one of its variants fits*: under «دِل» *Dal* stays,
  because the bank gives it the variant *Del*.
- *The API carries the ids*: a word written with signs that rule a reading
  out has `against`, the ids of those readings; most words have none.

**How often**: corpus v17 counts 25,532,059 words; 420,478 carry a vowel sign on a letter
other than the last (1.65 %), 96,254 of those have a reading in the bank, on
26,474 some readings are shown paler (0.10 % of the words) and on 42,868 none
fits (0.17 %) — `tools/measure_harakat.py v17`, in `data/harakat-v17.md`. A sample of 80 cases from 3,000 random texts
was read by hand: every pale reading was one the signs truly contradict. The
words where none fits are mostly Arabic quotations (مِن is not *man*),
classical forms (بُوَد, *bovad*) and readings the bank lacks (رَه, کُه, مُهر):
FOR_THE_LINGUIST L40, UPSTREAM B10.

**Served since 2026-11-14**, after the project lead's OK to deploy; the
server's check passed and its Hafez ghazal 3 carries pale readings for
«تُرکِ» (*Tarak*, *Tark*), «تُرکان» and «دُر».

## 2026-11-13 — the reading screen: direction A, every reading equal, a wrong reading goes to the feedback store

**The project lead chose direction A** of three drafts (each word over its
Behnevis, flowing right to left), and **that a spelling with several readings
shows them all, equally, and proposes none**: the drafts' placeholder rule put
*dall* under دل. A spelling with no reading shows «؟» and a link to search the
bank; the inflection analyser's guesses are not shown. Built on the branch
`texts`, not deployed (FRONTEND, *The reading screen*).

**Served since 2026-11-14**, with corpus v17, after the project lead's OK to
deploy (DEPLOY §10); the server's check passed and `/texts` finds and opens
Hafez's ghazal 3 and the Golestan's preface on the server.

**Decided here, under the working rule:**

- *A wrong reading is a record in the feedback store, not a store of its own.*
  `expert_feedback` already holds a linguistic verdict on a `lexicon_entry`,
  owned by karbon and exported to it, append-only — exactly what marking a
  bank reading wrong is. No migration. The target is the word type's id
  (`spelling:latin`); the text, the unit and the word as written go in
  `context`. `GET /texts/marked` reads them back for review, newest first.
- *A mark asks once more before it is written*, with an optional note, because
  the store refuses to delete it.
- *The readings come in alphabetical order* (case folded): any other order —
  the dictionary's, the corpus's — would say which comes first.
- *The bank link names the word itself* (`/bank?exact=1`, added for this):
  the bank's search is a substring search, and «دل» is first found inside
  three hundred other words.
- *A text is read 200 units at a time.* 1,072 of Ganjoor's pages are longer
  than 200 lines; the longest has 2,492. A citation opens the window holding
  its unit.
- *A text from before v17*, with no units, is shown one unit per line («سطر»),
  so the screen does not break on the server's v16 before v17 moves there.
  Finding a text by its heading needs v17 (v16 has no `heading`): on v16 the
  search answers no texts rather than an error, and a citation still opens
  its text.
- *The source's notes are shown and never split or counted.*
- *What is not a counted word stays as written*: punctuation touching a word
  is written after it; a number, a Latin name or an opening « is a part of its
  own, spaces kept, and isolated for direction (the review of 2026-11-13).
- *The marks are paged* (`GET /texts/marked?offset=&limit=`, with the total),
  and a word's panel asks for **its own spelling's** marks
  (`?spelling=`), so a reading marked long ago still shows as marked and is not
  marked twice by accident.

**Unconfirmed**, for the linguist (FOR_THE_LINGUIST L39): the control's
wording «این خوانش نادرست است», «؟», the kind labels and the screen's
sentences.

## 2026-11-13 — Ganjoor's positions are read from Ganjoor's own code, and a text keeps its units

**What a verse's `position` means is now Ganjoor's, not ours.** The adapter
took 3 for a prose paragraph and left it out, which no source said; Ganjoor's
own `VersePosition` enum (the desktop application whose dump we read,
`ganjoor/desktop`, commit `caecff0`; the same enum in `ganjoor/GanjoorService`,
commit `448fb20`) says 0 and 1 are a couplet's halves, 2 and 3 the halves of a
band couplet in a tarji'band or tarkib-band ("or the only one" for 2), 4 a line
of free verse, 5 *پاراگرافهایی که حالت توضیحی دارند* — the source's own note —
and −1 prose. So from corpus v17:

- **band second halves (3) are counted** — they are poetry;
- **prose (−1) stays counted**, as it was all along by accident, now on
  purpose: the corpus is to take other books, prose included (the project
  lead, 2026-11-13);
- **a note (5) is kept with the text for the reader and never counted.** It
  is the compiler's heading or remark — in a tazkira, mostly the next poet's
  name — not the text. A page with nothing but notes is no document;
- **a position outside the enum stops the build** (`UnknownPositionError`).
  The last guess cost three months of missing lines and said nothing.

**A document now knows where it sits and what it is made of** —
`Document.work`, `.section` (the categories between the work and the page,
outermost first), `.units` and `.order` (`corpus/documents.py`). A unit is a
couplet, a verse half, a prose paragraph or a note; each line carries a
position in this project's words (`first`, `second`, `band_first`,
`band_second`, `free`, `prose`, `note`), not Ganjoor's numbers, so a second
source can use them. **`text_fa` stays what everything counts and searches,
and is by construction the counted units' lines** — the document refuses to
exist otherwise, so a word cannot be counted that no reader can find. The
`documents` index stores the units unindexed (`enabled: false`) plus `work`,
`section`, `order` and a `heading` (author, work, sections, title) to find a
text by.

**Corpus v17 is served since 2026-11-14** (DEPLOY §10); v16's indices stay on
the server as the rollback.

**A citation is as long as a line of verse, whatever the text is.** A prose
paragraph can run to thousands of words; a citation from one is the sentence
holding the word, and a long sentence the ten words either side, cut with «…».
One citation per **author**, not per poet; each names its work and its unit.

**The counted words say «متن» and «نویسنده», not «سروده» and «شاعر».**
Everywhere a count is shown — search rows, the word page, the build screen's
level and evidence, compounds, the corpus screen — and the search syntax's
`author:` is «نویسنده». The level's ten poems are ten texts (`MIN_TEXTS`).
The corpus is described as «متن‌های کهن فارسی، بیشترش شعر». **Unconfirmed**:
the words are the linguist's (FOR_THE_LINGUIST L37).

## 2026-11-13 — corpus v17 carries v4's semantic vectors and suspect claims forward

ENGINEERING says both are rebuilt when the corpus text changes, and v17's text
changed. They were carried forward anyway, because the change is small against
what they are built from: a base's vector is the mean embedding of up to six
corpus lines holding it, chosen from about three million, and v17 adds 7,122
band halves and takes 1,676 notes out of the count (data/compare-v16-v17.md).
Rebuilding needs the BGE-m3 model run outside the app. **Recorded as a choice
for the project lead to confirm**, with the rebuild in OPEN_QUESTIONS S41.

## 2026-11-13 — *weakly backed* stays decided by the chain's weakest rule

Was OPEN_QUESTIONS S39. With the weakest rule deciding, هماندیشنده
*hamandišande* is weakly backed, because *ham-* makes a word the corpus has
1 time in 13,598, and on اندیشیدن at three steps it moves from place 401 to
4,730, outside the best 1,000 the screen asks for. Deciding by the chain's
median instead would keep it on the page and would also make زیردانا
well-formed, although *zir-* has 1 corpus word out of 7,830.

**The project lead chose the weakest rule**, the stricter and more honest of
the two: a word is weakly backed as soon as one of its steps is. — project lead

## 2026-11-13 — each built word gets a level, and the list is sorted by it first

**Served since 2026-11-13**, after the project lead's OK to deploy; the
server's check passed and its `/generate` answers carry the level.

**The project lead's choice of 2026-11-13**, from three drafts of the build
screen. A reader who is not a linguist could not tell from three separate
figures — the corpus count, how often the chain's rules make words the corpus
has, how typical the base is — whether a word is one Persian already has, a
well-made coinage or a long shot. Each row now says it as **one of three
levels with one sentence of reason**, and the three figures sit behind
«شواهد» as three labelled fields of up to three dots, each giving its numbers
on a press.

| level | name | when |
|---|---|---|
| 3 | آشنا, familiar | the corpus has the word under **this reading** in at least 10 poems |
| 2 | خوش‌ساخت, well-formed | not familiar, and no rule on the chain is in the lowest third of the measured rules |
| 1 | کم‌پشتوانه, weakly backed | not familiar, and some rule on the chain is in the lowest third (it makes a word the corpus has less than 0.115% of the time on v16) |

**Unconfirmed.** Names and thresholds are ours, built now under the working
rule and served with `confirmed: false`; the ruling is the linguist's
(FOR_THE_LINGUIST L36, in the app's questions). Where nothing can be said —
the corpus was not asked, or, for a word that is not familiar, no rule on the
chain was measured — there is no level, never a guess and never *weak*.

**Sorted by level first** (familiar, well-formed, no level, weakly backed),
and **within a level by the score as before**. The level is decided by the API
(`murfulu/scoring/level.py`) and `_ranked` sorts on it, because a three-step
answer is ranked and paged on the server; the screen's own sort for one and
two steps puts the level first the same way. *No level* sits above *weakly
backed* because silence must not sink a word below one measured and found weak.

**What the level does not use, on purpose.** A spelling-level hit never makes a
word familiar (دانست, 1,273 poems, is "he knew", not the noun). The ground
under the chain does not enter: the project lead moved it down the ranking on
2026-08-17 because it is wrong about prefixed verbs. The weakest rule decides
*weakly backed*, not the chain's median — the mockup the project lead chose
put زیردانا (zir-: 1 of 7,830 words found) below دانگر, which the median did
not. Its cost at three steps is measured in FINDINGS and is OPEN_QUESTIONS S39.

**The corpus version is said once above the list, and beside every count
behind «شواهد»** — not in the sentence under each word. A deviation from
FRONTEND.md's "every count carries its corpus version": one answer is measured
against one corpus, so «پیکرهٔ v16» on every row repeats the line above it and
makes each row a Latin island longer. The numbers that matter for checking —
the counts behind the button — still carry it.

**A zero reads «در پیکره نیامده است»**, *does not occur in the corpus*, on the
row and behind it; «یافت نشد» is gone from the build screen. The line above the
list says the corpus is classical poetry and a word missing from it may be in
use today. This is S33's first option, the copy change.

**The rule pack's sentences have their Latin set apart** (`text/Mixed.tsx`), on
the build, rules, compound and explain screens. Printed plain inside Persian,
the dash of "-ande" took the line's direction and the reader saw «ande-», a
prefix; measured in the browser for -ā, -ande, -ān, -ār and -gar. A test fails
on the old row. — project lead (levels, order); engineering (the rest)

## 2026-11-13 — corpus versions are built on the Mac

Was OPEN_QUESTIONS S35. Measured on v15 (karbon 1.3.2, 2.95 million records):
a corpus build peaks at **7.2 GB resident** and takes 7.5 minutes outside
Docker (ENGINEERING, v15). The production host keeps about 3 GB free beside
Sokhan, so a build does not fit there.

**The project lead decided: corpus versions are built on the Mac**, as v15
was, and the finished snapshot is moved to the server with
`deploy/server.sh corpus` (DEPLOY). — project lead

## 2026-11-13 — a cancelled request no longer ends the wait of the one that replaced it

Was OPEN_QUESTIONS S38, found while the interface was being tidied. The build
and the search screen each cancel the request in flight when the word, the
depth or the query changes, and each cleared its *busy* state in `finally` —
which a cancelled request reaches too. So the old request switched *busy* off
although the new one had only just started: the button read «بساز» and was
live while an answer was on its way, and the waiting line did not show. In the
served app that needed a reader to change the word or the depth mid-request,
which the three-step build's wait invites; in development it was every first
load, because strict mode runs an effect twice.

**Only the request that is still current may clear *busy*** (`!stop.signal.aborted`),
and taking the word or the query away clears it directly, because the request
that was cancelled for it no longer will. The word bank already did it this
way. `web/src/screens/busy.test.tsx` holds both screens to it, and its two
*stays busy* tests fail on the old code.

## 2026-11-13 — cards, a menu that stays, denser lists, larger small print

**Adopted by the project lead on 2026-11-13 and served since that day**, after
he had seen it on the branch `ui-polish`, together with the first round below. Run past the tests and an
independent review before it went out; the review's two findings — a note in
the search results that ran over the figure beside it, and a waiting line no
screen reader was told about — were fixed first.
The first round (the entry below) kept the look and made it consistent. The
project lead's answer was that he had expected more, and of four further
changes offered he chose all four. Colours and faces are still untouched.

**A section stands on the page as a white card.** The page is painted in the
sunk grey (`--ground`) and each thing a reader takes in as one — the results,
one reading of a word, a block of figures — is a white surface with a hairline
edge (`card` in `web/src/styles/page.module.css`). **This replaces *space over
lines* for sections**, the first design principle in FRONTEND.md: with ten
screens of dense rows, space alone no longer said where one thing ended. No
colour was added — the grey has always been one of the three grounds every
text colour is held to 4.5:1 on. On a phone a card runs edge to edge, so no row
lost width; all screens still hold at 320px.

**The menu stays at the top of the window.** In one row from 80rem, all of it
(69px, with less room above it than before); below that only the row of links
(60px), the name scrolling away above it. *You are here* is said three ways:
the accent's wash behind the link, a 3px rule under it, the weight of the name.

**A list row holds the same content in less height.** Nothing was moved behind
an expander — what a row shows by default is the linguist's and the project
lead's to decide. What changed is where things stand: buttons end the first
line instead of taking a line of their own, and parts that stood under each
other stand side by side where the window has room. Measured at 1280px, the
median row: a rule 181px → 99px, a compound 187px (and a 12px gap) → 75px, a
word in the bank 149px → 94px, a built word 277px → 226px. The built word gains
least because most of its height is the note on its rule's bases, which is
content. The rules' figures share one column through `subgrid`, so they line
up down the list.

**The small print is half a step larger**: `--text-xs` 12px → 13px, `--text-sm`
14px → 15px. Most of what the app shows is set in these two. Half a step and
not a whole one, which would have made `--text-sm` the body size. The line
under each menu item keeps 12px (`--text-2xs`), because the menu's width was
measured against the window.

**Still left alone:** the palette, the faces, the order and wording of the
menu, every sentence except the one waiting line, what each row shows by
default, and the feedback button's corner.

## 2026-11-12 — the interface's controls and states are written once

**Adopted on 2026-11-13 with the second round above**; built on the branch
`ui-polish` and shown to the project lead first.
The brief was to make the interface look more finished without changing its
colours, its faces, its layout or its wording. Nothing here adds a token for a
colour or a size; one token was added, `--screen-gap`.

**A button, a field and a chip come from `web/src/styles/controls.module.css`.**
Each screen had written its own. An audit of the running app on 2026-11-12
found five copies of the same text box, three different ways of showing *this
one is chosen* (a filled accent block on the rules screen, the accent's wash
with the control edge on the compound screen, the page's white with a grey edge
on the questions screen), and two screens — the word bank and the questions —
whose buttons were the browser's own grey ones because no rule had been written
for them. Those two also drew their text boxes with `--line`, the 1.26:1
separator, against the rule that a control's edge is `--line-strong`. A screen's
stylesheet now takes a control with `composes` and adds only where it sits.
*Chosen* is one thing everywhere: the accent's wash and the accent's edge.
`contrast.test.ts` holds every stylesheet with a field to the shared one.

**A screen's frame, the line under its heading, its error line and its waiting
line come from `web/src/styles/page.module.css`.** The line under the heading
stood 12, 16, 24 or 32px below it depending on the screen. A failed request was
one line of the faintest grey; it is now a box with an edge in the caution
colour and the body's ink. Six screens showed nothing between the heading and
the answer; they now say «در حال خواندن…», the word bank's own sentence, after
300ms.

**The masthead is one row only from 80rem.** It was 48rem, set when the menu
had six items. With nine the menu did not fit beside the brand below 1310px:
measured at 1024px, «پرسش‌ها» and «پیکره» were cut off with no fade and no
scrollbar; at 1280px «پیکره» lost 29px. Below 80rem the brand keeps its own
line; the links stand a step closer between 48rem and 86rem so the row fits a
1280px window; the fade stays for as long as the row can overflow (below
64rem); and the menu scrolls the current screen's link into its middle, because
on a phone it shows three of nine and on six screens the current one was off
the edge.

**A search result lays itself out by the width of the list, not of the window**
(a container query). From 960px the filters take a column beside the list, so
between 960px and about 1130px the four-column row was wider than the list and
the counts ran over the filters — seen at 1024px.

**Left alone on purpose:** the palette, the faces, the type and space scales,
the order and wording of the menu, the feedback button's corner, and every
sentence in the interface except the one added waiting line.

## 2026-11-12 — the questions after the word bank, and what we decided instead of asking

The project lead's rules for the questions (2026-11-12): only questions that
block work; each ends with our proposal and why, in one sentence; nothing is
asked whose answer we are certain of — it is decided here instead. Applied in
`rules/questions_fa.yaml` (version 2).

**A question can be deferred** — a fifth state (migration 0010), neither
waiting nor withdrawn, shown under «فعلاً پرسیده نمی‌شود» with its reason. L26
is deferred until the linguist's corrected rules arrive, reworded with the
1.3.2 numbers and with هوشواره (L35) as an example. A blocking question listed
under `withdraw` is now withdrawn (L17, L17b, L13); before, only questions that
did not block work could be.

**Decided without asking, because the bank answers it:**

- *The bank's spelling of a finished word wins over the grammar example and
  over what the engine builds.* بخرد is *bexrad*, نستوه *nastuh*, دربان
  *darbān* in the bank, as the grammar writes them; the grammar's «Drabān» is a
  slip. Where the bank disagrees with an older grammar example — چشمه
  *Češme* against the example's *Čašme* — the bank, his later and reviewed
  work, wins.
- *The vowel the engine puts into a joint is ours to fix, not his to rule
  on.* bexerad, talxevaš and naseteh come from the engine joining a prefix or
  suffix with a vowel the finished words do not have (مهوش *mahvaš* is the
  pattern for تلخوش). Recorded in OPEN_QUESTIONS; nothing changed yet.
- *آموزگار against آموزگاری* is karbon's own inconsistency (UPSTREAM A16),
  not a question for the linguist.

## 2026-11-12 — the linguist's word bank decides what a word is

Approved by the project lead on 2026-11-12: adopt the linguist's names one to
one, keep loanwords out of word formation but visible, build on the Mac and
deploy only on the project lead's word.

**Word formation reads the linguist's groups, not the dictionary's label.**
karbon 1.3.2 carries his twelve word-bank groups per entry (`bank_group`), and
`rules/bank_groups.yaml` says what each feeds (`murfulu.lexicon.bank`). A
reading feeds the union of its groups' classes; 2,986 words sit in more than
one group, and آرش, two dictionary rows filed نام and کارنام, now feeds both.
`pos` stays the dictionary's label. A snapshot from before 1.3.0 has no
groups and falls back to `rules/lexicon_categories.yaml`, unchanged.

**The mapping of the new groups is ours where it is not his** (`grounding:
ours`, asked in L17d): کاربهر feeds کارنده‌کاربهر — Dehkhoda labels most of
these entries نعت فاعلی and 448 of 1,106 end in «نده», while the full done-to
participles are filed برنام; about thirty are marked «ن مف» (پسند، دمید), and
L17d proposes following that mark; پسوند، پیوند‌واژه and صوت feed no rule, because no
rule takes one and an affix entry is not a base. صوت is not the rules'
ندایی, which is a vocative form the rules build.

**A loanword builds nothing, whatever its other groups say.** The linguist's
word-bank document (2026-11-09) keeps وام‌واژه out of word formation for now;
the 14 loanwords filed in a second group are out too. They stay in the
lexicon, in the corpus links and in the word bank.

**His names, everywhere a reader sees one.** The two stems are پیشین‌کاربن and
کنون‌کاربن (karbon's `bank_labels`), no longer کاربن یک and کاربن دو — in
`rules/word_classes.yaml`, in every rule label (`TYPE_FA`, the pack rebuilt by
`tools/build_rule_pack.py`) and on the search screen. The machine ids
`karbon_yek` / `karbon_do` stay: they are written into every stored
derivation. چون‌واژه، جانام and پیش‌واژه are his own group names, so they are
confirmed (L17 and L17b closed); only the vocative is unconfirmed (L17c).

**L26 is a switch, off.** Whether «نام» in the rule table takes a کارنام is
the linguist's, and he is revising his rules. `karnam_counts_as_nam` in
`rules/bank_groups.yaml` keeps today's behaviour; on, `rules.pack.load` widens
every active rule whose input names نام — and every slot rule with a نام in
front (L18) — to take a کارنام, and marks the pack version
`+karnam-as-nam`, so a derivation built under one setting is never taken for
the other. `tools/measure_karnam_switch.py` counts both settings; on
`lexicon-20261111` (8.5 minutes):

| | off (today) | on |
|---|---:|---:|
| readings that feed a کارنام and no نام | 10,645 | — |
| forms at one step, every reading in word formation | 1,949,859 | 2,651,592 |
| forms in the build's pool at depth 2 (مصدر 1,764, صفت 2,452, اسم معنی 9,873 readings) | **3,036,182** | **29,140,261** |
| of them from اسم معنی | 326,332 | 24,230,447 |
| L26's examples and the هوش family built (دانشمند، امیدوار، دانشگاه، دانشور، هوشواره، هوشمند، بیهوش، باهوش) | 0 of 8 | 8 of 8 |

So turning it on is a ninefold build, not a flag: it waits for the ruling
and for a decision about where such a build is stored.

**Two lexicon overrides retire on 1.3.2.** karbon now reads آزار for آزردن and
گسل for گسیختن on the linguist's answer; the corrections are confirmed and
confined to the two older snapshots (`only_on`). The رُفتن addition still
applies. **Found in review:** the two corrections had changed only the Persian
stem, and the rules build on the Latin one, so corpus v12–v14 built آزردن on
*āzor* and گسیختن on *gosil* all along. Two Latin corrections now complete them
on the older snapshots; 1.3.2 reads *āzār* and *gosal* itself.

## 2026-11-07 — the api image carries the files its tests read

**The `docker` CI job had been red since 2026-08-20, and only that job.** It
runs the whole suite inside the api image, and seven tests read files the
image did not contain: `.env.example`, `deploy/server.env.example`,
`.gitignore`, `.denylist.example`, and the two search-screen files the syntax
contract reads (`web/src/screens/search/syntax.ts`, `Search.tsx`). The same
tests passed in `lint-types-tests`, so the failure said nothing about the code.

**The image copies those six files rather than the tests skipping without
them.** The syntax contract says why in its own docstring: a contract test
that can be skipped is not a contract. The files are small, public and never
read at run time. The alternative, mounting the checkout into the container in
CI, would have kept `docker run … pytest` red on every machine but the runner.

**The README's code example is a test** (`tests/test_readme_example.py`): it
runs the *Try it* block as written and checks the count it promises and the
four words of the table, because that block is the first code a visitor runs.

## 2026-10-27 — production moves to the VPS

**murfulu is served from a VPS shared with Sokhan since 2026-10-27**, decided
by the project lead on 2026-10-26: the previous host was a workstation
administered by others and never the right home. It stays the fallback,
its stack running and its connector stopped, until the project lead decides
on decommissioning it (around 2026-11-15, after 14 stable days). DEPLOY §0.

**The corpus moved as a snapshot, not a rebuild.** The served v14 came from the
previous host's Elasticsearch in 14 minutes; building it on the VPS would still
have needed `passages` copied, plus a build and a comparison proving the
rebuild equal. Counts and Postgres checksums were compared before the cutover.

**`deploy/server.sh` knows a fallback host** (`MURFULU_FALLBACK_SSH_HOST`)
instead of assuming the Mac is the other side: `counts`, `corpus`, `db`,
`db-back`, `cutover` and `rollback` work against it, and the Mac stays the
fallback when it is unset. `cutover` now refuses to switch unless `check`
passes.

**A memory ceiling per service, 4.9 GB in all, and a 1 GB Elasticsearch
heap.** Sokhan needs ~7.5 GiB of the 16 GB. A 2 GB heap was tried first and
left only ~0.5 GB of the 3 GB limit for Lucene's page cache; the 1 GB heap
had run production for 9.6 days at 28% use with no old-generation GC.

## 2026-10-25 — the repository is public

**One commit, not the history.** The history named the production host and
people, and a force-push does not take old commits off a public host. The
development history stays in a private repository; this one starts at the
cleaned tree.

**The host's specifics are local files** (DEPLOY.md §0): `deploy/host.env`,
`deploy/ssh_config` and `deploy/cloudflared/config.yml`, each from the
`*.example` beside it.

**A pre-commit check holds the line, with its sensitive half kept local.**
`tools/public_check.py` carries the patterns that reveal nothing; the terms
that would reveal something — host, address, tunnel, names — live in a
gitignored `.denylist`, because a committed denylist would publish exactly
what it protects. ENGINEERING, "Nothing private reaches the repository".

**Corpus lines are described rather than quoted**, for the same reason the
corpus is behind a password (NOTICE): Ganjoor's text is not ours to give.

## 2026-09-05 (session 25 — جوهر، علت، معلول)

**گوهر is recommended for جوهر, and no word is coined.** Arabic *jawhar* is
Middle Persian *gōhr*; the L30 rule — where Persian has a good word, report
it — covers a loan-return as much as a native word. The technical compound
(جوهر فرد) is left to the linguist, because the corpus shows the poets kept
the Arabic there (35 lines to 3). Unconfirmed — L33.

**A cause/effect pair is coined as the two participles of one verb.** علّة /
معلول are one Arabic root; انگیزنده / انگیخته are V-022 and V-008 on انگیختن,
and the family (انگیزندگی، انگیزه، انگیزش) rebuilds entire. A pair split
across two roots would need two rulings and would not read as a pair.

**چرایی is offered for one sense of علت and not as half of the pair.** It is
classical and nominal (22 lines, فردوسی first) but it names *the reason why*
and has no partner for the effect. It cannot be built until چرا is a headword
(B7), and that is stated rather than worked around.

**شوند is not offered until L34 is ruled.** The engine cannot derive it;
offering it would mean handing the linguist a word on a rule he has not
written.

**A Behnevis capital is part of an `/explain` query.** Adjectives and
participles lowercase, nouns and action nouns capitalised. Recorded because
the first pass of this run misread four `rebuilt: false` answers that were
case mismatches; the protocol's verification step now says: query a candidate
in the case of the class you mean, and query both before calling it
unbuildable.

**Definition-derived candidates are recorded beside the lexical ones, not instead of them.** Aristotle's definitions were read and yield جنباننده / جنبانده (V-022 / V-008 on جنباندن — the efficient-cause pair, attested in مولانا's own statement of the argument) and زیرایستا (V-076 + V-024 — the substratum, the shape of *substantia*). They stay second because a definition reaches one sense of each term — the mover, what stands under — and the tradition's words were chosen precisely because they did not. Unconfirmed; L33 addendum.

## 2026-08-29 (session 24 — Windtelefon)

**بادگو is recommended for the wind phone, and the slot route is now a
precedent.** Where the front half of a concept is a concrete noun (اسم ذات),
the V-078/V-079 slot rules coin compounds today with no ruling — the سخنگو
shape, with بلندگو as the modern device-precedent. The verification is
forward-only (S32), and every L32-style report must say so.

**A candidate's obvious place-word gets its entry read before it is offered.**
بادگاه is Dehkhoda's word for a toilet. The cost of not checking would have
been the whole recommendation.

## 2026-08-25 (session 23 — امکان، ضرورت، واقعیت)

**Where a concept has a native verb, coin off the verb.** A مصدر is neither a
nām nor a kārnām, so L26 does not reach it and the V-rules apply: شایستن،
بایستن and کردن build 38 forms apiece where کار builds 1 and توان builds 2.
This is why L31's four terms are the first set in the project's history the
engine derives, and it is the first thing to try on the next term asked for.

**Tail counts decide compounds, not derivations.** karbon headwords compounds
(مرزبوم، سپهسالار، ساختمان) and does not headword regular deverbal derivations
(زندگی، دانش، کوشش، کردار، هستی، گفتمان — none is an entry, and دانش alone has
4,488 corpus occurrences). So a zero on ـستگی or ـایی measures editorial
policy. L29's ـبوم and L30's ـسالار stand; the method does not generalise past
compound tails, and that limit is now stated rather than discovered again.

**A gloss that lands exactly on a European philosophical term is a reason to
check provenance.** 132 lexicon entries mention دساتیر and 52 mention
آذرکیوان. ناور «ممکن… برابر واجب» and کنشمند «صاحب عمل… کننده و فاعل» are both
eighteenth-century forgeries and both were nearly recommended. Every سره
candidate now gets its entry read to the end before it is offered.

**واقعیت is kept out of the modal family on purpose.** Möglichkeit and
Notwendigkeit are modalities of one copula and Persian has two native modal
verbs for them; Wirklichkeit is ἐνέργεια against δύναμις, the other axis —
بالفعل/بالقوه, not the مواد ثلاث. Forcing a symmetric family would make Persian
assert Kant's classification over the one the language actually received.

## 2026-08-25 (session 22 — Demokratie)

**مردم‌سالاری stands; we do not offer a replacement.** It is wholly Persian,
established, understood, and on the only tail with real lexicon support —
ـسالار at 16 entries against ـشاهی at 5 and nothing at all on ـفرمانی or
ـتوانی. Where a language already has a good word, the coining protocol's
output is a question about it, not a rival for it.

**A candidate the engine derives is not thereby a candidate.** مردمگانی comes
back `rebuilt: true` on N-067 and was rejected anyway, because N-067's own
example خدایگانی is not a headword and the ـگانی tail carries grape varieties
and tanned leather. Buildability is a necessary test and never a sufficient
one — stated here because the بانگا precedent in L27 makes it easy to read
`rebuilt: true` as an endorsement.

**L26 and L28 are not one question and stop being carried as a pair.**
Rechtsstaat needs both rulings; Demokratie needs only L28, because مردم is
filed اسم ذات and داد is filed اسم معنی. The two are separable, they differ in
cost, and the linguist should be able to rule on either alone.

## 2026-08-24 (session 21 — a Persian word for Rechtsstaat)

**دادبوم is the recommended rendering, and the head was chosen on tail counts
rather than on the calque.** دادشهر is the closer copy of the German — شهر in
its Middle Persian sense of *realm* — but the lexicon has **3** entries ending
in ـشهر and all three are about the city, while **14** end in ـبوم and 12 are
اسم مرکب of the shape «[X]-land», one of which Dehkhoda glosses «کشور پاک».
The corpus agrees: ـشهر compounds there are town names. Recorded so the
recommendation is not re-argued from the calque alone. Unconfirmed — the
ruling is the linguist's, as L29.

**A candidate being free in the corpus is not a candidate being free.** The
corpus is classical and the terms are modern, so every surviving candidate is
also checked outside it before it is offered. دادمندی has 0 occurrences in
25,497,189 words and is nonetheless in modern use meaning عدالت; it was
withdrawn on that check alone.

**Rule of law, Rechtsordnung and Rechtsstaat are kept apart in the
candidates.** دادسالاری names a *rule* and دادسامان names an *order*; only
دادبوم/دادشهر/دادکشور name a **state**, which is what *Rechtsstaat* is a
predicate of. Offering the three as alternatives for one another would repeat
in Persian the conflation the German term exists to avoid.

## 2026-08-20 (session 20 — the tables are reversed, the affixes stop doubling, and the questions screen turns pages)

**The decomposer reverses the glide table, not a list of sound changes.**
`glides.unapply` is `glides.apply` read backwards, off the two shapes the table
itself has. Adding *y* between two vowels lived in one direction only, so the
engine built گوینده and then reported it as a word that cannot be built —
455 of 793 one-step glide forms over a 300-reading sample. Nothing about the
*y* is written out anywhere as Persian phonology; if the table changes, both
directions change with it.

**The round trip is a test, not a habit.** Every worked join in the glide
table is now asserted in both directions in the same parametrised list — what
the engine joins, it must be able to unjoin. A one-directional table is the
kind of fault that hides for as long as nobody happens to hand an output back
in as an input.

**Undoing a glide proposes; it never accepts.** A base reached by taking a
*y* back out has exactly the standing of every other proposal — it survives by
being in the lexicon and by rebuilding the word exactly. So the refusals hold:
*Mowlānā* and *Fanā* are still refused, and the cost of the extra proposals
(0.40s → 0.61s over six analyses) is paid in the rebuild, which is what the
rebuild is for.

**The search filters are a form, not a stack of boxes.** Each row is a label
in a fixed column and its controls in the next, so everything starts on one
line down the panel; every control has one height, one edge and one corner,
which meant taking the platform's own `select` chrome away with
`appearance: none` and drawing the arrow back; and the panel's ground sits
behind its explanation and its result rather than behind everything. The
project lead's word for the old one was that it looked like the eighties.

**The screen is Persian, and now the answer is too.** The ruling box had a
Behnevis field and an English field under it. Both were ours — the form the
project holds, and the language the repository is written in — and both sat
under the linguist's answer asking to be filled in. The *question* stopped
being shown three ways on 2026-08-16; the answer kept all three until
2026-08-20. `ruling_latin` and `ruling_en` stay in the store and in the export,
and a ruling that carries a Behnevis form still shows it. They are no longer
asked for.

**English evidence is not shown at all.** What a question carries under
«شواهد» was imported from our own Markdown, and it reached the screen as
left-to-right prose inside a right-to-left page, emphasis marks and all —
unreadable to the one person the screen exists for. Persian evidence still
shows; the **files** are the evidence a question actually turns on and they
were never the problem. The fold is not drawn when it would open onto nothing.

**A question's state is a badge, and why it was withdrawn is a sentence.** With
one question on screen at a time, whether *this* one is answered is the first
thing a reader needs and it was a small grey word at the end of the header. It
is now coloured by state and sits beside the reference. And «پس گرفته شده» had
no account behind it on screen although the store keeps one — `withdrawn_because`
is now printed.

**A ه standing after ا is never the silent one, whatever the Latin says.**
`join_fa` reads the Latin to tell بندگی from شاهگان, and that is right — the
Persian letter alone cannot separate them. But karbon writes a *pronounced*
final ه as **e** for **777 of the 803 readings ending in ـاه**, so the rule was
deleting a consonant and building شاگان، شاگین، شاگیدن: 28% of one-step forms
over a 40-reading sample. The one ending where the Persian settles it on its
own now overrules the Latin, because a silent ه writes a short *e* and a short
vowel cannot follow a long ā.

**Narrow on purpose, and it is not a workaround of the data.** کوه is *kuh* and
میوه is *mive*, both written وه, so nothing outside ـاه is guessed at — 204 ـوه
readings stay as karbon has them. And the reading itself is untouched: `Šāe` is
still what the lexicon hands us, still what the screens show, and
`/explain?word=گلوگاه` still fails. What changed is our orthography, not
karbon's value. The fault is UPSTREAM A9 with the numbers a pull request needs.

**A suffix may be added once per path, as a prefix already could.** The guard
was written for prefixes on 2026-08-15 and suffixes were left out on the
reasoning that *andišidegi* + *-i* is a real pattern — which is two different
suffixes, and nothing checked the other case. The engine built *Golstānstān*,
*Golzārzār*, *Golkadekade* and *goftee*: 2,725 of 161,774 forms over a
120-reading sample, 1,830 distinct spellings, **none of them in 25,497,189
tokens of corpus**. Settled by measuring, as the prefix half was, because
waiting is never the reason something stays wrong.

**Keyed on the affix, not the rule id — and here it matters more than it did
for prefixes.** N-093 and N-095 are both *-i*; N-074 and N-077 are both *-vār*.
A rule-id guard would have let one follow the other and built *Goliyi* and
*golvārvār* under two ids.

**What the guard is not.** It is not a ban on suffixing a suffixed word:
*Ravandegi* is *-ande* then *-gi* and is untouched. It is not about spelling
either — *nā-* in front and *-nā* behind are two affixes, and *Nāgolnā* still
builds. **Unconfirmed in one narrow place**: two different suffixes spelled
alike are refused together, which is the *andišidegiyi* case, and that stays
question L.

**The questions screen shows one question at a time.** Sixteen questions, each
several paragraphs with its files, its evidence and a box to answer in, was a
page minutes long with nothing on it saying where you were — the project lead
asked for next and previous on 2026-08-20. Next, previous, «پرسش ۳ از ۱۴», and
the bar repeated under the card because the moment you want the next question
is when you have read to the end of this one.

**Which question is open is in the address** — `/questions?q=L1`. A question is
a thing to point at, the same reason `/rules/{id}` has been a stable address
since the beginning.

**A question stays on screen when its own state changes underneath it.** The
screen opens on the unanswered; answering one makes it answered, and a filter
applied blindly would drop it and move the reader on, so the ruling just
written would vanish before it could be read back. It is held until the reader
moves. Choosing a different box clears the place, because that *is* the reader
asking to go somewhere.

**The last two `ch` line caps are gone.** `--measure` became the page width on
2026-08-18 on the project lead's own words — *do not add a line break when
there is enough space in the line* — but two screens kept a cap of their own:
the questions screen at 60ch and the word screen's definition at 62ch. A `ch`
is the width of the Latin zero, so 60ch is about 111 Persian characters, and
inside a card most of a 78rem page it broke every line at roughly half the
width. Neither has a cap now.

**An account carries `glide_id` beside `stem_form`.** The explain screen would
otherwise have shown «gu + -ande» with a letter appearing from nowhere. A
reader who cannot see where the *y* came from cannot check the account, which
is the whole purpose of the screen.

## 2026-08-18 (session 19 — the compound row shows its working, and six screens say it plainer)

**A compound row carries «راه ساخت»**: the front half and what the rule counted
it as, the behind half with **the infinitive it is a stem of**, what the two
make, and the rule's own sentence. The row named the parts and hid the rule,
so *where does دستور come from* was unanswerable on screen. The verb behind the
stem is the new fact — `Verb.infinitive` is carried for display only and never
used to build anything.

**Folded, not open.** Twenty rows of four lines is a scroll; checking one claim
is a deliberate act.

**The three counts, reordered.** «دستور می‌تواند ۴٬۶۵۲ ترکیب بسازد؛ پیکره ۱۰۹
تای آن را دارد. با ۱٬۷۴۱ واژهٔ دیگر سنجیده شد» → the corpus no longer *has*
them, they *appear in* it, and the third figure now says what it is: words
tried in the second position.

**The affix screen offers its vocabulary.** The meaning box accepted free text
over a closed set of 42 — a reader typing مکان got nothing and learned nothing.
Six buttons with their affix counts, plus a `datalist` of all 42. Same shape as
the example words on build and compound.

**The questions screen counts by state, and the counts are the filter.** One
checkbox became five boxes — همه، بی‌پاسخ، کار را متوقف کرده، پاسخ داده شده، پس
گرفته شده — over the store's own four states. **It does not invent a
*resolved* state**; that is a database change, not a screen one.

**The account id is off the questions screen.** «شما به‌عنوان expert-1 می‌توانید
پاسخ دهید» named a row in a table: one account, no roles since 2026-08-17. What
a reader can act on is whether answering is open.

**Two messages say it with an example instead of a term.** «الگوهای دو-بُنی بر
این واژه کار نمی‌کنند» asked a reader to know three words to learn one fact; it
now names گفت‌وگو and says how many rules ran and how many did not. The explain
screen's «هر یک از اینها دوباره ساخته شد» described the engine's own two-pass
check — propose backwards, rebuild forwards, keep what reproduces the spelling
— which is our business, not the reader's; it now says only that the routes
shown all reach this spelling and that meaning decides between them. Both were
reported not understood by the project lead on 2026-08-18.

**Question text is no longer justified.** Justification stretches word gaps to
force a flush edge, and on this measure that is what read as broken lines.

**The ⓘ occupies its own circle.** It was a 44px button pulled back by negative
margins on both sides, which collapses its footprint to nothing — so it printed
on top of whatever letters sat beside it. The box is the circle now; the touch
target is an absolutely-positioned overlay.

**A zero says why.** کار builds nothing — it is filed اسم معنی, which the
source grammar makes a کارنام, and all six slot rules take a نام — and the
screen answered with three figures about nothing («۰ ترکیب … ۰ تای آن … ۱٬۷۴۱
واژهٔ دیگر آزموده شد»). The route now serves both sides of the mismatch
(`word_classes`, `slot_wants`) and the screen writes the sentence from the
pack's own Persian, ending on the fact that the front slot's reach is an open
question (L18) rather than implying the word is at fault.

**The words nobody has written are reachable.** The compound list was the
attested one and nothing said so: دل shows 109 of 4,652, and the other 4,543 —
what this project exists to produce — could not be asked for from the screen at
all. Two buttons, counts on both, corpus first.

**A stem carries its infinitive.** «رو ۹۰٪ · آور ۹۰٪ · هز ۹۰٪» asked a reader
to place bare stems; it is «رو (رفتن)» now, from the same snapshot the stems
come from, and a nominal rule's bases show no brackets because they have none.
**And the rule is written out under it**, in the shape the step rows use — the
block said «دستور N-098» and left the reader to remember what that was.

**`npm run build` is the check, not `tsc --noEmit`.** The deployment build
failed on a type the loose check had passed — `TALLIES.find(...) ?? TALLIES[0]`
is possibly undefined under the app's own tsconfig, which `tsc -b` uses and a
bare `--noEmit` does not. Anything going to the server is built the way the
image builds it, first.

## 2026-08-18 (session 18, after — the stems filter as well as label)

**The two stems are the second filter.** A stem is where a word starts, so it
is the axis a reader wants beside the class — *show me only what گو makes*.
They were labels first; the project lead asked for filters, and he was right
the first time he raised it.

**Both are on when the screen opens**, and absent state means all: an answer is
not narrowed until a reader narrows it.

**The last one cannot be turned off.** An empty screen would say nothing about
why it is empty, so the final stem stays on and the press does nothing.

**Narrowed before grouping, so the class tiles recount.** A tile counting the
whole answer under a filter would put a number on itself that disagrees with
its own list. Checked against گفتن: both on gives کارنام ۹ / کارنده‌کاربهر ۸ /
… and turning گفت off gives ۵ / ۶ / … which sums to گو's 22.

**A word belongs to a stem if *any* of its routes starts there**, not just the
first. Measured on گفتن — 16 from گفت, 22 from گو, **none reachable from both**
— so on this data the two are a clean split and the parts add up to the whole.
Written for the general case anyway, because that is a fact about this word and
not about the grammar.

## 2026-08-18 (session 18, after — the search filters are open and the guide is an ⓘ)

**The filters are on the screen.** They were behind «ساختن جست‌وجو» and a
reader had to know to press it. The project lead: *the filters should be modern
and visible on search.* The builder still writes into the box and never runs
it, so nothing about *one language, one box* changes — only whether the reader
has to find it.

**And the screen still asks the API nothing until it is asked something.** That
rule was written when the panel was folded, and it survives unfolded: the word
classes are the one control needing `/rules`, and the list is fetched when a
reader first reaches that select — on focus or on a press — not on load. Two
tests hold it: one that `fetch` is untouched on arrival, one that reaching the
control loads the list.

**The class control renders before its list arrives, and leaves if the answer
is empty.** *Not asked yet* and *asked, and there are none* had to stop looking
alike: before the ask it must exist so a reader can reach it, and after an
empty answer it must go — an API a version behind serves no classes, and this
control losing itself quietly is what keeps it from taking the screen down.

**Information is an ⓘ, not a grey bar.** «راهنمای نحو» was a full-width panel
that read as an action being offered. It is now a small mark beside the field's
label. This is the same call as the example chips earlier the same day, and it
finishes it: what the app *offers* looks like a control, what the app *explains*
looks like an ⓘ.

**A control is never narrower than its longest word.** The option text is
phrases — «پایان‌یافته به», «نابِسودکارواژه», «واژه‌نامهٔ کاربن» — so the selects
size to their own content rather than to the column. Checked in the browser at
1280px and 375px with the longest option selected in each: nothing clipped,
and no sideways scroll.

## 2026-08-18 (session 18, last — the row says its four parts, and the screen shows its stems)

**The row states the score's four parts, in words.** FRONTEND.md has always
required *its parts, never one number*, and three of four reached the screen
while the fourth — rule productivity — was computed, sent, used to sort, and
never shown. The row now carries: what the corpus has, what the middle step
stands on, what each rule built and how much of it was found, and what the
base means against the bases its rule takes.

**No rate is shown where a count will do.** The project lead's objection stands
and is the rule from here: *a reader cannot read a percentage whose method they
were never told.* So «۸۵٪ — زیاد» becomes the five bases the figure was measured
against with the base placed among them, and the chain's median realisation
becomes each rule's own «۵٬۱۹۶ ساخته، ۳۵ پیدا شد». The median was chosen to rank
a list and is true of no rule in it: وارفته's two steps realise 0.67% and 9.18%.

**Never «هیچ‌کس ننوشته».** A draft of the middle-step sentence said nobody had
written the intermediate form. FRONTEND.md forbids *does not exist*, and the
corpus is classical poetry — a word absent from it may be ordinary prose. Every
claim now names the corpus version. The rule applies to written interface copy,
not only to the evidence line.

**The two stems are named, and counted.** «بر پایهٔ raft row» became کاربن یک
and کاربن دو, each with its Persian, its Latin and how many words start there —
16 from رفت and 22 from رو for رفتن. The split was measured all along and
thrown away, on a screen belonging to a project named after kārbon.

**The classes are a grid of tiles, and the words sit below it.** Stacked
full-width rows ran to ~1,100px of index before a word appeared, and a folded
class and an open word were the same shape. A tile has a surface and a border;
a word row does not. **The words render below the whole grid**, never inside a
tile: the first attempt let the opened tile span the grid and pushed the other
five classes below a screenful of words, which is the fault being fixed rather
than a smaller version of it. One class open at a time, marked on its tile.

**A step shows what it makes.** `raft + vā- ← vāraft`. The chain was there and
the arrow was missing; a reader had to work out that each step's base was the
one above's output. Derived, not sent: a step's result is the next step's base.

## 2026-08-18 (session 18, after — a route says which one it is and what it means)

**A step carries the sense its rule holds.** `/generate` sends `tags_fa` on
every worded step: the tag's own `gloss_fa`, read from the rule pack and never
written in the API. Without it the four routes to وارفتنی printed the same
sentence four times, because `explanation_fa` describes mechanics and the
mechanics are the one thing those four rules share.

**Only on the worded shape.** `worded=false` exists so that بلند's 8,731 steps
stay readable, and a meaning is wording. A test asserts the unworded step does
not carry it.

**An empty list, never a missing key.** A rule with no tag sends `[]`. A caller
should not have to tell *no sense* from *this build is older than the field*.

**Every route is numbered and boxed.** «راه ۱ از ۴». Four routes in one panel
separated by a gap read as one list of twelve rules — which is exactly what the
project lead reported. Numbering only appears where there is more than one
route, because «راه ۱ از ۱» is noise.

**What this does not decide.** Four rules that attach the same prefix and
differ only in meaning may be right or may be one rule with four senses. That
is the linguist's, and the same question as S26 on the compound screen. The
display now shows the difference either way, so it does not depend on the
answer.

## 2026-08-18 (session 18, last — the copy button goes)

**A built word has two actions, not three.** «رونوشت» — which copied the
Persian form to the clipboard — is removed on the project lead's word: not
necessary. What is left is «راه ساخت», which opens the chain of rules that
produced the word, and «داوری», which is how an expert rules on it. Explain and
judge; taking is what a reader's own selection already does.

It was there for a stated reason — *translators paste these into their own
text* — so this is a decision rather than a cleanup, and it reverses that one.

**One thing it took with it, caught in the browser and not by the tests.** The
button shared its whole declaration with the expander: the CSS read
`.toggle, .copy { … }`. Removing the copy half left `.toggle` with nothing but
`color: var(--ink-faint)`, so «راه ساخت» stopped being a touch-sized control in
the accent colour and became a line of faint text — and every test still
passed, because none of them asserts a colour or a height. Restored, and the
rule now names one selector.

## 2026-08-18 (session 18, later still — the build screen leads with its classes)

**A word class is closed until it is asked for.** The build screen showed the
classes and then opened all of them, which made the grouping invisible: 660
words in 8 classes per reading, 47,802px of page. It now shows the eight
classes with their counts and what each one means, and opens the one the reader
presses. The project lead: *the reader sees a long list although we have
categories; she should see the categories first.*

**Nothing is dropped, and the twenty-row fold inside a group stays.** An opened
group still starts at twenty and says on the control how many it holds back —
the rule that an absent word is ranked down and never removed is unchanged.
What changed is only the order in which a reader meets a class and its words.

**The class explanation is written out, not put in a tooltip.** Forced: the
heading is now a button and `Term` is a button, and nesting them is invalid and
unreachable by keyboard. It is also right — the folded list is where a reader
decides what کارنام means to them, which is the same argument the navigation's
gloss was settled on the day before.

**A term is set back by order and spacing, never by fading an ink token.** A
15% `opacity` over `--ink-faint` failed axe's contrast check on the phone
profile. The token sits at the floor already.

**The dev server cannot reach the API, and that hides tests.** It proxies to
8010 and the API container publishes no port, so Playwright skips its
data-dependent tests and the run still reads green. Bridging the two for a
session ran 4 that had been skipping and 2 of them failed for real. No fix
committed — the bridge was temporary and removed — but this is why a green
layout run is weaker evidence than it looks. Recorded in OPEN_QUESTIONS.

## 2026-08-18 (session 18, later — four faults from a walk through the app)

**A paragraph wraps where the page ends, not before it.** `--measure` is
`var(--page-max)`, and the word screen's definition loses its own `62ch`. The
reasoning is measured and written up in FINDINGS.md: `ch` is the width of a
digit, which Farhang2 draws 1.83× wider than a Persian character, so `68ch` was
124 characters and not 68. The token is kept rather than deleted — a real
measure, if one is ever wanted, belongs there and has to be written in
something calibrated to Persian.

**The four example chips are folded into راهنمای نحو.** Each of them was
already a row in it, so this removes a duplicate rather than a feature. They
were also the only thing on the screen that looked like a button without being
a control the reader had asked for, which is what the project lead named. The
empty state still carries a working example, as FRONTEND.md requires: the
input's placeholder is `*نا`.

**The corpus screen names its source, and still knows its identifier.**
`source_name_fa` beside `source_id`, on exactly the terms `licence_fa` was
settled on the day before — a fact about the source, not a measurement, so
`from_document` fills it in by source id and a report written before the field
existed says «گنجور» without waiting for a re-ingest. The identifier falls back
in for a source we have no Persian name for: named badly beats not named.

**The search screen's purpose line is the project lead's wording.** It now
reads «در اینجا می‌توانید واژه‌ها را بر اساس وندها، گونه یا بسامد جست‌وجو
کنید.» This **drops الگوی حرفی**, which the previous sentence named and which
the screen can still do — the builder's first control is labelled الگوی حرفی
and `*nā` is the placeholder in the box. Recorded because it is a real
narrowing of what the sentence claims, not a rewording, and it was the project
lead's text.

## 2026-08-18 (the masthead, later — where the menu sits)

**The navigation is centred on the page, not left over beside the brand.** The
masthead was a `space-between` row: the brand at the right edge and the menu
filling everything to its left, so the menu ended hard against the far edge.
The project lead asked for it in the centre. From the 48rem breakpoint the
masthead is a three-column grid — brand, menu, empty — with equal outer
columns, and equal outer columns are what put the middle one on the page's
centre line.

**The brand's line wins over the exact centre when the window is narrow.** The
brand column has a `max-content` floor, so the name and the tagline stay on one
line; at 1280px that costs the menu about forty pixels of centring, and at
1600px it costs nothing. Measured: the menu is 893px wide, so a symmetric
layout with the tagline unwrapped needs about 1400px, which most desktop
windows do not have. A wrapped tagline reads as broken; a menu slightly off
centre does not.

**The narrow layout is untouched.** Below the breakpoint the menu is still a
scrolling row under the title, with the fade at its edge — centring a row that
overflows would only hide its first item.

## 2026-08-18 (the font licence)

**Farhang is paid for, and S25 is closed.** The project lead bought the font.
The licence question raised the day it went in — whether it could be served and
whether the files could sit in a repository due to go public — is answered by
the purchase, and this project does not raise it again. The six-digit code goes
into the comment at the top of `web/src/styles/farhang.css` when it is to hand;
`FontLicense.txt` already sits beside the files, which is what fontiran's terms
ask for.

## 2026-08-17 (session 17, later — the app explains itself)

**The search gets a builder, and the builder writes the query.** The project
lead chose this over a separate simple mode. Selects for the pattern, the word
class, the population, the frequency band and the century compose the same
string into the same box, live and visible, and the box is still what runs.
One language, one address bar, one thing to paste to a colleague — and the
reader who watches the box fill in has learnt the syntax without being taught
it. This extends the decision Facets.tsx already made for narrowing rather than
reversing it: *a facet writes the query it stands for and the box shows it*,
moved to before the first search. A simple mode with its own state would have
been two ways to say one thing, and an expert reading over a writer's shoulder
would have had nothing to read.

**The builder edits the query; it never rebuilds it.** A control it has no
field for — `tag:ja` — survives everything the builder does. It also asks the
API for nothing until it is opened: fetching the word classes on mount broke
*the screen asks nothing until there is a query*, and the test that says so
caught it.

**The syntax lives in one file and a test holds it to the parser.**
`web/src/screens/search/syntax.ts` is the only place a field name is spelled,
and `tests/test_search_syntax_contract.py` reads it and asks `query.py`. Three
parts of the screen used to spell the syntax out for themselves and one of them
had been wrong for a year.

**The parser names its faults; the interface says them.** `QueryError` carries
a code and the parts of the fault, and the Persian sentence for each lives in
`Search.tsx`. The English stays in the error body under `said` for the log. An
API a version behind still gets a Persian sentence, just a general one.

**A `licence_fa` beside `licence`, not instead of it.** The English is what the
ingest log and NOTICE carry and it does not move; the reader gets Persian. A
source that has not written one falls back to the English, marked as English so
it does not read as broken Persian.

**Dates are European.** `fa-IR` alone gives the Persian calendar and the corpus
screen read ۲۶ مرداد ۱۴۰۵. Only the calendar changes: the month is still named
in Persian and the digits are still Persian, because only the calendar was in
question.

**The menu says what each screen does.** Eight nouns — ساخت، ترکیب، تحلیل — that
a first-time reader cannot tell apart. Each screen gains a `gloss` of three or
four words, shown under the name rather than hidden behind a hover, because the
reader who needs it is on a phone and a phone has no hover. It is the link's
*description*, not part of its name, so a screen reader still announces
«ترکیب، پیوند» and then the explanation.

**A small ⓘ is the pattern for explaining the interface's own words**, and
`Term` stays the pattern for explaining the grammar's. The difference is where
the Persian comes from: the rule pack for a grammar term, the interface for
«املای جداگانه». Both open on a press now — neither did.

**Compound rows say what they build.** Two rules that write the same letters
are kept, which was settled when compounding was built and is not reopened;
what changes is that the row now shows the class it produces, which is the one
thing that differs between them. And the evidence is qualified as the
*spelling's*, because that is what the corpus was asked and all it can answer.

## 2026-08-17 (session 17 — the interface face)

**The interface is set in Farhang2, on the project lead's word.** It replaces
Vazirmatn, which was chosen in PLAN 7.1 for being the standard open Persian web
face rather than for being the right one for this app. Three weights are
self-hosted from the Drive archive — 400, 500 and 700, the only ones the type
scale names — and Vazirmatn is uninstalled rather than left behind as a
fallback: an unused 200 KB in the tree invites someone to wonder which face is
really in use.

**Inter keeps the Latin forms, and this is not a compromise.** Farhang2 v2.100
has no `ā ē ī ō ū š ž č ğ` at all — measured, in FINDINGS — so setting Behnevis
in it would split a single word across two faces. The rule from FRONTEND stands
unchanged: Persian is the interface, the Latin forms are data, and they are set
in different faces on purpose. Inter is now also the second name in the Persian
stack, so the eighteen characters Farhang lacks fall to a face we picked instead
of to whatever the reader's machine offers.

**The licence is not settled and the font is in the tree anyway.** Farhang is
commercial software from fontiran.com and our copy has no licence code in it.
The working rule is to build what is right now and record what is unresolved,
so the files are in place, the licence text sits beside them, and the blank code
is written into `farhang.css` where it will be seen rather than into a document
nobody opens. **Registering the licence, and deciding whether the font files may
go into a public repository, are the project lead's** — OPEN_QUESTIONS S25.

## 2026-08-17 (session 16, later — publishing and the credential)

**Murfulu is published at `murfulu.mosaic-hub.de`, through a Cloudflare Tunnel
rather than a server.** The sibling apps on this domain already work that way —
`sokhan` runs from a workstation and reaches the internet through `cloudflared`
— and following the pattern removed the whole server question rather than
answering it. Three consequences and none is a downgrade: Cloudflare terminates
TLS instead of Caddy, `cloudflared` creates the DNS record instead of a person,
and **ports 80 and 443 are not open at all**.

**Caddy binds to `127.0.0.1` and the site address carries its scheme.** Both
were wrong for this shape and both were quietly unsafe: Caddy asked Let's
Encrypt for a certificate it could never validate behind a tunnel, and it
published on `0.0.0.0`, which on a workstation offers the corpus to everything
on the same wifi as well as to `cloudflared`. `MURFULU_BIND` and
`MURFULU_SITE_ADDRESS` exist for exactly this, and a server sets them the other
way.

**One account, one password, no keys.** A reader needed two credentials to be
useful — the site password to see anything and an expert API token to answer
anything — and the project lead's call is that this is one too many for a
research app with one reviewer. Migration `0008` drops `api_tokens` and the
`role` column; the wall in front of the whole site is the authentication, and
everyone behind it may grade a word, propose a rule change and settle a
question. This reverses PLAN 6.3, which built the roles, and it is the second
time this project has removed a role rather than added one.

**`users` stays, with one row, and that is the deliberate half.** Feedback,
rulings and proposals point at an author and are append-only precisely so a
judgement keeps whoever made it; dropping the column would have discarded that
on nine stored records and made a change of mind an excavation rather than a
migration. The account **adopts the oldest existing one** instead of adding
itself beside it, so records made either side of the upgrade point at the same
author and the history does not split at it.

**What it costs is inter-rater agreement, and it is written down in three
places rather than one.** REVIEW.md's whole argument for storing feedback is
that it becomes the set the scoring weights are fitted against, and its export
carries a per-author pseudonym so two reviewers' verdicts on one word can be
compared. With one identity there is only ever one rater. Records made before
today keep their own authors and stay comparable; the dataset manifest says so
in the field's own description, because a reader outside this repository has no
other way to find out.

**`author_role` is removed from the export rather than left as a constant.** A
constant in a research dataset reads as a distinction somebody measured.

**`may_leave_a_verdict` stays, and is now always true.** A client that stopped
asking could not be told *no* again without being rewritten, and the sentence
*who may grade a word* should live in one place. This project added a third
role and removed it a day later, so the reversal is not hypothetical.

**Elasticsearch gets a snapshot repository, in both compose files.** Not a
preference: `docs/DEPLOY.md` moves the corpus to a server by snapshot rather
than by ingest, and Elasticsearch refuses to register any `fs` repository while
`path.repo` is empty — so the first command of that runbook could not run. A
separate volume from `es_data`, because a snapshot is wanted exactly when the
cluster is being wiped.

## 2026-08-17 (session 16 — the open-questions sweep)

**A cached derivation re-derives its presentation; it does not store it.**
S1 asked whether the stored path should grow the three fields `/generate` shows
and the index does not keep — the base at each step, the *ow → av* stem form,
and the glide alternatives — or whether a cache hit should rebuild them in
memory and use the index only for the evidence. **The second.** Measured on
derivations-v10: the three fields add **245 bytes a record, 18.6%**, taking the
index from 2.28 GB to 2.71 GB and needing a full rebuild to land. Re-deriving
them costs **0.02s at two steps and 0.48s at three**.

**Size is the smaller half of the reason.** The three fields are deterministic
functions of the rule pack, and the pack is versioned. Storing them freezes a
presentation against the pack that produced it, so a `glide_alternatives`
written under 0.1.0 and read under 0.2.0 would be a true-looking figure under a
false label — the failure this project keeps finding, most recently in the two
screens quoting different corpus versions. Re-deriving cannot go stale.

**ARCHITECTURE constraint 6 is met either way**, which is what makes this a
choice rather than a rule. *Every generated word carries its derivation* — and
the stored path already carries the rule ids, the affixes and the glide ids.
What is absent is presentation detail, not derivation.

**A live result is never written into the `derivations` index.** S2 asked how
one could reach it without damage, and both offered answers damage something:
writing by the same id replaces a merged record — 439,078 words are built more
than one way — with a single-source one, and writing only what is absent leaves
the cache unable to find the older forms again.

**So it does not go there at all.** The `derivations` index is a **release
artefact**: it is versioned, built as a batch, compared version against version
by `tools/compare_versions.py`, and *nothing else moved* is a property a
release is checked against. A live write makes that property untestable and the
index unreproducible — drift caused by whoever happened to browse. The project
has met this exact shape before: three rulings were edited into generated rule
files instead of into `rules/decisions.yaml`, and re-running the builder
reverted all three without a word.

A live cache is therefore its own index beside the release one, read after it
and never merged into it. It is disposable by design: dropping it costs the
1.3 seconds a deep request already takes, not a rebuild.

**The read half of S2 was already built** and the entry had not caught up.
`murfulu/search/attested.py` asks `word_types` in one batched query and fills
the same `Index` class the batch job fills, so the two cannot drift about what
counts as attested.

**A form that also reads as an inflection ranks below one that does not.**
S8's second half, which the entry said no condition over the fields we hold
could fix. It is fixed without those fields: the inflection analyser built in
session 10 to *measure* the problem is now asked at request time. On رفتن at
two steps, **seven of the top twenty read as inflections before and none does
now** — رفتی moves from 12 to 57, رفتار from 13 to 10, روش from 16 to 13.

**Both the clear and the shared cases are demoted**, and that is the part worth
recording. 95.6% of inflection-shaped forms are spelled by a derivational rule
too, so demoting only the clear ones would leave رفتی above رفتار — the
complaint itself — untouched, because *-ی* is also N-095. The letters cannot
settle which reading is meant and the row says so, naming the rules. Marked and
ranked down, never dropped: a word the corpus wrote is evidence whatever it is
evidence of.

**A deep form keeps the score measured on its first step.** S15 asked whether
it should instead be scored on its own outer rule. **No.** A base's vector is
the average of corpus lines using the word, so an unwritten intermediate —
*yāni* — can never have one, and producing one is FRACSS's job and is
unvalidated on this material: re-measured on v10, **79.0% of attested pairs
have a bound stem as their base**, up from 76.8%. It is also no longer needed.
The realisation figure orders deep answers, which is the job typicality was
being asked to do and cannot — at three steps 12,999 forms share 22 typicality
values between them.

**The three semantic measures will be built, and not yet.** S6 asked whether it
is acceptable to build all three and let the expert feedback set choose. It is —
but that set (8.3) does not exist, and re-measured on v10 only **65 of 195
rules have any attested pair and 23 have 200 or more**, so a three-way
comparison today would be decided on a tenth of the pack. Parts 1 and 2 stand
as recommended: script-keyed public vectors, BGE-m3 (MIT).

**`rule_chain` is renamed `built_by`.** S19. It became the union of every path
in 2026-08-14 and the name went on saying chain. Nothing read it, so the rename
was free, and no alias is kept — an alias would preserve the trap. It takes
effect at the next corpus version.

**`explained` is renamed `rebuilt`, and nothing learns to judge meaning.** S21.
The flag means only that a chain of real rules reproduces the letters from a
dictionary entry, and it came back true for *Nāxodāgāhi* on ناخدا, a ship's
captain. Refusing that would need a ruling this project does not make in code,
so the name is corrected and the **base's own corpus evidence** is served
beside every account instead. It does part of the job and not all of it, which
is stated: *Hamzamāni*'s base has 1 document and ناخدا has 213.

**`/explain` accepts a Persian spelling, by looking it up.** S11. Every reading
is analysed, not the first — کنار is *Kanār*, *Kenār* or *Konār* and the
dictionary commits to none. Never transliterated: guessing the Behnevis without
diacritics measured 5.8% correct. A spelling the lexicon does not hold is still
refused, and the message now gives that as the reason. Measured on 20 derived
words a reader would plausibly paste, the lexicon holds 9 — this halves the
refusals and does not remove them.

**An unfinished search is not a refusal.** Found chasing S16's claim that
درافکندگی is the engine's largest gap. It is not a missing rule: the engine
stops at 20,000 forms per base, building forward from افکندن reaches 20,050 at
three steps, and the search never arrives. `/explain` now serves `settled`, and
measured over 120 random readings **5.8% of empty answers at three steps and
7.5% at four were unfinished searches rather than refusals**. مولانا remains a
settled refusal, which is what the whole check exists for.

**The coining prototype waits for L10.** S16. Both engineering reasons its
proposals failed are now gone — compounds reach a reader, and an unfinished
search says so — but the wall has not moved: five affixes still hand back one
identical meaning, so a model would choose between them on its own priors,
which is the exact failure the design exists to avoid. When it is built it must
call `/explain` on its own proposals and read `settled` as well as `rebuilt`.

**The project's own grammar terms are data.** S3. کارنام, برنام, کاربن دو and
the rest lived only in a design document, so every screen labelled its groups
اسم مصدر — the interface naming its own output in the vocabulary the project
exists to replace. They are authored in `rules/word_classes.yaml` and served
from `/rules`. Four terms and all twelve explanations are ours and are marked
unconfirmed; the vocative gets **no** coined term, because *Nedāyi* is itself
Arabic-derived and writing ندایی there would have hidden the gap. See L17.

## 2026-08-17 (session 15d)

**The licence is Apache-2.0.** The project lead's choice: anyone may use the
work with credit, and there is a patent grant. PLAN 8.4 closed after eight
sessions blocked.

**It covers what this project wrote and stops there**, and that boundary is the
substance of the decision rather than a footnote to it. `NOTICE` names the
three things it does not reach — Ganjoor's poetry, karbon's lexicon, the expert
feedback set — and says why for each, so that a reader who takes the code does
not take the assumption with it.

**The copyright holder is *The Murfulu Project*, not a person.** The repository
is going public and this project names no individuals anywhere. If a legal
entity is ever needed on paper, that is one line in two files.

**The feedback manifest names the licence only to exclude itself.** It claimed
none while 8.4 was open; the risk on closing 8.4 was that it would acquire one
by inheritance. Those records are judgements experts made about the language,
Apache is a licence for software, and they were not given to us to hand on. The
test that used to forbid any licence name now requires every line mentioning
one to also say *not*.

## 2026-08-17 (session 15c)

**How often a chain's rules make real words now outranks whether the chain
stands on written ground.** The project lead's call, reversing the order set
the same day. The reason is that grounding is wrong about a whole family:
بازگوینده is in the corpus and grounding marks it as standing on air, because
the step in between is the *infinitive* of a prefixed verb and the poets wrote
*they retold* rather than *to retell*. A stepping stone missing for that reason
says nothing about the destination. Grounding still ranks, one place lower,
where it is right more often than not.

**v10 is released**, and is 9.10's first corpus: 1,852,066 records against
v9's 1,612,406, and **24,697 attested against 21,134**. All five corpus report
figures unmoved, because the text has not changed. The rules that gained are
the prefixed verbs and nothing else came close.

**Ganjoor's terms are confirmed as unconfirmable, which settles how to treat
them.** Their FAQ answers *are these data copyright-free* with «لزوماً خیر!» —
not necessarily — and states that no legal review has been made and that free
access must not be read as a licence. So the corpus may not be republished on
the strength of somebody else's permission. The password in front of the
deployment is the requirement rather than a precaution, and the corpus report's
own "(confirm terms)" now reads as answered rather than pending.

**Rank, never filter — restated because it was nearly broken.** Two ways of
cutting a three-step answer down were proposed and both would have hidden
*hamandišande*, the word 9.10 exists to reach; the second also hides
بازگوینده, which the corpus contains. Nothing is removed from a built list. The
order decides what is read first, and that was already the rule.

**A deep answer is ranked by the route and then paged.** It used to be sorted
by the screen, which asked for every form — fine at 2,856 forms, impossible at
39 MB. Ranking moved to where the paging is; the screen's own sort stays and
carries the same criteria, and both say so.

**The new criterion is how often each rule on the chain produces a word the
corpus has**, summarised by the median of the chain. Not the weakest link: one
weak rule inside a strong chain is ordinary — *ham-* realises 0.04% and *-ande*
21.8% in the same word — and on the weakest link the good chain and the
nonsense one are within 2× where on the median they are 180× apart.

**An unmeasured rule counts as the median of the measured ones**, not as zero.
33 of 195 were never measured, and *not measured is never a low score* — the
same rule the corpus and the semantic centroid already follow. Chosen before it
was needed: on both verbs tested, sinking, neutralising or floating the
unmeasured moved nothing, because those chains are fully measured.

**It sits below grounding, and that is deliberate.** ~~Above it,
*hamandišande* ranks 189 of 17,717 rather than 676. Grounding is unreliable for
this family — it marks False even for بازگوینده, which the corpus has — so
there is a case for the swap, but grounding is a decision already taken and
written down. Reversing it is the project lead's, and it is recorded rather
than done.~~ **Superseded the same day** — the project lead made the swap, and
the entry at the top of this session records it. Left standing rather than
deleted because the reasoning is what he was answering.

**The semantic score is not being replaced.** It cannot speak about a coined
word by construction: a vector is the mean of corpus lines using the word, so a
word nobody wrote can never have one — the last step's base has a vector twice
in 17,679. The realisation figure covers the stretch the vectors cannot reach.
Wherever they can, they remain the better measure. See PLAN 9.14.

## 2026-08-17 (session 15)

**A prefixed verb is entered through its prefixed stems, and only a prefixed
one.** 9.10. A prefix is transparent, so the stems of *hamandišidan* are the
stems of *andišidan* with *ham-* in front — nothing is invented. A verb coined
by a *suffix* gets nothing: *tars* gives *tarsidan*, whose present stem is
written nowhere, and guessing one would be inventing a stem. Those stay dead
ends and the question goes to the linguist.

**It is a fix, not a corpus-scale decision, and the measurement is why.** Filed
as multiplying generation by thirteen. Measured on 40 real verbs at depths 2 and
3: **1.40**, so the derivations file goes to roughly 2.7 GB rather than 25. The
×13 was an estimate for giving every built verb its stems, which cannot be
implemented without the ruling above. **Nothing has been rebuilt** — that is
still the project lead's call, and the app builds the new words on request
today.

**The stem pair is passed from the lexicon side, not worked out in the
engine.** A present stem is irregular; nothing derives *andiš* from *andišid*.
The engine takes the pair when it is given one and loses only this when it is
not.

**Evidence attached to a question is regenerated, never re-described.** The five
questions whose measurement was a paragraph now carry the measurement. Where a
figure could not be reproduced — L7's "before" state is in no index — the file
says so and gives what *can* be checked, rather than quoting a number nobody can
re-run.

## 2026-08-16 (session 14)

**karbon's dictionary is «واژه‌نامهٔ کاربن» on every screen.** L11, settled by
the project lead: the thing is named after the library that holds it. It
replaces «فرهنگ», which ordinarily means *culture* and means *dictionary* only
in the compound فرهنگ لغت, and which said nothing about whose dictionary it
was — the point of the label, since it sits beside «پیکره» and «ساخته‌شده» and
its only job is to say where a word came from.

**Recorded against it: «کاربن» is already this project's word for a verb
stem** — کاربن یک، کاربن دو — so «واژه‌نامهٔ کاربن» can be read for a moment as
*the dictionary of stems*. It is the library's own name, and the project lead
was told before the change was made. Left for the linguist to raise or not.

**Only karbon's dictionary is named this way.** Where the text means a
dictionary in general — «فرهنگِ سرواژه‌ها», a headword dictionary, in the gap
list — the ordinary word stays. Renaming it too would have said karbon's
dictionary never lists grammar words, which is not the sentence.

**The name lives in `web/src/text/lexicon.ts`, not in the screens.** Ten
screens that each spell a name out cannot be renamed, only re-spelled ten
times, and the eleventh drifts. Same reason `persianCentury` is in
`numbers.ts`. The tests import the same constants, so a rename does not have to
be argued with the suite.

## 2026-08-16 (session 13)

**A question is asked once, in Persian.** The project lead's call on reading
the drafts. The English and Behnevis renderings are removed: everything a
question has to say is said in the Persian, and Behnevis survives only as a box
in the answer form, where it is his and not our translation. **Every term is
explained where it is used**, with an example — *bon* is "a piece of a verb that
new words are built from, as raftār is built from raft" — and none of the
project's own vocabulary appears without being defined.

**A question carries its evidence as files, not as a description of files.** A
question that names the grammar document is not answerable until that document
is in front of the reader. The bytes live in the row rather than as a path,
because a path is a promise about one machine and breaks silently at the moment
somebody is trying to answer.

**A layout test names what it measured.** `Expected <= 1, Received 43` is true
and unactionable, and it kept CI red for two days. Naming the widest rectangle
was worse than useless — in an RTL document that already overflows every rect
is shifted by the scroll offset, so it accused a bystander and a fix aimed
there changed nothing. What a layout failure has to report is **the element
holding more than it shows while not being a scroll container**.

**The layout suite runs at 320px as well as 375px.** 375 was not narrow enough
to catch a search box that would not shrink; 320 is the iPhone SE and the floor
of what a Persian interface has to hold, and it turns "wider fonts on some
other machine" into a failure anybody can reproduce.

**Run `make check-all` before pushing.** Two verifications by hand missed real
breakage in one session: `npx tsc --noEmit` passed where `tsc -b` failed, and
`ruff check` passed where `ruff format --check` had eight files.

## 2026-08-15 (session 12)

**A prefix may be added once per path, and the corpus said so rather than the
linguist.** OPEN_QUESTIONS L asked whether a prefix may stack on itself and the
project's rule is never to guess a linguistic decision. It was settled the way
question J was — by measurement. v9 builds **4,968 words whose derivation adds
one prefix twice, and not one of them is attested** in 25,497,189 tokens; the
14 apparent hits are spelling collisions (ننوشت is *na-navešt*, a single
negation on a stem starting with *n*). The guard keys on the **affix and not
the rule id**, because V-059 and V-060 are both *farāz-* and a rule-id guard
would let one follow the other and build the same wrong word under two ids.
**Suffixes are untouched** — *andišidegi* + *-i* is a real pattern, and that
half of question L stays open.

**A ruling about a rule lives in `rules/decisions.yaml`, never in the file the
builder writes.** Rebuilding the pack reverted three earlier decisions that had
been edited into the generated YAML: N-090 and N-099 came back active and
V-021's pattern lost its negation. `decisions.yaml` already did this for glides
and stem forms; it now covers verb and nominal rules, can correct a rule's
`kind`, `affix` and `input_types`, and `tests/test_rule_pack_build.py` fails if
the committed pack is ever not what the builder produces.

**A spelling that is two affixes is corrected per rule, not in the affix
table.** V-052 is *andar-*, the preposition, and its example *andarāmadan* puts
it in front. N-038 is *-andar*, the step-kin ending, and its example
*Mādarandar* puts it on the end. Both source rows write `-andar` and the source
distinguishes them only by tag — *(darun)* against *(nātani)*. Correcting the
affix table moved both, which is how the difference was found.

**V-063 to V-066 attach to a stem, not to the infinitive.** All four rows say
`Nābesudkārvāže` and are otherwise identical, and their own examples split two
and two between the present stem (*nasuz*, *nāšenās*) and the past
(*nadid*, *nāšāyest*) — which is also the only thing that explains why the
source carries a pair for each prefix. Read as the infinitive the engine built
*nāhamandišidan* and labelled it an adjective. Unconfirmed by the linguist and
dormant until the next corpus version, exactly as the `rule_chain` fixes were
before v9.

**A prefix rule that produces an infinitive from a past stem adds the
infinitive ending.** V-070 to V-076 built *vāgoft* and called it a
nābesudkārvāže. Stem rule S-01 states the converse — removing *-an* from any
infinitive leaves kārbon-e yek — and all seventeen examples those seven rules
carry end in *-an*. Worth seven of the pack's own examples.

**A failing example is not a fault until it is sorted.** `check_examples.py`
now runs each failing rule forward from its own base and reports why it failed,
because *75 do not rebuild* had made 75 linguistic questions look like 75
possible bugs. A spelling disagreement is claimed **only when the rule builds
the expected word bar its vowels** — a bare consonant skeleton matches *div* to
*Dāv*, which is a different word.

**The gap list holds back an inflection only where the pattern that found it
has been measured.** Every karbon headword is a word, so a headword the
analyser strips to another headword is a false positive; each pattern's error
rate is measured on the 43,225 of them and `--max-error` is the ceiling. A word
held back by a bad pattern is a word karbon never hears about, and nothing
downstream would notice — so the default is stated in the tool, the tool prints
what other ceilings would cost, and every dropped row is written out with its
reason.

**`/compound` pages like `/generate`, with the same three fields.** It took a
`limit` and no `offset`, so a word with more compounds than the limit had the
rest of its list unreachable by any request.

**Lookup matches every reading the dictionary records, not only the first.**
Approved by the project lead 2026-08-15, the day it was found. آبرو is *Ābrav*
**or** *Ābrov* and the dictionary commits to neither; question P had already
settled that *generation* builds from both, and lookup was never given the same
treatment — so **7,106 of 7,181 second readings could not be found at all** and
a caller typing a reading karbon itself records got a 404. **The risk was
measured before the change, not after**: of 8,218 second readings only **8**
collide with a different word's primary, and all eight are the same word spelled
two ways (آغوز/آغز, چقوک/چغوک). Case is still meaning: variants are stored
lower-case, so the column is matched against the lower-cased query and the
result filtered on the **cased** reading — *Kenār* finds کنار, *gofte* does not
find *Gofte*.

**The lower-casing is Python's, not SQLite's.** Found by testing the fix:
SQLite's `lower()` is ASCII only and leaves *Ā* alone, so `Ābrov` never matched
the stored `ābrov` and every reading beginning with a long vowel stayed
unreachable. The same fault in miniature, inside its own repair.

**The gap list sent upstream is restricted to words our own rules can build.**
The project lead's choice, 2026-08-15, over the alternative of writing a
function-word list. The reason it is better is that it needs nothing
maintained: و — "and" — is not built from anything, so it never qualifies, and
the ~100 function words B3 names drop out without anyone listing them.
**344,081 becomes 4,519**, short words fall from 5,681 to 99, and every row
carries the rules and affixes that would form it — so the ask is *گفتار occurs
4,813 times and is goft + -ār by rule V-010*, not *please add گفتار*. **The cost
is stated**: a borrowed word has no Persian derivation, so کتاب is absent from
this list as well as from the lexicon, and needs a separate shorter ask.

**Upstream work goes as issues, never as pull requests.** The project lead's
call, 2026-08-15, narrowing what UPSTREAM has always said about batches. Ten
are written out in `build/upstream/ISSUES-for-karbon.md` in non-technical
language, each with its own context, worked examples, the attachment it needs,
and how the number was measured — so the reader can act without this repository
or this conversation.

**The linguist answers in the app, and the app is the record.** The project
lead's decision, 2026-08-15, on both halves: a **separate** flow from expert
review, and the ruling given there **becomes the record** — which turns
`docs/FOR_THE_LINGUIST.md` into an export rather than the place answers are
written down.

**Separate flow, same two roles.** The *flow* is separate because the two hold
different things: a graded verdict is one opinion about one built word and
dozens are aggregated into evidence, while a ruling settles a question about the
grammar once and the code changes. **A third role was built for that on
2026-08-15 and taken out again on 2026-08-16**, before anything was committed.

The argument for it was real — an expert grades, the linguist settles, and with
one role any expert can overwrite a ruling. The argument against it won: **in
practice the expert is the linguist**, and a concept that names the same person
twice costs a role, a permission check, a migration and a paragraph of
explanation to buy a distinction nobody in the project needs. The project lead's
call. Settling a question is now an expert's right, like leaving a verdict and
proposing a rule change.

**And the karbon maintainer gets no role, deliberately.** They never sign in.
Feedback about the lexicon is already tagged `owner: karbon` on the way in and
leaves by `tools/export_feedback.py --owner karbon`, to be opened as an issue on
their own tracker. The asymmetry with the linguist is the point: karbon has a
repository and an issue tracker where an answer belongs beside the code it is
about, and the linguist has neither — his answers had nowhere to live but an
English Markdown file he does not read. That gap is what the app fills.

**Why the store is the record here and the YAML stays the record for
proposals.** They hold different things. A proposal is a change to something
that already exists and can be reviewed as a git diff; a ruling is new
information that exists nowhere until he gives it, exactly like the expert
feedback table. So `linguist_rulings` is append-only in the same way and for
the same reason — a later ruling that reverses an earlier one is a new row
saying so, and on Postgres a trigger refuses every UPDATE and DELETE.

**The document still exists, and is generated.** Two reasons, neither of them
habit: a question and its ruling belong in the git history beside the code they
justify, so a reader six months later finds the reason without a database; and
the repository is what gets reviewed, so a decision only a running service can
show is a decision nobody reviews. `tools/export_rulings.py` writes it.

**Seeding never invents the Persian.** The document is in English and he works
in Persian. Translating a question automatically on the way in would make our
English the original, which is the exact failure this change exists to fix — so
seeding carries the English across, marks every question that still needs its
Persian wording, and the export counts them at the top.

## 2026-08-14 (session 11)

**A rule the main pass cannot exercise gets its own pass, not a zero.** The
compounding rules reported `types_built: 0` for as long as they existed, with
a reason that has now been wrong three times: *generated on demand*, then *not
built*, then *nothing calls it yet* — true until `/compound` was written and
false from that morning. `tools/measure_compounding.py` measures them over a
stated pool and writes into the same file, so nothing in the app changed.
First figures: V-078 and V-079 build **28,896,536** with **26,361** attested;
V-044 is the most productive shape in the pack at **4.0%** and the smallest;
V-021 — *bud-o-nabud* — has **0** attested, which is a result rather than a
gap, because the poems write it as two words. **No band**: the bands are cut
from the affixation rates and a product is not on that scale. N-104 is refused
with its own number, 435,932,641 pairs.

**The lexicon snapshot is opened `immutable=1` where that promise is true.**
It is what the flag is for: no locking, no shared-memory index, and a
read-only mount is enough — which is the whole of S9. **The promise is checked
rather than assumed**, because `immutable=1` makes SQLite ignore the
write-ahead log completely and a snapshot with pending transactions would be
read as though they never happened. A non-empty `-wal` falls back to
`mode=ro`. What it costs, now stated rather than discovered: **the snapshot may
not be swapped under a running process.**

**The pack's own examples now assert something.** `test_golden_examples.py`
promised in its own docstring that when the engine landed, `expected` would
become what the engine must produce; the engine landed in session 2 and the
examples went on being checked for spelling alone. Measured against the real
snapshot: **88 of 163 rebuild by the rule that lists them**, 14 by another
rule, 61 not at all. The 88 are pinned and **may grow but never shrink**; the
other 75 are carried as a number rather than as a silence. **Asserting only
what passes is not a lowered bar** — a good part of the failures is a vowel
convention between the source grammar and karbon's phonemizer, and sorting
those is the linguist's work, not a code change.

**`rule_chain` is the set of rules that build a word, not its shortest
chain.** It named one derivation of however many — 342,511 of 1,704,021
records, 20.1%. Settled rather than asked because the field had **no reader at
all**, so nothing could break and a filter written against it later would have
been quietly 20% short. Its order is no longer a chain; `paths` carries the
ordered derivations and always did. Takes effect at the next corpus version.
What the name should be is still open.

**Compounding has a route, and it answers with the attested pairings and the
count of the rest.** `/compound`. Settled by the measurement rather than by
taste: دل builds **4,652** compounds and the corpus has **220**, so an answer
carrying all of them would be 95% noise. The whole list is one parameter away,
which is the standing rule — nothing is hidden, only ranked.

**A slot rule is a sum, and only a named pair reaches the two-sided rules.**
One side is the caller's word and the other is any verb stem, so the answer is
1,741 verbs rather than 43,225 headwords squared. The rules that take two free
nouns are offered only when the caller names the second word.

**Only an inflection reading sinks a compound. Being already in the dictionary
does not.** The first version sank both, on the session-9 rule that a count
the dictionary attributes elsewhere may not rank a form — **and that rule is
about homographs**, where the lexicon reads the spelling as a *different* word.
دلبر is not one: the dictionary holds it and it is دل + بر, the same word by
both routes, so it leads the list and is marked `already_a_word`, which is
exactly what somebody coining a word needs to know. دلم is the other case —
12,947 documents, دل plus a possessive, a different morphological object — and
it sits at 162 of 220 with the reason written on it. **Corrected against the
data, not decided in advance.**

**A missing corpus hit is an answer, not an absence.** `look_up` replies for
every spelling it is asked about and says `none` where it found nothing, so
filtering on "an object came back" marks everything attested — دل reported
5,223 of 5,223. The level is what says whether anyone wrote the word. Now
asserted by a test, because the wrong version looked entirely plausible.

**A built answer may be paged; a derivation may not be dropped.** `/generate`
takes `limit`, `offset` and `worded`, and the default answer fell from 3.65 MB
to 450 KB. `worded=false` removes each step's Persian label and explanation —
43% of the bytes, and they belong to the *rule*, fetchable once from `/rules`
— while every form still states which rules built it and from what. **Output
without a derivation stays a defect**, settled from the *sāzāyi* incident; the
wording is what was optional all along.

**A detail route may not serve less than the list route.** `/rules/{id}` now
carries the productivity, the semantic centre and the corpus version, and a
test asserts it is a superset of the list's row rather than naming the fields
— a field added to one cannot silently go missing from the other. An absent
measurement reads as *not measured*, which is how N-020 looked while it was
deliberately building nothing.

**A health check reads something, or it is not a check.** `/health` answered a
hardcoded `ok` and went on doing so while every build returned 500. It now
opens the lexicon, counts a row, pings the cluster, names whichever half is
down and answers 503. Same principle as the `web` healthcheck that reported
unhealthy through two hours of serving 200: **a signal that cannot be wrong is
not a signal.**

**A new version is compared with the one it replaces, by a tool, before it is
released.** ENGINEERING has said since v6 that five numbers must be checked,
and v6 was released without anyone checking them. A rule nobody can run is a
wish; `tools/compare_versions.py` is the rule. It prints the five report
figures side by side, then what the build pass produced — records, paths,
attested forms, and every rule whose output count moved — and it reproduces
the v6 century failure from its own fixtures, because a check that cannot
reproduce its motivating failure is not a check.

**And "nothing else moved" is measured record by record, never inferred from
totals.** `--attributable-to N-020 N-023` matches the two files by id and
compares each record's set of derivations. Four of its six lines must read
zero, and on v7 → v8 they did: 91,615 records gone with every path through an
infix rule, 20,887 that kept their other paths, **0** gone for another reason,
**0** that lost an unrelated path, **0** new. Totals could not have told the
difference between that and a rebuild that quietly dropped something else.

**Both batch tools can now build a version without serving it.** The
precompute released the `derivations` alias in the same breath as it wrote the
index, so nobody could look at a version first. That is the wrong default for
the job whose whole purpose may be to replace a version serving forms nobody
checked. `--no-release` on both, releasing all three aliases together as one
deliberate step — two screens quoting different corpus versions is a failure
this project has already had.

**An optional input that is silently absent gets a line of output saying so.**
Third instance of one shape: the century table in v6, the affix map in v6 and
v7, and `infix` in `SUPPORTED` with no branch to implement it. Each time the
build succeeded, the app started, and one feature was quietly dark —
`word_types-v6` and `word_types-v7` carry **0** corpus word types traced to a
rule against v4's 1,415 and v8's 1,435, so every `rule:` search answered
nothing for two released versions. `run_ingest.py` now says it out loud, as it
already did for the centuries.

**The cause was our own documentation, and the documentation is the fix.**
ENGINEERING listed the ingest before the precompute while the ingest consumes
the precompute's affix map, so whoever followed the written procedure had
nothing to pass. The whole v8 run is now written down in the order it must run,
with the verification step and the container rebuild in it. **A procedure that
produces a broken version when followed correctly is a bug in the procedure**,
not in whoever ran it.

**A rule's productivity is measured over the whole chain, so a wrong rule pays
its neighbours.** Twenty-eight rules besides N-020 and N-023 lost forms in v8,
and **N-033 fell from `high` to `middle`** — 401 attested → 342 — because part
of what it was credited with stood on an infix step the engine should never
have made. This is not damage from the rebuild; it is the correction. It also
means a fault in one rule cannot be reasoned about one rule at a time.

**`rule_chain` was left alone in v8, deliberately.** It carries the *first*
path only — **342,511 of 1,704,021 records, 20.1%** — so any count taken from
it understates a rule reached as an alternative route, which is why the index
reported 57,826 forms for N-023 where the file holds 57,856. Changing the
index's shape in the same build that removed the infix forms would have made
"nothing else moved" untestable. Recorded as S19 and left for a decision.

## 2026-08-13 (session 10)

**A word opens on the reading the dictionary has not flagged.** Readings sort
on `needs_review`, then on the lexicon's own `phonemic_confidence`, then on
the row order they arrived in. Settled after the project lead asked a third
time why the screen writes *Sarbalandi*: بلند's `Baland` is flagged at
confidence 0.4 and its `boland` is clean, they came out in row order, and the
flagged one is written first — while the same snapshot spells سربلند
`sarboland`. **It is an order and not a filter**: every reading is still
returned and still built from, and only which one opens changes. This is the
first place the project uses karbon's flag for anything but display, and it
uses it to *rank*, never to hide — the standing rule. Answers S13; which
reading is right is still the linguist's.

**A prefix drops the base's capital, because karbon drops it.** سربلند is
*Sarbaland*. It moved twice in one day and a measurement settled it: **0 of
karbon's 45,579 readings and 0 of its 20,263 compounds** carry a capital after
the first letter, and 8,116 rows carry its own `[v7:rule12-cap]` marker, so
capitalising the front alone is a rule it applies rather than an accident of
its phonemizer.

**The reason is compatibility, and it is a reason about people rather than
about orthography.** The linguist is behind karbon, so Murfulu spelling the
same kind of word differently would put two of his own outputs at odds.
Settled by the project lead on that ground. **Still unconfirmed**: a compound
is not a prefixed form, and the source's *Došnām* keeps its capital and is
still unexplained. L9 carries both.

**A rule the engine cannot apply correctly applies nothing.** `infix` was in
`SUPPORTED` with no branch for it, so N-020 and N-023 fell to the suffix case
and put their affix on the end: the source writes `-nā-` with a dash on both
sides and its example is *delnāčasb*, دل + نا + چسب, and the engine built
*časbnā*. **27,361 types each and 115,682 forms in the live index**, reported
at middle-band productivity as though measured. An infix sits between two
words, so these are compounding rules under another name and belong to PLAN
2.3. Removed from `SUPPORTED`, which is the same treatment slot and template
already have, and the same principle as everywhere else here: **a rule that
builds nothing is better than one that builds the wrong thing.**

**A dead end says which dead end it is.** `/explain` answered a casing mistake
with an empty account list — *budmān* nothing, *Budmān* a clean account — and
the two are indistinguishable from outside. Case is meaning in Behnevis so
they are different words and are never merged; the answer instead names the
casings that do rebuild, and only when none rebuilt as written. Same shape as
the Persian-script refusal that names the Behnevis form: **refusing is right,
refusing without help is half an answer.**

**Compounding is built, and it does not go into `/generate`.** The six slot
rules were the only compounding genuinely unimplemented; the ten templates
already worked and nothing called them. `fill_slot` makes *soxanguy*,
*tondrow* and *Čašmdāšt* as the grammar writes them. **Where the output goes
is a separate decision and the numbers settle it**: one noun makes **3,071**
compounds and the corpus has **0.5% to 3.3%** of them, so folding that into a
route that already answers in megabytes would bury it. It gets its own route,
returning the attested pairings with the unattested count beside them — the
same shape as a build group that opens at twenty and says what it folds.

**And the attested ones must be marked, not trusted.** سخن's commonest hits
are سخنم and سخنش — possessives, not compounds — because **میدن's present stem
is the single letter م**, and seven verbs have one-letter present stems. This
is S8 wearing a different hat, and the inflection analyser built earlier in
the same session is what reads them apart. Marked and ranked, never dropped.

**`make check` is read, not grepped.** It was failing at the format step for
two commits while the branch was reported green, because the grep matched
ruff's own "All checks passed!" and never saw the step after it — and pytest,
which never ran, was holding a test that asserted the Persian bug this session
had just fixed. A check whose failure can be mistaken for its success is worse
than no check.

**A figure is shown with its spread, or it is not a measurement.** The
semantic score is a cosine and on this corpus it never leaves the middle:
**583,572 scored forms between 0.554 and 0.914, the middle half between 0.800
and 0.852, median 0.828.** So «۸۴٪» read as a good mark out of a hundred and
was the median. Settled by the project lead after reading one off the screen
and asking what it meant. The band comes from a measured distribution
(`tools/measure_typicality_spread.py`, `MURFULU_TYPICALITY_PATH`) and is
**five slices, not three** — a tercile over a distribution this narrow says
nothing — cut on percentiles rather than on the range, because the range is
unevenly filled. Same remedy, and same reason, as the productivity bands: the
spread can only be worked out where the whole distribution is, which is a
batch job and never a page load. **Nothing measured leaves the figure alone**
rather than inventing a position for it.

**A score says which rule and which base it is about, unless that is the row's
own.** The semantic typicality is measured on the chain's **first** rule, and
**94.1% of scored forms are two steps deep**, so «همانندی پایه با پایه‌های
همیشگی *این دستور*» named the wrong rule on almost every row it appeared on —
یانیسار is N-098 then N-055 and was shown N-098's number. The figure was
always right and `semantic.rule_id` and `semantic.base` were always served;
the screen printed neither. Fixed by naming them, which is the same remedy as
putting the corpus version beside every count: **a number carries what it is a
number about.** Whether the model should score the outer rule instead is S15.

**A corpus version is checked against the previous one's report before it is
released, on five numbers.** documents, tokens, spellings, spellings linked,
and **documents without a century**. v6 was built without
`MURFULU_GANJOOR_CENTURIES`, which does not fail — the tool prints one line
and builds a corpus where every poem is undated — and **four of the five
numbers were identical to v4**. It was released before anyone compared them.
The check is cheap, the failure is silent, and the app looks right either way
except for one blank chart. In ENGINEERING with the v4 figures to compare
against.

**A karbon column is read because it is there, not because a screen asked for
it.** `definition_preview` — 96.1% of rows — now reaches the app. Two things
travel with it everywhere it is handled: it is a **preview**, cut at 200
characters with 12,072 of 43,816 stopping mid-word, so it is shown with an
ellipsis and labelled «از فرهنگ» rather than presented as our sentence; and
**no مصدر has one**, 0 of 1,752, so a verb — which is what the build screen
mostly starts from — still says nothing about what it means. Both are
asserted by tests rather than left to be met on a screen.

**The ezāfe and the indefinite -i stay retired.** Settled by the project lead
on the same footing: he expects the linguist to agree they are not word
formation, and would rather not have the question hold anything up. L8 keeps
the second half — what the pack should *call* a row that is syntax.

**S8's remaining half is not closable by spelling, and that is measured, not
argued.** Of the 7,047 attested built forms that read as an inflection,
**6,730 — 95.5% — are written with the same letters as a derivational rule in
the pack**. So no condition over spellings can separate them, and the question
is which patterns are safe rather than whether to have one. Nothing was built:
the measurement is the deliverable, and what a ranking should do with it is
the project lead's.

**A measuring instrument carries its own control.** The inflection analyser is
run over the lexicon's own headwords — every one a word by definition — and
the share it reads as an inflection anyway is its error rate: 7.5% overall,
0.0% for the ha-plurals and 20.2% for the Arabic `-ون`. **A per-pattern error
rate is what makes the per-pattern counts usable**, and without it the corpus
number would have been quoted as if all patterns were alike. Follows the rule
that a cut must come from the data: here the data supplies a null population —
known words — rather than a threshold.

**Every pronunciation the dictionary lists is shown, and none is chosen
between.** برنا is `barnā` and the same row says `bornā`; 16.0% of readings
carry a second one and no screen showed any of them. Which is right is the
linguist's, so both are printed and neither is ranked above the other — the
standing rule that nothing is hidden, applied to a field that was being
dropped one step from the screen rather than deliberately withheld.

**What karbon holds is audited against what we use, by a tool, on every
snapshot.** Settled after برنا turned out not to be a missing-data fault:
karbon had it, the reading carried it, the API sent it, and no screen drew it.
The failure was that nobody had ever listed the two side by side.
`tools/audit_lexicon_use.py` does that listing. **12 of 27 columns reach
nothing of ours**, and the reason to make it a tool rather than a document is
that a column added upstream is unused by default — the next snapshot has the
same problem unless something checks.

## 2026-08-13 (session 9)

**A built word is ranked on evidence about *itself*.** The order is: the
corpus has it → the corpus has the letters but reads them as another word →
the corpus does not have it → the corpus was never asked; then the document
count; then the ground under the chain; then how the match was linked; then
semantic typicality. Settled by the project lead after two wrong answers were
measured: ranking on the link level first put گویه, in 6 poems, above گفت, in
19,839; ranking on the count first put روی — which the lexicon reads *Rui* —
above رفتار and روش. **A count the dictionary attributes to another word no
longer ranks a form**, case folded so `Goft` and `goft` stay one word. The
number stays on screen with its caveat; only the ranking stops using it.
What this does **not** reach is recorded in S8: where the lexicon knows no
reading at all, nothing separates رفتی from گفتار.

**A character outside the Behnevis alphabet is repaired, not overridden.**
`murfulu/lexicon/behnevis.py` maps look-alikes back as readings are read. An
override records a value this project *believes differently* and is
unconfirmed until the linguist rules; nobody believes a Greek omicron. Only
look-alikes: تباهیدن's Arabic ه is left as the snapshot has it and flagged,
because what was meant is a guess. Reported upstream as A5 and goes away when
it lands there.

**A rule that stops applying must say why, in the pack.** `Rule` grew
`retired_reason` and the loader refuses a retirement without one — the
guarantee `Glide` has had since G-01. Ids are permanent and a retired rule is
still served, so the reason is the only thing separating a ruling from a rule
somebody switched off. **The reason is not shown to readers**: every one is
written in English and the interface may not invent Persian. See S14.

**A long list opens at twenty and says what it is holding.** Both the build
groups and the rules list. Nothing is hidden — the count of the folded rows is
on the control that opens them, and one press shows the lot. The property that
matters is that the page length is set by how many groups or families there
are rather than by how many rows were built, so it stops growing with the
answer.

**Glide rules are served in their own shape**, `kind: "glide"` with `left`,
`right`, `result` — not as affix rules with the affix fields null, which would
put blanks on screen where an affix goes. The pack total shown on screen is
therefore 212, which is what the pack has always held; 195 was the count with
the glides silently dropped.

**A prop-derived draft is synchronised in an effect, not during the render.**
React documents the render-time adjustment and it does not survive here: the
router navigates inside a transition, and an adjustment made during one can be
discarded when the transition replays. Measured — the browser test failed every
run on the render-time version. Applies to both search boxes.

## 2026-08-13 (session 8)

**The Persian side of a join is spelled as Persian spells it, unconfirmed.**
A base whose silent ه the Latin writes as *e* loses it before a گ: تازه + ی is
تازگی. Standard orthography, and the source grammar's own glide examples
(*Tāzegi*, *Mordegān*) already assume it, so this follows the working rule —
build it now, mark it unconfirmed, register it (FOR_THE_LINGUIST L7). **Silent
is decided by the Latin**, never by the letter, so شاه keeps its ه.
The neighbouring case — the ZWNJ inside a compound, item K — is deliberately
**not** built: it needs the Behnevis joining specification, and this one did
not.

**Superseded corpus versions are dropped once a new one is serving.** Settled
by the project lead. v1 and v2 were deleted after v3 went live — 926 MB.
`IndexAdmin.drop` stays deliberate and is still never part of a release, so
dropping is a decision somebody makes rather than something a pipeline does.
What it costs is worth stating once: `documents-v1` was the only way to re-run
the stopword comparison, so the *finding* (0 poems against 10,636) survives in
the docs and the *ability to re-measure it* does not.

**Persian text is analysed without a stopword list, in an analyser of our own.**
Lucene's stock `persian` analyzer removes رفت، گفت، شد، بود — a relevance
device, and here every word is evidence. Measured: a phrase query for رفت
returned 0 poems from a corpus writing it 17,499 times. The same analyser also
drops the character filter that splits a word at the zero-width non-joiner,
because `wordtypes` counts می‌رود as one word and the two must agree about
what a word is.

**A doubted claim is ranked last, never deleted.** The homograph pass measures
a claim's meaning against its rule and its base, and a cosine is evidence about
a claim rather than a ruling on it. Doubted sisters sink and stay visible;
doubted claims are held out of `word_types.rule_ids` — which is an assertion —
and recorded in the affix map's `contested` list, so the count is readable
either way. — follows the standing rule: nothing is hidden, only ranked.

**Where a measurement needs a cut, the cut comes from a null the data
supplies.** Both homograph checks are ranks rather than cosines, so the null is
uniform and the cut is where the claim density falls to it. The first attempt
used an absolute cosine and flagged 100% of claims; that failure is what
settled the method.

**A stored derivation may answer *not established*.** The grounding question
needs the forms between the base and the word, and a stored path keeps only the
base of its last step. Rather than store more (which is open question S1) or
answer wrongly, a path too deep to read comes back `None`. A stored `False`
would say the corpus was asked and answered no.

**Every corpus change is a new version, even when the counts do not move.**
v2 is the analyser; v3 is the cleaned affix map. The word counts are identical
across all three, and the indices are not, so the version is what the indices
say rather than what the corpus text says.

## 2026-08-12 (session 5)

**The derivation cache lives in Elasticsearch only.** ARCHITECTURE listed a
`derivations` table under Postgres and also said live results are cached in
the `derivations` index. Settled by its own rule of thumb: a cache is
rebuildable, so it is not authored data. No table was created.

**`expert_feedback` is append-only in the database.** A trigger refuses every
UPDATE and DELETE. It is the only human work here that no job can recreate,
and it doubles as the evaluation set, so the guarantee is enforced rather than
agreed.

**A linguistic verdict may only come from an expert, and is refused at the
store, not at the route.** The rule holds however the record arrives — API,
script or test. Task 6.3 still decides who the caller is.

**A graded verdict and the `linguistic` category imply each other.** One check
constraint in both directions, so a bug report cannot carry a verdict and a
linguistic judgement cannot go ungraded.

**The `rules` table mirrors the loaded rule, field for field.** The singular
`input_type` / `semantic_tag` / `example` in the architecture sketch predate
the rule pack and would have dropped data on the way in.

**Rule ids are never deleted by the loader.** An id in the database the pack
no longer mentions is reported and left alone. Ids are permanent; one that
disappeared is a fault, not a tidy-up.

**No credentials are stored yet.** `users` holds the role. Choosing an
authentication scheme belongs to task 6.3, not to the schema.

**Authentication is an API token, not a password.** The app is API-first and
local. A token is issued once, pasted in, and revoked when done with; nothing
holds a password, resets one or expires a session. A login screen can later
sit on top of the same accounts.

**Only the SHA-256 of a token is stored, with no stretcher.** A token is 256
bits of operating-system randomness — not guessable, not reused anywhere — so
stretching would cost without adding safety. The reasoning is written beside
the code because it stops holding the moment a human-chosen secret is stored.

**A token is revoked, never deleted; an account is disabled, never deleted.**
Feedback is append-only and names its author, so a credential or an account
that vanished would leave records pointing at nothing.

**The author of a feedback record comes from the token, never from the
request body.** The body cannot choose an author, so it cannot choose the
wrong one.

**A migration never imports a model.** Allowed values are written out as
literals, so a later model edit cannot silently rewrite what an old migration
did.

**The frontend is Vite + React + TypeScript in strict mode**, with Vitest and
Testing Library. Strict, because the Python side is `mypy --strict` and one
half of a project checking less than the other is where the bugs collect.

**Plain CSS with custom properties, no framework.** The tokens *are* the design
system, and a test fails if a stylesheet names a token nobody defined or writes
a colour that is not one. A framework would put the design decisions somewhere
nobody on this project can read.

**Fonts are self-hosted from npm, never a CDN.** The app is private and local;
a font CDN would leak every visit and break with no network.

**Logical properties only — no `left` or `right` in any stylesheet**, enforced
by a test. A right-to-left layout built by mirroring a left-to-right one breaks
the first time a component is nested inside another.

**No hamburger menu.** Six items fit in a scrolling row at 375 px. Hiding the
navigation would make an app that has to teach its own vocabulary harder to
learn.

**The app calls `/api` on its own origin, and never names a host.** The dev
server proxies it; nginx proxies it in the container. Where the API lives is
deployment, not code.

**A test may not delete what it did not create, and must put back any alias
it moves.** Running the suite on a machine with a live cluster destroyed an
ingested corpus. Fixture cleanup is now scoped by a prefix the tests own, and
aliases are saved and restored.

**Facets are aggregations over the whole result set, never counts of the
returned page.** A page count changes with the page size and looks exactly like
a real figure.

**A facet narrows the query in the box rather than filtering behind it.** One
way to express a search, and the syntax is learned by using the interface.

**Query syntax is shown left to right, as it must be typed.** `dir="auto"`
puts the asterisk on opposite sides for `*nā` and `*نا`, and one of them would
be copied wrongly.

**Layout is tested in a real browser, not in jsdom.** jsdom has no layout
engine, so a component test cannot see a row overflowing a phone screen or a
touch target that came out 31 px tall — and those are the failures a reader on
a phone hits first. Playwright runs every screen at 375 px and at desktop
width. It found two bugs on its first run.

**The `web` container is built in Node and served by nginx.** The running image
carries no build tools and no source, and nginx supplies the two things a
single-page app needs: a fallback to `index.html` for deep links, and the API
proxy.

## 2026-08-11 (session 4)

**Only a confirmed reading may claim that a rule formed a corpus word.** An
attested spelling the lexicon has no entry for is kept as a *proposal* and
never written into the index. Measured: claiming those too attached the
Persian suffix *-nā* to مولانا، نخلنا and eighty more Arabic phrases ending in
the possessive نا. The index asserts; the proposal list asks.

**The affix pass writes a new corpus version, never the live index.** It runs
after the precompute, hands its result to the ingest as a file, and the alias
moves once when the version is whole.

**The precompute merges across the whole lexicon, in memory.** The stored id is
the Latin form plus the output class, so a form two lexicon entries reach is
one document with two derivations. Streaming the write and letting
Elasticsearch key on that id would have silently kept only the last —
439,078 of 1.7 million words are built more than one way. The cost is 4.2 GB
of memory for one run, which is acceptable for a batch job and is measured.

**The merge is keyed on the whole path, not the rule chain.** 95,021 forms are
reached by the same rule from two different entries. A chain-only key dropped
the second while the record still named a single source.

**Two Persian spellings under one Behnevis reading both stay on the record.**
10,270 words are affected. Which one the app shows is a linguistic question
(OPEN_QUESTIONS Q2) and it is not settled by choosing a dedup key.

**A rule that never fired has no productivity, not a productivity of zero.**
29 rules cannot be exercised by this pass — stem rules are a different
operation, compounding is generated on demand, and four rules need word
classes the pool has none of. Each carries its reason. A rule that *did* fire
and has no attested output is measured at zero, which is a result.

**The realisation rate is the primary productivity measure; Baayen's P is
stored beside it.** Measured median P is 0.0069, too small to rank anything,
because it divides hapaxes by tokens and a rule's attested output is dominated
by a few very frequent words. The realisation rate — attested built forms over
all built forms, Monakhov's simulate-and-check measure — is what this pipeline
was shaped for. P is kept because the literature expects it.

**A form identical to its own input is counted as an echo, not as evidence.**
Five rules score near the top of the ranking because their output is the same
string as their base — three zero-affix rules and *-an*, which rebuilds the
infinitive the run started from. Any later scoring must exclude them.

**Sister forms are ordered by evidence, not frequency.** A confirmed reading
outranks a bare spelling, and document count outranks occurrence count.
*Goftār* at 4,813 occurrences sits below *Kaftār* at 75, because the lexicon
confirms how *Kaftār* is read and has no entry for *Goftār*.

**`/search` searches `word_types` and takes no index parameter.** Every field
the query language names is a `word_types` field, so offering another index
would let a query that can never match look like one that found nothing.

**Nothing invents a store to make a route exist.** `/feedback` is append-only
in Postgres by design; there is no Postgres layer, so the route is absent and
the missing layer is a plan task.

## 2026-08-11 (session 3)

**There is no `D` family. All 81 verb-table rows are V-001 … V-081.** The
planned denominal-verb family never existed in any source. The concept document
names exactly two rules that make a verb from a noun — `-idan` and `-āndan` —
and those are verb rows 3 and 4, now V-003 and V-004 with a
`makes_verb_from_nominal` flag. Rows 1 and 2 make a verb from a verb stem, so
grouping all four together would have mixed two operations. Same principle the
family table already applies to compounding templates: a rule belongs to the
family of the table it comes from.

**`S-01` … `S-09` mirror the stem document's own rule numbers**, and its
sub-rules 4-1 and 4-2 are parts of S-04 rather than rules of their own. The
document says stem 2 divides into "eight groups", which is rules 2–9.

**The rule pack is generated, not hand-written.** `tools/build_rule_pack.py`
rebuilds the YAML from the raw transcriptions plus two authored tables. Hand
edits would drift from the source and could not be re-checked; this way the
transcription and the judgement calls are separate files, and the judgement
calls are the small ones a linguist can read.

**`label_fa` and `explanation_fa` are composed from the grammar's Persian type
names, not authored per rule.** 212 hand-written Persian sentences would be
212 chances to introduce an error, and the composition reproduces the wording
already in RULE_PACK.md. The *gloss templates* on the semantic tags stay
hand-authored, because those state meaning rather than structure.

**A V or N rule id carries the source document's own row number.** V-010 is
verb row 10. The alternative — sequential ids independent of the document —
was rejected because the three worked examples in RULE_PACK.md already assume
the correspondence, and because it lets the linguist be shown his own row
number when reviewing.

**Rows the document left unnumbered are appended, not inserted.** V-082 and
N-105 sit at the end of their family even though they belong beside rows 8 and
84 in the document. Follows directly from the append-never-insert rule. Their
document position is kept in a `follows_row` field so nothing is lost.

**An id for a blank source row is reserved, never reused.** Verb row 77 is
empty, so V-077 exists in the register with a reason and no rule. Cheaper than
a renumbering later.

**The lexicon snapshot id is the file name plus a hash of its contents**, not
its modification time. Copying the same snapshot to another machine must give
the same id, or figures computed on one machine cannot be compared with figures
computed on another.

**The shared corpus-adapter test lives in the package, not in `tests/`.** A new
adapter proves itself by calling `check_adapter`, so the second corpus meets
the same bar as the first without anyone having to remember what it was.

**An adapter must be repeatable.** Two passes must yield the same documents in
the same order. Ingest is re-run on every corpus rebuild, and an adapter that
reorders makes two corpus versions incomparable.

**Unmapped is a stated position, not a missing value.** Asking for the word
classes of a category we deliberately did not map raises, rather than returning
an empty result. Otherwise "we decided not to" and "there happen to be none"
look identical at the call site.

**`is_compound` is carried on the category mapping, not modelled as a word
class.** Whether an already-compound entry may feed the compounding rules is a
separate open question; keeping the flag lets that be decided later without
redoing the mapping.

## 2026-08-11

**Murfulu works on the Latin (Behnevis) level, not the Arabic-script level.**
The word-formation rules key on final vowels and consonants and insert glides
between vowels. Arabic script does not write short vowels, so the rules cannot
be applied reliably from it. karbon converts to Latin first.

**Latin convention: the later one** — `š ž č j ˈ`, from
`قواعد_مصدر_و_لاتین‌نویسی` (14 May 2026), not the earlier `c dj v` set in
`درآمد_پروژه`. Reason: it matches the linguistics-site standard so data can be
matched against outside sources, and karbon already implements it.

**Generation is Murfulu's job; karbon stays as it is.** karbon covers Persian →
Latin, the lexicon, and stem extraction, and is under active review with the linguist.
We do not fork it or change its rules.

**The audience is writers, translators and thinkers — not everyday speakers.**
A generated word does not have to catch on. It has to be correctly formed and
precisely defined. This is stated across the concept documents and settles most
"but would anyone say that?" arguments.

**Every generated word must carry its derivation.** From the *sāzāyi* incident:
the system must be able to state which rule produced a form and from which
stem. Output without a derivation path is a defect, not a stylistic choice.

## 2026-08-11 (architecture)

**Frontend is a React SPA** in its own container; the backend is API-only.

**karbon is imported as a library** (`karbon-nlp`), not called over HTTP.
Murfulu pins a karbon version and mounts the lexicon file locally.

**Rule pack is YAML in git, loaded into Postgres.** YAML is the source of
truth — reviewable and diffable. Postgres is the query layer.

**Postgres for authored data**, Elasticsearch for anything rebuildable by a
batch job.

**Blocking is not a scoring penalty.** An existing word covering the same
meaning is shown as related information only. Filling gaps convention left is
the point of the project.

**Corpus-agnostic from day one.** Ganjoor is source #1, not the design target.
Books and prose follow, so nothing may assume poetry.

## 2026-08-11 (scope)

**Compounding is in scope, limited to documented combinations.** Only the
patterns the source grammar license, not free compounding of arbitrary words. The
set grows as rules are added.

**Search by semantic tag is a first-class feature**, not a later addition. It
answers the complaint that started the project: a writer cannot find out what
an affix means without opening a grammar book.

**Rule discovery is a planned track, not v1.** It reuses the embeddings built
for semantic scoring rather than separate infrastructure. See RULE_DISCOVERY.md.

**Rule ownership splits between karbon and murfulu.** Stem rules, exceptions
and phonemics are karbon's and change by pull request; derivational rules,
glides, semantic tags and compounding are ours. See OWNERSHIP.md — the
long-term split still needs agreeing with the karbon maintainer.

## 2026-08-11 (team answers)

**The rules live in both repos, kept in sync.** One master (murfulu YAML), one
mirror (karbon, updated by pull request). Not two editable copies.

**Murfulu is the public product. karbon is a library it uses.** So the linguist's
public-facing work happens here; karbon's workshop stays an internal tool for
the lexicon.

**Licence: murfulu's licence matters more than karbon's.** The Dehkhoda / CC0
question is parked for now.

## 2026-08-11 (generation behaviour)

**Depth is not a quality limit.** A three-step form is not worse for being
three steps. Generating new words is the point of the project, so the chain is
not cut short to be safe. Generation runs until no rule matches. — project lead,
correcting an earlier draft that capped depth at 2.

**Two mechanical limits remain:** a hard stop at 5 steps with cycle detection
(several rules return the type they consume, so chains can run forever), and a
storage limit — steps 1–2 are precomputed, deeper is generated on demand.

**Depth does not lower the score.** Each step carries its own rule strength and
they multiply, so a chain containing a weak rule fades by itself. No separate
depth penalty.

**Live results are cached** in the `derivations` index, tagged with the corpus
version. The first request pays; later ones are lookups. The cache grows into
the precompute.

**One row per word.** Grouping key is `form_latin` + `output_type` — not the
Persian spelling, not case-folded. Alternative derivation paths are kept and
shown nested, never discarded: two paths for one form often means two senses.

**Numbers are shown in Persian digits (۱۲۳).**

**All seven screens are built, not a subset.**

## 2026-08-11 (quality bar)

**The frontend must be genuinely good, not functional-only.** Mobile first,
responsive, minimal in the Apple sense — space over lines, one accent colour,
typography for hierarchy, progressive disclosure. The app has to teach its own
vocabulary, because nobody knows what *kārnām* means. WCAG 2.1 AA.

**Standard engineering practice throughout.** Dockerised, modular, tested,
documented. **No file over 400 lines** — karbon's 1,257-line phonemizer with six
near-duplicate versions is the specific failure we are avoiding. See
ENGINEERING.md.

**The rule pack is the test suite.** Every rule in the source grammar carries an
example, so each becomes a golden test automatically — roughly 200 for free,
growing as rules are added.

## 2026-08-11 (numbering and senses)

**The project defines its own rule numbering**, and everything refers to it:
`S-01`, `V-010`, `N-072`, `D-003`, `G-16`. The source document numbers rows per
table, so "rule 10" is ambiguous; karbon has a third unrelated scheme. One
canonical id ends the confusion.

Ids are **permanent, appended never inserted, and never reused**. Retired rules
keep their id with `active: false` so stored derivations and expert feedback
still resolve. Display order is a separate `sort_key`.

**The Rules screen is the canonical published reference** — all rules in
Persian, with `/rules/{id}` as a stable address the linguist can link to.

**Repeated dictionary senses are kept.** A word listed four times under the
same reading becomes one record, with `source_entry_ids` and `sense_count`
preserved, so the app can show "the dictionary lists this in 4 senses". Cheap
now, unrecoverable later. — project lead

## 2026-12-05 (later still) — a second word on the compound screen, and a two-sided rule named by its sides

Closes OPEN_QUESTIONS S61. Under the project lead's word for L28 («آره، پیاده
کن و ببر»), relayed the same day: a rule no reader can reach was not taken live.

- **The second word goes on «واژه‌های ترکیبی», not on «ساخت واژه».** The
  compound route already builds a named pair (`partner`); the build screen's
  `/generate` derives from one word and must stay as fast as it is (خانه about
  4 s, دل about 21 s). The box is optional; without it the screen asks exactly
  what it asked before.
- **A named pair is one request for every row.** It makes a handful of rows,
  so nothing is cut and nothing is ranked away; rule 226 runs only for the two
  nouns named, never over the dictionary.
- **The sentence above a list names the pair the answer was made for**, read
  from the answer, not from the address; and both boxes follow the address
  together. Both from the review of the same day.
- **A template's explanation names each side in order**, joined with «و», with
  a comma before what comes out: «از پیوندِ نام و نام، نام ساخته می‌شود». The
  classes alone, kept once each, lost a side whenever both were the same.

## 2026-12-05 (last) — a rule with several meanings: the one that fits the base, or all as alternatives

The project lead's word in HQ, answering how a rule with several meanings
shows them (OPEN_QUESTIONS S62, now closed): «هر دو راه با هم», both ways
together.

- **Where the senses differ by the kind of base, each sentence names the
  kinds it is for, and only the fitting one is shown.** The kinds are word
  classes (`base_kinds` in `rules/meaning_sentences_fa.yaml`, a column of the
  sentence since migration 0013), and the base is what the last step was
  applied to (`Step.base_class`). So far one rule: rule 8, kam- (N-106),
  «… {پایه} کم دارد» for nām and kārnām, «… کم {می‌کند}» for a present stem.
  The kinds are ours, shown on «معناها» under the sentence, sent back with a
  decision and refused (409) if they changed since the card was read; once he
  has decided, they stay as he saw them.
- **Where the program cannot tell, every accepted sentence is shown, under
  «یکی از این معناها»** on the build screen: -gāh is a place in دانشگاه and a
  time in سحرگاه, and nothing in a new word says which.
- **A step that does not record its base hides nothing.** Compounds and the
  analysis screen build steps without it; neither shows meaning sentences
  today, and if one ever does, an unrecorded base keeps every sentence.
- Nothing on «معناها» is hidden: the choice changes only what a reader sees
  on the build screen, and only once he has accepted sentences.

## 2026-12-11 (later) — old joined spellings are read as two words, and a shadda asks for the letter twice

From the Daneshnameh comparison (FINDINGS of the same day); unconfirmed, our
rules, not asked.

- **«به» joined to the next word and «است» joined to the word before are
  split** (`murfulu/behnevis/joined.py`): بفعل is *be Feˈl*, آنست *ān ast*,
  بآن *beān* (rule 12 joins «به» to a pronoun). Only where the bank does not
  hold the word whole and the corpus writes the rest alone at least five
  times as often as the joined spelling (and 25 times, where the rest is no
  word the bank knows). Never a word the bank holds, which is either another
  word (بهار) or a *be-* word the book writes as one (*bezudi*, *benām*); never
  a verb form with *be-*, a participle after it, the Arabic article, «د» and
  a pronoun (*bedin*), a bank word and ی or ها, or a frequent bank word and a
  pronoun (برایت). **Why the corpus:** it is the only evidence that the rest
  is a word on its own, and it is the model's own (`behnevis-counts-<version>.json`
  beside the model, sent by `deploy/server.sh data`); without it nothing is
  split. **Why not the bank's *be-* words:** the book writes them as one, and
  which a text means is the linguist's question (FOR_THE_LINGUIST L71).
- **The split stays undoable:** the word's own reading is the last
  alternative on the reading screen, and the split's confidence is the
  rest's, at most the cap a rule of thumb gets (0.85).
- **A letter the text marks with a shadda is read doubled**
  (`harakat.doubled`, `harakat.double`, `Transcriber._doubled`): among the
  bank's readings the one with the letter twice is chosen (حدّ *Hadd*), and a
  guessed reading is mended (*amā* → *ammā*), only where the doubled letter
  stands after a vowel and before one or at the end. The readings the shadda
  rules out are dropped from the candidates, and a person's decision gives
  way to it as it does to a vowel sign. **Why:** «نسخه ۲»
  writes every doubled consonant twice (*ammā*, *Xatt*, *Ezzat*). `fits` and
  `against`, which grey readings on the reading screen, still read a shadda
  only as allowing a doubled letter (the decision of 2026-11-14 stands for
  them).
- **«این» or «آن» after a preposition stays apart before a numeral or a
  word of no known class** (`writing._joins`, `knowing()["classless"]`): «از
  این علم» is *az in Elm*, not *azin*. A word the bank lacks is mostly a noun;
  the note stays open, since «از آن» before such a word is sometimes the
  pronoun (two places in the Golestan preface).

## 2026-12-12 — the Daneshnameh differences that are ours, steps 1 and 2

- **A bank reading the marked corpus rejects may give way to the verb, in
  prose, by place** (`verbs.settle`, `Transcriber.rejected`): rejected means
  five or more marked places and at most a tenth of them fitting a bank
  reading. The verb is taken at a clause end, before a comma, and before «و»
  followed by a word that opens a clause; never after a determiner or a
  preposition, never as a be- form or a bare stem after na-, never where the
  corpus does not write the verb with mi-, never against the word's own
  vowel sign or shadda. **Why:** شود, رود and افتد are verbs in running text
  and the bank holds only a noun; the marks are the corpus's own evidence,
  and each of the four tests answered a word that went wrong without it
  (FINDINGS 2026-12-12). **Why not a word list:** the same test finds the 18
  such spellings the bank has, and will find the next.
- **«و» followed by a noun is no clause end** for that rule, which keeps
  «دود و خاکستر» a noun list and costs some verbs before «و» and a noun
  («گذشته بود و …»). A wrong verb reads worse than a missing one.
- **A guess for a word the bank lacks keeps to shapes the bank attests**
  (`shapes.py`, `Transcriber._guess`; `use_shapes`), three occurrences being
  enough; two-consonant endings are not judged, and a double after a vowel
  counts once where the text writes a shadda. The word's own signs come
  first: a guess they allow is not swapped for one they rule out. **Why:**
  measured on held-out bank words (+2.5 to +3.2 points on three splits);
  every limit is there because the measure or a review showed a word it
  saved.
- **A word the bank lacks takes the stems' verb anywhere in prose,** where
  the corpus writes its mi- form, but never as a pronoun with the copula.

## 2026-12-12 — the unmarked ezafe from the sentence (step 3)

- **The unmarked ezafe is also written where the sentence shows a head**
  (`ezafe.Sentence`, lists in `rules/behnevis_writing.yaml` under
  `ezafe_sentence`; prose only): a word the bank lacks before a personal
  pronoun, a noun before «این»/«آن» and a noun, and a noun before a noun
  after a simple preposition. **Why:** the bank's classes cannot show these
  heads, and they are the commonest unmarked ezafe of classical prose;
  measured +4 on the comparison, 6 fewer missing ezafes there, no change in
  the gold check, about one wrong é in twenty-five in the Golestan preface and 16
  classical documents (FINDINGS 2026-12-12). Unconfirmed.
- **Two nouns with no preposition before them stay without it,** since they
  may be subject and object (*Mardomān Zabān bar Bu Sahl derāz kardand*).
  Asked as L72, with that as our proposal. **Why:** a wrong é in a correct
  line is worse than a missing one (2026-12-03).
- **«تا» is no preposition for this rule; *man* and *mā* are no pronoun
  for it.** «تا» is as often «so that»; من and ما are *min* and *mā* in
  Arabic quotations, which the article test does not always catch.
- **The lists are closed classes, not fixes for words:** prepositions,
  pronouns, demonstratives, the copula's forms, quantifiers with «اما» and
  «چرا», a name's *Bu*/*ebn* and the epithets after God's name. Dropped
  after measuring: the reflexive as a second word, and an infinitive before
  a noun.


## 2026-12-12 — the rest of the Daneshnameh differences that are ours (step 4)

- **Rule 7's verbal noun is built for prose** (`writing._verbal_nouns`,
  `verbal_noun` in `rules/behnevis_writing.yaml`): a light verb's long
  infinitive with a content word straight before it is one word with a
  capital (*Joftbudan*, *Andišekardan*), never after a modal form up to three
  words back or after a preposition. **Why:** the book's rule, and the 18
  differences are lists of such nouns; measured +10 on the comparison, no
  change in the gold check, every change in the Golestan preface and the 16
  documents read right (FINDINGS 2026-12-12). The preposition guard and
  «و» ending a modal's reach stay although the code review showed cases
  each gets wrong (*az Komak kardan*, *natavān … va Āzādkardan*): removing
  them cost 5 and 3 on the comparison. **Why light verbs only:** with
  a heavy verb the word before is an object (*Ketāb xāndan*), not part of a
  compound verb. Verse keeps its infinitives as written. Unconfirmed.
- **A word the bank lacks gets a noun's capital where its place shows a
  noun** (`writing._guessed_nouns`, rule 3b, `guessed_noun` in the rules
  file): straight after a simple preposition or «این، آن، هر، هیچ، یک، چند»,
  or straight before «را»; not before a copula, finite verb or participle,
  never a comparative or an ordinal before its noun. **Why:** 78 of the 93
  capital differences were such words; measured +13 on the comparison, +16
  on the gold check (302 / 302; 594 → 611 with metre labels), no gold line
  worse, and samples of the
  document changes read right 59 of 60 and 62 of 64. **Why not wider:**
  every guessed word broke five gold lines and capitalised adjectives;
  coordination across «و» capitalised Arabic formulas (FINDINGS 2026-12-12).
  A stopgap for the bank's missing words (UPSTREAM); unconfirmed.
- **The doubled consonants and the joined «به» are not built here.** The
  four doubled-consonant differences are bank data (issue A and B of the
  karbon draft); the «به» rest is L71's, and the four spellings that looked
  like misses each fail the split for a reason the split should keep.
- **«از آن» before a word the bank lacks stays apart.** The one general
  signal tried (the word before a finite verb is a predicate) fixed two
  places and broke one of the same shape; a wrong join reads worse than an
  open note.


## 2026-12-13 — word formation leaves Arabic words alone

The linguist's ruling of 2026-12-12: murfulu has two parts; Behnevis handles
Arabic loanwords, word formation does not deal with Arabic words at all
(FINDINGS 2026-12-13).

- **One gate, one file.** `murfulu.lexicon.bank` (`exclusion`,
  `is_excluded`, `word_classes_of`) now keeps out a reading the data marks
  Arabic, besides the linguist's وام‌واژه group; the marks are in
  `rules/arabic_words.yaml`, read by `murfulu.lexicon.arabic`. Every
  word-formation path already went through that gate (building, compounding,
  taking apart, the corpus build's derivations), so nothing else had to learn
  about Arabic. **Why:** the task asked for one general place, and a second
  check elsewhere would drift from it. Behnevis reads a reading's groups
  directly and never asks the gate: the gold check and the comparison are
  unchanged to the byte.
- **Only what the data marks: the letters ث ح ص ض ط ظ ع and Dehkhoda's «از
  ع» at the head of the definition.** **Why:** the bank has no origin field,
  and a hand-made word list was ruled out from the start. Both marks were read word by
  word: the letters 46 of 60 Arabic or mixed, 3 not Arabic; the tag 21 of
  21. **One mark the other way, also Dehkhoda's**: a definition saying the
  word is Old Persian lifts the letters' mark (ثور واهر, گاث, پرثنگا: ث for
  θ), 5 readings, all Old Persian; found by the code review. **Not used**,
  because each was wrong more often than right: karbon's own
  segmentation test (48% on 25), Arabic word patterns (about 25%), the
  hamza and ة (13 of 30), and «معرب» at the head (گزیت is Aramaic).
- **A mixed word (a Persian and an Arabic part) is out when a mark catches
  it** (حق‌دار, خوش‌قریحگی, حکیمانه). **Why:** the conservative reading of
  "not at all", and the linguist's own وام‌واژه group does the same (26 of 40
  sampled are mixed). Ours, unconfirmed; asked as L73.
- **An Arabic word no mark catches stays in** (سفره, ملت‌پروری; about nine in
  ten of the Arabic or mixed words in word formation). **Why:** no guess from
  the word's shape; the request for Dehkhoda's tag as a field is UPSTREAM
  A23, the line itself L73.
- **The routes say why.** `/generate`, `/compound` and `/bank` carry
  `left_alone` (`"arabic"` or `"loanword"`); `/explain` declines a word
  whose every reading is out and names it in `left_alone`, rather than
  rebuilding it from another word that shares its letters (عقلانه from
  اغلان). A Latin form is declined only when every bank reading of it is
  out: the letters alone do not say which word was meant. The build screen
  says the word is Arabic instead of "no rule fits it"; the take-apart and
  compound screens say it too. **Why:** an empty answer read as a gap in the
  rules.
- **The take-apart box and the compound partner box suggest only words word
  formation may take** (`/suggest/words?formation=true`). The build box keeps
  `builds=true`, which asks more (the word must feed a rule).
- **The meaning sentences' examples are not changed.** 24 of 884 are
  marked, 12 of them the linguist's own table examples: some on an Arabic
  base (برق‌آسا, سحرگاه, عروسک), which is evidence for L73, others Persian
  words karbon files as loanwords (خداپرست, دیریاب; UPSTREAM A23). Neither
  is ours to replace.
- **The corpus build's derivations and word-types indexes** change only at
  the next corpus build, which goes through the same gate; no live screen
  reads the derivations index.

## 2026-12-13 (later) — short, frequent words read by their sentence, before the counts

The project lead's decision of 2026-12-13: where a short, frequent word has
several readings and the counts pick the classical one in modern prose, a
fixed rule over the sentence decides; more modern vowel-marked texts are
not added (FINDINGS 2026-12-13 *later*).

- **One file of rules, asked in one place.** `rules/sentence_readings.yaml`,
  read by `murfulu.behnevis.sentence`; `Transcriber._read` asks it after the
  word's own signs have narrowed the readings and before the counts choose.
  **Why:** the task asked for one place the reading model asks before its
  counts, and the signs are the text's own evidence, stronger than any rule.
- **The order: a person's decision, the word's signs, a sentence rule, the
  counts.** A decision (`decided.py`) stands over a rule; a rule may pick
  only a reading the signs leave open, and none speaks where the signs fit
  no reading. In verse the metre still weighs the rule's reading like any
  other (`serve._weighed`). **Why:** a rule is a general guess about the
  sentence, and each of these knows more about the one word.
- **Rules are general statements over the sentence, never a list of places.**
  A condition is a question mark, verse or prose, the word before (a
  preposition, a determiner, an ezafe mark, a named word such as «تا»), a
  verb or a copula after. **Why:** the task forbade a word list for the test
  sample, and a condition can be checked against the marked corpus, which no
  rule was written from (the agreement table in FINDINGS).
- **A rule's confidence is 0.8, not measured.** It sets the level the
  reading screen shows, the middle one, as for و's verse rule; the source
  is `sentence`, and the screen lists what the rule overruled with the
  counts' numbers. **Why:** the marked places favour the rare reading, so
  their agreement is a floor, not a probability.
- **Eleven function words with the marked corpus's reading** (برین *barin*,
  بدو *bedu*, بل *bal*, کو *ku*, زین *zin*, وین *vin*, زو *zu*, نیز *niz*,
  لیک *lik*, لیکن *liken*, اما *ammā*). **Why:** each is a function word the
  bank reads as a noun or not at all, or holds twice by case so that the
  alphabet chose the capital; L41's list is the place for them.
- **Among the readings the stems build for a «کن» form, کردن's come first.**
  **Why:** کردن is the commonest verb of the language, کندن a rare one; the
  stems built the past of کندن first (*mikand*).
- **What stays wrong, on purpose.** Words only the meaning decides (مرد,
  بد, رفتن, خرد, سخن) keep the counts until the linguist names a modern
  prose reading (L74b); the case pairs the counts never see (دم, کم in
  verse) wait for the model build (OPEN_QUESTIONS S66); the limits the code
  review found and the rules cannot see are listed in FINDINGS and asked in
  L74. **Why:** a rule that cannot tell the readings apart from the
  sentence would only move the error.
- **Ours, unconfirmed by the linguist**: every rule and every new function
  reading (L74). Live since 2026-12-14 (DEPLOY §46).

## 2026-12-14 — a reading listed twice by case is counted once, for the capital

Backlog item 1, on the project lead's word. Built and measured on a branch;
merge and deploy are the project lead's decision (FINDINGS 2026-12-14).

- **The place is counted for the pair, and recorded for the capital.** The
  signs say the sound and not the case, so some twin has to carry the count.
  Three ways were built and measured on the same text: the capital
  (comparison 1,011, gold check 613, 620 with metre), the small letter (1,009,
  611, 618) and whichever the bank's word class names (1,011, 612, 619). The
  entry of 2026-12-13 in FINDINGS had proposed the small letter; it turns
  *Zan*, *Tan* and *Taxt* into *zan*, *tan* and *taxt*, because the count then
  outweighs the tie that used to leave a noun its capital.
- **The capital is what the model writes anyway where nothing else decides**
  (`ranked`: a tie goes to the alphabetically first, and capitals sort
  first). So the counts change which sound is written, and a word whose sound
  was already right keeps its case.
- **A person's pick still decides between the twins**: in its own place one
  pick of *zan* stands, elsewhere one pick alone no longer turns every زن
  into *zan*, as it did while the marked places were not counted. That is how
  a pick of any other reading already worked. A test holds both.
- **No floor under thin evidence.** One marked place «مَو» turns the hair into
  the vine. Weighing a spelling's word families as at least two answers would
  undo that and repair فر, خو and پهن, but also turn زنده to *zande* and دریغ
  to *dariq*; it changes words this task is not about, so it is left as an
  open question (S67) and not built.
- **No sentence rule for برند**, though it would be the same remedy as for
  «کند»: the linguist is about to revise the rules, and the brief excluded
  rule changes. A reader's decision on the reading screen does it without one.

## 2026-12-14 (later) — the seven small fixes to the sentence rules

Backlog item 7, on the project lead's word; built and measured on a branch,
merge and deploy are the project lead's (FINDINGS 2026-12-14 *later*).

- **A pronoun with the copula is no verb**, so the test "a preposition's word
  is a noun" does not apply to it. Where the bank holds another word under the
  spelling (ماست, yoghurt) nothing changes, nor for «منی» and «مایی», nor after
  «هر», «یک», «هیچ» and «چند», where «تویی» is a noun.
- **«های» takes its *é* from the letters, not from the next word's class.** Any
  word after it will do, in verse too; the exceptions are spellings (punctuation,
  «که», «را», a verb) in `rules/behnevis_writing.yaml`.
- **After «هیچ» the ی needs evidence that it was added** (FINDINGS). A bank word
  with ی stays open even where the sense is plain (هیچ کاری), because the same
  test would write «هیچ خویشاوندی», "no kinship", with *-í*, against rule 19.
  Names of lands, cities, peoples and faiths are listed: their ی makes the word
  (هیچ آلمانی).
- **«از آن» is belonging only before a pronoun *and* a third-person copula.**
  «از آن من سودی نمی‌برم» stays *azān*. Nouns that govern «از» are a list
  (منظورم از آن اوست), checked up to three words back; it is not complete, and
  a noun missing from it gets a wrong *é*.
- **«گذشته از این» is joined only where a clause starts with it and punctuation
  or the end follows**, and not before «که»: before a noun «این» belongs to the
  noun, and before a relative clause it is a pronoun of its own.
- **Where a word is left as it was, it counts as open, not as settled**: the
  reading screen keeps its note for a person.

## 2026-12-24 — a document to write in, inside the questions section

The project lead: put the Word file itself into the questions section, full
screen, written in like Word, saved by itself, with a link to share.

- **Our own editor screen, not an office suite.** A hosted or self-hosted
  office (Collabora, OnlyOffice) would bring exact Word pages, and a second
  server, a second login and a licence that does not fit. Tiptap's core is MIT,
  runs in the page and asks nothing of anybody else.
- **The text is stored as the editor's tree in JSON, never as HTML.** Nothing
  is parsed that could hold a script, and two versions can be compared node by
  node. The server keeps only what its allowlist names, on every save, and
  drops what it does not know while keeping the words.
- **Every save is a version; nothing is edited in place.** All autosaves stay
  for three days, then one in ten minutes until the seventh day, then one an
  hour. Kept for good: the loaded file, every restored version and what it took
  the place of, and every place where two people's sentences were kept twice.
  Restoring makes a new version.
- **Merging instead of locking.** With a lock the second person cannot write,
  and a window forgotten on one machine locks the other out. What only one
  changed is taken; what both changed is kept twice and marked; a change beats
  a removal.
- **When the version a text was written on is gone, both texts stay whole.**
  What one of them had deleted comes back; that is the smaller fault.
- **Two texts that are too long together are refused**, not stored: a document
  over the limit of 4 MB could never be saved again. The window keeps its own.
- **The importer refuses rather than omits.** What a document has no place for
  is named, and the loader stops unless told that it may stay out.
- **One account, so versions carry a time and no name.** Naming the writer needs
  accounts, which were given up on 2026-08-17; the project lead has not asked
  for them.
- **No pages.** The sheet is one long page with a dashed line where the file
  begins a new one. Word's page breaks depend on its fonts and printer.
