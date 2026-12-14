# The remaining causes: ezafe, capitals, the indefinite -í, joining

**The seven fixes were built later the same day, on a branch, not live: 613 →
632 of 766** (FINDINGS 2026-12-14 *later*; what they leave open:
OPEN_QUESTIONS S68). The text below is the analysis as it stood before them.
One correction: fix 1 reaches 7 gold words, not 6 (also *tost* in r18-102), so
the seven give 19, not 18.

Analysis of backlog item 7, 2026-12-14. It says, for
each word the gold check still counts under these four causes, whether the
linguist's rule book version 2 («نسخه ۲») already decides it, and then proposes
a fix with the rule it rests on, or a question for the linguist.

**In short.** 39 words of the linguist's 766 fall under the four causes. Version
2 decides how every one of them is written, so **no new question for the linguist
comes out of this**. What is missing is ours: the program does not see the case in
the sentence. Seven small fixes rest on a sign the program can see and would set
right up to 10 of the 39. The same fixes reach 8 more words the check files under
other causes (اوست five times, and *Kāri*, *Ruy* and *az* beside a word of the
list): 18 in all. Four words are no fault of the program but of the check. The
rest needs the meaning, the metre or the bank.

**How to read it.** Rule numbers are version 2's. The example ids
(`r18-102`) come from `rules/behnevis_gold.yaml` and keep the older numbering,
so their number is not always the rule's. The state is the gold check without
metre labels on the model of backlog item 1 (613 of 766). That model moved one
word into the list: «دم عیسی» now has the right sound and only misses its
ezafe, so ezafe counts 16 words, not 15.

**"In running prose"** means a random sample of 4,000 documents of corpus v22:
its prose, 177,910 words, mostly old, read by the program as it is. The places
were read by this session, not by the linguist. An independent review (Codex)
checked the document; its counterexamples are named beside the fixes.

**The unseen half is used up a little further.** Rules 21 and 23, Khayyam and
Saadi are the gold check's held-out half. 21 of the 39 words lie there and are
listed here one by one, so a later gain on them is no clean evidence (BACKLOG
item 6).

## What to build first

**Gold words** gives the words of the list, and after the plus those the check files
under another cause.

| | fix | rule | gold words | in running prose | where it must not reach |
|---|---|---|---:|---|---|
| 1 | a pronoun with the copula may follow a preposition and stand inside a clause: از اوست *azust*, از آنم *azānam* | 9, 12 | 1 + 5 | اوست is written *Avsat*, which is no word, in 84 of 154 places | a spelling the bank holds as another word: «از ماست کیک درست کرد» is yoghurt |
| 2 | the plural «های» always takes *é*, written with a half-space or not, except before punctuation, «را», a verb or «که» | 18 | 1 | 268 of 337 such words lack it; of 60 read, 58 want it, the other two stand before «که» | words that only look like a plural: انتهای، منتهای، گرانبهای |
| 3 | after a preposition and a determiner a word the bank holds as a noun stays a noun: به چه کاری، از این روی | 12, 21 | 3 + 2 | not counted | a verb can stand there: «از آن خوانی یا از این؟»; keep the note for a person |
| 4 | «هیچ» shows the indefinite: هیچ پولی *hič Pulí* | 19 | 2 | 47 places: 32 want *-í*, 10 are words of their own (پیروزی، جدایی، عروسی، جای), 4 are verbs, 1 is unclear | a word whose ی makes it: leave it open where the word without ی is an adjective (پیروز، جدا); عروسی slips through |
| 5 | a noun of the bank + «هایی» is always *-hāyí* | 19 | 1 | 39 words in هایی or هائی: 14 right today, 13 more want it, 12 are رهایی and تنهایی | those two; the bank spells one of them تنهائی, so both spellings must be asked |
| 6 | «از آن», a personal pronoun and the copula: the possessive *az āné man* | 12, 18 | 1 + 1 | 6 places with a pronoun, 2 of them before the copula, both possessive | without the copula it is no sign: «از آن من سودی نمی‌برم» |
| 7 | «گذشته از این» without a noun after it is *gozašteazin* | 23 | 1 | none; modern usage | before a noun: گذشته از این کتاب |

Fixes 1 and 2 are worth building even without the gold check: they are frequent
in ordinary prose and the rule leaves no doubt. Fix 3 is the weakest. Each fix
needs the usual measurement before and after, with every changed word read.

## 1. Ezafe not written (16 words)

Rule 18 decides all of them: the *é* is written wherever the ezafe is spoken.
The only question is how the program finds an ezafe Persian does not write.

| id | Persian | the linguist | the program | why it is missed | proposal |
|---|---|---|---|---|---|
| r17-006 | دستورهای واژه‌سازی | Dasturhāyé | Dasturhāy | two tests fail: the program knows the plural «های» only after a half-space, and it asks whether the next word is a noun or adjective of the bank, which lacks واژه‌سازی | **fix 2** |
| r17-005 | من دلنگران توام | delnegarāné | delnegarān | the pronoun rule knows تو, not توام (*to* + *am*) | stays open: «بیمار تویی» looks the same and has no ezafe |
| r18-102 | گل زیبایی، که خریدم | Golé | Gol | زیبایی is taken for the noun *Zibāyi* "beauty"; here it is *zibā* + *-í* | fix, after a measurement: after a noun, a word that is an adjective without its ی is that adjective |
| r23-089 | گوش شنوایی ندارد | Gušé | Guš | the same: شنوا + ی, not the noun *Šenavāyi* (the linguist's line writes *šenavāyi* with *-i*) | the same |
| r19-037, 038, 052 | گل رزی، که | Golé (three times) | Gol | the bank has رز only as *raz* and *rez*, no *Roz* (UPSTREAM B16); and two nouns stand side by side | the bank first; then as شاعر |
| r19-041 | شاعر واژه‌ها | Šāˈeré | šāˈer | the bank lacks شاعر, and a noun before a noun may as well be subject and object | stays open: needs a sentence analysis |
| r19-046 | دلنگران مادرش بود | delnegarāné | delnegarān | an adjective before a noun with a possessive ending | stays open: «پریشان مادرش را دید» looks the same and has no ezafe |
| r23-101 | کتاب نوشته‌شده | Ketābé | Ketāb | the bank lacks both words | fix, after a measurement: a participle written with «شده» after a noun is its adjective |
| Hafez | رنج بی‌شمار آرد | Ranjé | ranj | the search for unwritten ezafes is switched off in verse | the metre, below |
| Khayyam | غم فردای حریفان | Qamé | qam | the same; the bank lacks غم | the metre |
| Khayyam | فردای حریفان | Fardāyé | fardāy | the ی after *ā* is the ezafe, written | fix, after a measurement: فردای is no word of its own, so its ی is the ezafe; not for جای، پای، روی، which are («از جای برخاست») |
| Saadi | دم عیسی صبح | Damé | Dam | switched off in verse | the metre |
| Saadi | دل مرده | Delé | Del | the same | the metre |
| Saadi | بنیاد بقا | Bonyādé | Bonyād | the same | the metre |

**Verse: let the metre find it.** Five of the six verse words cannot be found
from word classes without false ones, which is why the search is off there. But
the metre sees an unwritten ezafe: without it the line is one syllable short.
The program already weighs each reading with and without an ezafe when it fits a
line to its metre (`metre.py`), and then does not write what it found. Whether
that can be trusted has to be measured on lines whose ezafe the editions mark.

## 2. Capitals (10 words)

The check files them as "capitals in verse". Only six are verse.

| id | Persian | the linguist | the program | what decides |
|---|---|---|---|---|
| Hafez | چو مهمان؛ شب صحبت | Čo, Šabé | čo, šabé | the linguist ends the line before with a full stop; the corpus text has none |
| Hafez | ای دل، وگرنه | Vagarne | vagarne | the linguist writes «!», our text a comma |
| Khayyam | ساقی | Sāqi | sāqi | the linguist ends the line before with a full stop |
| Saadi | به غنیمت؛ به حلاوت | Be, twice | be | full stops before them |
| r21-054, 055, 057 | بیش از اندازه؛ به این خاطر؛ از این جهت | biš, be, az | Biš, Be, Az | a list of phrases, no sentences |
| r18-029 | هیچ بودی، هیچ خواهی شد … | hič | Hič | a sentence, written small |

**Version 2 decides all ten; no question.** Its punctuation chapter says when a
word in classical verse takes a capital: the poem's first word, and the first
word after a full stop, «?» or «!»; a new line or couplet alone is no reason.

- **The six verse words** follow from the linguist's own punctuation. The
  program writes the rule correctly on the text it is given. Adding full stops
  to a poem is an editor's work, not a rule of Behnevis. Proposal: the check
  gives the program the linguist's punctuation for its three poems, as it
  already compares words and not marks; or it counts these six apart as "other
  input".
- **The three phrases of rule 21** are no sentence, and rule 4 gives the capital
  to a sentence's first word. The check reads every line as a sentence.
  Proposal: mark the three as phrases in `rules/behnevis_gold.yaml`.
- **r18-029** is a full sentence with two verbs, so rule 4 asks for *Hič*; the
  book's small letter stands in brackets inside a list. By the standing principle
  (the rule over the example, DECISIONS 2026-12-06) the program is right.

## 3. The indefinite -í (7 words)

Rule 19 decides the spelling of all of them: the ی that means "a", "one" or "any"
is *-í*, the ی that makes a new word is *-i*.

| id | Persian | the linguist | the program | why it is missed | proposal |
|---|---|---|---|---|---|
| r23-087, 088 | هیچ پولی | Pulí | Puli | «هیچ» is not among the signs the program looks for | **fix 4** |
| r23-071 | چه گون‌هایی دارد | Gunhāyí | Gunhāyi | the plural is written *-hāyí* only where another sign stands: «که» after it, «یک» before it or a number after it | **fix 5** |
| r18-015 | ساعتی بیست یورو | Sāˈatí | Sāˈati | the sign is there (a number follows), but the bank holds ساعتی as a word of its own, and then the sign is not asked | fix, after a measurement: for a unit of time or measure (ساعت، روز، متر) the number wins; not for every word («این تنهایی دو سال طول کشید») |
| r18-017 | کتابی خریدم | Ketābí | Ketābi | nothing but the meaning says "a book" | stays open for a person |
| r18-018 | مردی آمد | Mardí | Mardi | the same: *Mardi* "manliness" is a word too | stays open |
| r18-019 | آدمی هم نیست | Ādamí | Ādami | the same: *Ādami* "human being" is a word too | stays open |

**«چه» must not become a sign**, though rule 19 writes *če Golí!*: in running
prose 69 words ending in ی follow «چه», and nearly all are verbs (چه گویی، چه دانی).
Fix 5 covers the plural after it.

**A noun that ends in *-i* by itself is no open question**, though it looked like
one (هیچ جدایی، هیچ پیروزی). Rule 19 separates the ی that makes a new word, *-i*,
from the ی that only means "a" or "any", *-í*, and shows both on one spelling:
*Man Tanhāyirā Dust dāram* (loneliness) and *Ān Tanhāyí, ke …* (the lonely one).
«هیچ» does not change what the ی does, so it stays *hič Jodāyi*. What is open is
only how the program tells the two apart.

## 4. Joining and separating (6 words in 5 lines)

| id | Persian | the linguist | the program | why | proposal |
|---|---|---|---|---|---|
| Saadi | خرم از آنم | azānam | az Ānam | آنم is not recognised as *ān* + *am* | **fix 1** |
| r19-032 | از آن من هستند | az āné man | azān man | «از آن» is joined as "from that"; here it is "mine" | **fix 6** |
| r23-077 | امروز به چه کاری؟ (2 words) | be če Kāri | beče kāri | کاری at the end of the sentence is taken for the verb "you sow"; without a noun after it, «چه» counts as a pronoun and is joined | **fix 3** |
| r21-056 | از این روی | az in Ruy | Azin ravi | the same: روی is taken for the verb "you go". Inside a sentence the program writes it correctly | **fix 3** |
| r23-088 | گذشته از این، | gozašteazin | gozašte azin | the list of joined words has only *gozašteazinke* | **fix 7** |

Version 2 decides all six: rule 12 joins «از» and «به» to a pronoun and not to a
noun, rule 9 joins the copula to the pronoun, rule 21 lists «az in Ruy» apart, and
the last two stand in its examples.

**Fix 1 reaches further than this table.** Saadi's refrain «از اوست» comes out as
*az Avsat* five times; the check files those under "missing from the bank", but no
bank entry is needed. The program knows *u* + *ast* → *ust* and offers it only at
the end of a clause and never after a preposition
(`src/murfulu/behnevis/verbs.py`: "a preposition's word is a noun"). A pronoun
with the copula is no verb, so that test need not apply to it, as long as the bank
holds no other word under the spelling.

**Fix 3 must stay narrow.** After «چه» or «این» alone a verb is common (چه کنی).
Only a preposition before the two, and a noun of the bank after them, speaks for
the noun, and even that is no proof (the table above).

## What this means for the gold check

- Built and right everywhere, the seven fixes give at most 18 words: 613 → 631
  of 766 (10 of the list and 8 filed under other causes). That is an upper bound,
  not a forecast.
- Correcting the check itself (the three phrases, r18-029, the poems'
  punctuation) moves up to ten words without any change to the program. These
  must be reported apart, or the program looks better than it became.
- The linguist is about to revise the rules. The seven fixes rest on rules 9, 12,
  18, 19, 21 and 23; check those in the new version before building.
