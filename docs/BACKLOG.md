# Backlog — Behnevis work for later

Opened 2026-12-14 by the project lead. Work that is known and wanted, but not
now. Nothing here is started without the project lead's word; when an item is
taken up it moves into a session's brief, and its result goes into
FINDINGS.md and DECISIONS.md as usual. Remove an item when it is done or
dropped, with one line in FINDINGS.md saying which.

Figures are as of the live state of 2026-12-14 (`main` eee6bc0): the gold
check writes 611 of the linguist's 766 example words as he does (618 with
metre), and the Daneshnameh comparison has 1,011 of 1,572 words alike.

## 1. Rebuild the reading model so a reading listed twice is counted

The reading model never counts a reading the bank lists twice, once with a
capital and once without (*Dam* and *dam*). The rarer rival therefore wins:
دم comes out as *Dom*, and verse کم goes wrong the same way. The fix is a
rebuild of the reading model, not a sentence rule; it was left out of the
sentence-rules work on purpose (FINDINGS 2026-12-13, later).
*Done when:* دم reads *dam* in prose, and the gold check, the comparison and
the Golestan preface are measured before and after with no regression.

## 2. More modern vowel-marked text for the reading model

The model's choice among readings is counted mostly from classical verse, so
modern prose gets classical readings. The project lead will supply more
modern vowel-marked texts; until then this waits.
*Done when:* the new texts are in the counts and the same three measurements
are reported before and after.

## 3. Nouns recognised from the sentence (on hold)

Where the bank holds a word without the noun class, murfulu writes it small
although the sentence shows a noun: «دوست شما بود» gives *dusté*, the
linguist writes *Dusté*. Two routes: karbon adds the noun class (request
drafted on branch `claude/karbon-noun-class-dc42b4`,
`docs/upstream/noun-class-missing.md`, not sent), or murfulu decides from the
sentence, e.g. no adjective stands before a pronoun. **On hold** until the
linguist has said whether rule book version 2 implies that; the karbon
request is not sent before then.
*Done when:* one route is chosen and the 11 listed words are written as the
linguist writes them.

## 4. Arabic loanwords: load karbon's release and re-measure

Word formation leaves Arabic words alone, but the marks it relies on catch
only about one Arabic word in nine (3 of 27 in a sample of 250). Arabic
loanword readings are planned upstream. When karbon releases them, load that
version, re-measure the exclusion and the gold check, and re-check whether
`docs/upstream/daneshnameh-words.md` (not sent) is still needed.
*Done when:* the new bank is live and the Arabic recall is measured again on
a fresh sample.

## 5. Fix the gold check's cause sorting for دوست

The cause sorting files the three دوست errors as murfulu's own, because it
splits دوست into دوس plus the ending ـت. The cause is the bank's missing noun
class (item 3).
*Done when:* the three errors are filed under the bank, with a test.

## 6. A clean unseen test set

Three of the sentence rules were written with lines of the gold check's
unseen half in view, so that half no longer gives clean evidence. A fair
number needs sentences nobody tuned against, e.g. the examples of the
linguist's next rule book version, set aside before any work on them.
*Done when:* a held-out set exists, is recorded as untouched, and is measured
once.

## 7. The remaining error causes

Not yet worked on, counted at the 2026-12-13 measurement (604 of 766):
ezafe *-é* not written (15 words), capitals in verse (10), the indefinite
*-i* (7), joining and separating (6).
*Done when:* each cause is either fixed with numbers before and after, or
recorded as a question for the linguist.
