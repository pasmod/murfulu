# Drafted karbon issues: the Daneshnameh words (2026-12-12)

**Not posted.** These two issue texts go to karbon's tracker on the project
lead's word, like the earlier drafts in [UPSTREAM.md](../UPSTREAM.md). The
repository is public, so the texts name roles; whoever posts them may put the
names back. Everything below the line of each issue is meant to be pasted as
it stands.

How the numbers were made: murfulu on `claude/daneshnameh-ours-b7f9a7`
(after its two reading fixes of 2026-12-12), model v22, `lexicon-20261111`
(karbon 1.3.2), the ten Daneshnameh pages of the comparison screen
(`/texts/compare`, 1,572 words). "In the corpus" counts the spelling in
`behnevis-counts-v22.json`. The re-measurement adds the proposed readings to
the bank **in memory only** (bank, word classes, the inflection analyser's
headwords) and runs the same comparison; the script is not part of the
repository.

---

## Issue A — 102 base words of a classical prose text, most of them Arabic loans

> **Title:** 102 base words missing from the bank, from Ibn Sina's Daneshnameh (mostly Arabic loans)
>
> ### What we ask
>
> Please add the base words below to the lexicon, flagged for the linguist's
> review, so that each reading reaches the review queue in the workshop like
> any other new row. The readings are a starting point for that review, not a
> replacement for it. Almost all of these are Arabic loans of philosophy and
> science (علم، جوهر، عرض، موضوع، ماده، علت…). If Arabic loans are a later
> phase of the bank, this list can wait for it; it is ranked by how often the
> text uses each word, so the top can go first.
>
> ### Why
>
> murfulu writes Persian text in Behnevis from karbon's bank and compares the
> result, word by word, with a Latin of ten pages of Ibn Sina's Daneshnameh
> made by an AI model (1,572 words). That Latin is **not a reference**: it is
> only a second reading that shows where the two disagree. Today 966 of the
> 1,572 words are written alike. Where a base word is missing, murfulu guesses
> its vowels letter by letter (علم becomes *alam*, the flag, 61 times) and,
> since the word is not known as a noun, also loses its capital.
>
> **Re-measured with the readings below added to the bank:** 1,109 of 1,572
> words are written alike (+143). Reading differences fall from 241 to 118 and
> capital differences from 91 to 34. A caution about that number: the readings
> were drafted with the AI's Latin in view, so the +143 measures how much of
> the disagreement comes from missing words; it does not show that the
> readings are right. That is the linguist's review.
>
> ### Already asked in #9
>
> Six words of the sample are rows of issue #9, reviewed in the workshop and
> not yet released: گونه (12 times in the sample), اول (2), اولین, عالم, کتاب,
> حساب (1 each). Released alone, #9 takes the same comparison from 966 to 977
> words. #9 holds اولین but not اول, which the sample has twice (read *vol*
> today); *avval* would close those two as well.
>
> ### The words
>
> "Class" uses the bank's own groups. "Read now as" is murfulu's guess
> without the word, to show what the gap costs. Where two readings are given,
> the text uses both senses (عرض *araz* the philosophical accident, *arz*
> width) or the first is proposed and the second a variant to check.
>
> | Persian | proposed reading | class | where the sample has it | in the sample | in the corpus | read now as |
> |---|---|---|---|---:|---:|---|
> | علم | *Elm* | نام | «…آغاز علم برین…» | 61 | 14,092 | *alam, alamehāy, alami, alamehā* |
> | حال | *Hāl* | نام | «…علم از حال وى آگاهى…» | 13 | 17,299 | *hāl, hālehā, hālehāyi, hālehāāand* |
> | جوهر | *Jowhar* | نام | «…بودن و جوهر بودن و…» | 13 | 4,536 | *jowhar, jowhari* |
> | مادت | *Māddat* | نام | «…معنى الاّ بمادّتى معیّن، و…» | 10 | 106 | *māddat,be māddat,mādat, māddati, bemāddati, bimāddat* |
> | قبل | *Qabl*; *Qebal* (az Qebalé) | نام | «…علمها از قبل آنست که…» | 9 | 1,897 | *qebl* |
> | موضوع | *Mowzuˈ* | نام | «…پیدا کردن موضوعات این سه…» | 9 | 133 | *muzu,be muzu, muzuaāt* |
> | عرض | *Araz* (philosophy); *Arz* | نام | «…بودن و عرض بودن از…» | 8 | 3,540 | *arz* |
> | فعل | *Feˈl* | نام | «…هستى وى بفعل ماست، و…» | 7 | 3,062 | *be feal* |
> | محسوس | *mahsus*; *Mahsusāt* | برنام | «…از مایۀ محسوسات و از…» | 7 | 271 | *mahsus, mahsusāt* |
> | تدبیر | *Tadbir* | نام | «…یکى علم تدبیر عام مردم…» | 6 | 2,985 | *tadbir, be tadbiri* |
> | جهت | *Jahat* | نام | «…شمار از جهت آن حالهایى…» | 6 | 2,791 | *jehat* |
> | اصل | *Asl* | نام | «…و نخستین اصل است و…» | 5 | 4,704 | *asl, aslehāy* |
> | حد | *Hadd* | نام | «…زیرا که بحدّ ایشان حاجت…» | 5 | 4,594 | *be hadd,hadd* |
> | صورت | *Surat* | نام | «…جان ما صورت خویش بیابد…» | 4 | 11,886 | *surat* |
> | نظری | *nazari* | برنام | «…را علم نظرى خوانند، و…» | 4 | 1,710 | *nazari* |
> | سوم | *sevvom* | برنام | «…سوّم علم خود…» | 4 | 1,057 | *Suyam* |
> | طبیعی | *tabiˈi* | برنام | «…را علم طبیعى و علم…» | 4 | 547 | *tabiai* |
> | نفس | *Nafs* | نام | «…که مردم بنفس خویش چگونه…» | 3 | 20,967 | *be nafas* |
> | عقل | *Aql* | نام | «…جنبش، چنانکه عقل و هستى…» | 3 | 17,109 | *aql* |
> | حقیقت | *Haqiqat* | نام | «…بلکه وى حقیقتى بود و…» | 3 | 10,649 | *haqiqat, haqiqati* |
> | مثال | *Mesāl* | نام | «…ما و مثال دوّم…» | 3 | 2,706 | *mesāl* |
> | طبیعت | *Tabiˈat* | نام | «…آنچه سپس طبیعت است خوانند…» | 3 | 1,793 | *tabiat* |
> | علت | *Ellat* | نام | «…بودن و علّت بودن و…» | 3 | 1,754 | *alt, alti* |
> | حرکت | *Harakat*; *Harekat* | نام | «…بمادّت و حرکت، باشد که…» | 3 | 1,453 | *harakat* |
> | عملی | *amali* | برنام | «…را علم عملى خوانند، زیرا…» | 3 | 314 | *amali* |
> | ریاضی | *riyāzi* | برنام | «…آن علم ریاضى…» | 3 | 93 | *riyāzi* |
> | صفت | *Sefat* | نام | «…بود بدان صفت که گفته…» | 2 | 6,476 | *safat* |
> | حاجت | *Hājat* | نام | «…بحدّ ایشان حاجت نیاید که…» | 2 | 3,846 | *Hājat* |
> | حکمت | *Hekmat* | نام | «نخستین فصل اندر چندى علمهاى…» | 2 | 3,569 | *hekmat* |
> | خاص | *xāss* | برنام | «…را مایۀ خاصّ معیّن نبود…» | 2 | 2,975 | *xāss* |
> | عام | *āmm* | برنام | «…علم تدبیر عام مردم، تا…» | 2 | 2,359 | *aām, aāmmatar* |
> | فصل | *Fasl* | نام | «…نخستین فصل اندر چندى…» | 2 | 2,352 | *fasl* |
> | وهم | *Vahm* | نام | «…معیّن، و بوهم نیز از…» | 2 | 2,304 | *be veham,veham* |
> | مطلق | *motlaq* | برنام | «…بلکه هستى مطلق است از…» | 2 | 1,724 | *motalq* |
> | موجود | *mowjud* | برنام | «…چند که موجود نبود الاّ…» | 2 | 1,500 | *mavjud* |
> | نظام | *Nezām* | نام | «…است بر نظام بود، و…» | 2 | 1,365 | *nezām* |
> | معین | *moˈayyan* | برنام | «…الاّ بمادّتى معیّن، و بوهم…» | 2 | 1,143 | *moain* |
> | تصور | *Tasavvor* | نام | «…ایشان را تصوّر شاید کردن…» | 2 | 739 | *tasur* |
> | تشویش | *Tašviš* | نام | «…و لیکن تشویش اندر وى…» | 2 | 618 | *tašuiš* |
> | پارسی | *Pārsi* | نام | «…گفته باشند، بپارسى تفسیر وى…» | 2 | 482 | *be Pārsi* |
> | هیولی | *Hayulā* | نام | «…پذیرا را هیولى خوانند و…» | 2 | 446 | *hayuli* |
> | مربع | *Morabbaˈ* | نام | «…مثلّث و مربّع هر چند…» | 2 | 171 | *morabba, morabai* |
> | ماهیت | *Māhiyyat* | نام | «…بود و ماهیّتى که هستى…» | 2 | 140 | *Māhiyyat, māhiti* |
> | جزئی | *jozˈi* | برنام | «…نه چیزیست جزئى بلکه هستى…» | 2 | 118 | *jozyi* |
> | خدا | *Xodā* | نام | «…کنیم بنیروى خداى تعالى جلّ…» | 1 | 16,643 | *xodāi* |
> | معنی | *Maˈni* | نام | «…اندر این معنى الاّ بمادّتى…» | 1 | 13,894 | *maani* |
> | لطف | *Lotf* | نام | «…بیاموزانیم و لطفى بجاى آوریم…» | 1 | 9,336 | *lotfi* |
> | خداوند | *Xodāvand* | نام | «…را و خداوند و رهى…» | 1 | 7,752 | *xodāvand* |
> | طبع | *Tabˈ* | نام | «…لیکن از طبع ایشان آن…» | 1 | 7,725 | *taba* |
> | ذات | *Zāt* | نام | «…قائم است بذات خویش اندر…» | 1 | 6,973 | *be zāt* |
> | مثل | *Mesl*; *Masal* | نام | «…بود چنانکه مثل…» | 1 | 5,420 | *mosal* |
> | سبب | *Sabab* | نام | «…آید اندر سبب‌هایى که مر…» | 1 | 5,220 | *sababhāyi* |
> | ابن | *Ebn* | نام | «…ابن سینا…» | 1 | 5,152 | *aban* |
> | جسم | *Jesm* | نام | «…این علم جسم محسوس است…» | 1 | 5,080 | *jasm* |
> | الهی | *elāhi* | برنام | «…خاصّ علم الهى خوانند و…» | 1 | 3,635 | *Aley* |
> | وصف | *Vasf* | نام | «…شاید که وصف عقلى بود…» | 1 | 3,595 | *vasf* |
> | حیوان | *Heyvān* | نام | «…آسمان و حیوان و نبات…» | 1 | 3,425 | *hayavān* |
> | واجب | *vājeb* | برنام | «…ایشان آن واجب نبود چون…» | 1 | 2,861 | *vājeb* |
> | توحید | *Towhid* | نام | «…که اندر توحید نگرد ورا…» | 1 | 2,636 | *tuhid* |
> | لفظ | *Lafz* | نام | «…که بدان لفظ چه خواهند…» | 1 | 2,431 | *lafz* |
> | مرکب | *morakkab* | برنام | «…سوّم مرکّب چون تن…» | 1 | 2,153 | *morakkab* |
> | وحدت | *Vahdat* | نام | «…هستى و وحدت و علّتى…» | 1 | 2,117 | *vahhedt* |
> | لاجرم | *lājaram* | چون‌واژه | «…یا بهم‌شهریان، لاجرم علم عملى…» | 1 | 2,112 | *lājarm* |
> | شکل | *Šakl* | نام | «…نبود چنانکه شکلها و چنانکه…» | 1 | 2,107 | *Šekleyā* |
> | اشارت | *Ešārat* | نام | «…کنند، یا اشارت کنند که…» | 1 | 2,025 | *ešārt* |
> | قسم | *Qesm*; *Qasam* (oath) | نام | «…از سه قسم بیرون…» | 1 | 1,872 | *Qasam* |
> | چوب | *Čub* | نام | «…و اندر چوب و اندر…» | 1 | 1,729 | *čub* |
> | قسمت | *Qesmat* | نام | «…هستى باوّلین قسمت بر دو…» | 1 | 1,726 | *qesmat* |
> | فایده | *Fāyede* | نام | «…زیرا که فایدۀ وى آنست…» | 1 | 1,243 | *fāyeda* |
> | مخالف | *moxālef* | برنام | «…بودن و مخالف بودن و…» | 1 | 1,234 | *maxālf* |
> | چهارم | *čahārom* | برنام | «…چهارم چون جان…» | 1 | 1,218 | *Čahāram* |
> | موافق | *movāfeq* | برنام | «…بودن و موافق بودن و…» | 1 | 1,067 | *movāfeq* |
> | معروف | *maˈruf* | برنام | «…از وى معروف‌تر نیست. آرى…» | 1 | 1,021 | *maaruftar* |
> | خلیفه | *Xalife* | نام | «سیاسات، و نخستین اصل است…» | 1 | 980 | *xalife* |
> | تفسیر | *Tafsir* | نام | «…باشند، بپارسى تفسیر وى کنند…» | 1 | 851 | *tafsir* |
> | ریاضت | *Riyāzat* | نام | «…فرهنگ و ریاضت خوانند، و…» | 1 | 693 | *riyāzt* |
> | اختلاف | *Extelāf* | نام | «…تشویش و اختلاف کم افتد…» | 1 | 683 | *extelāf* |
> | پیشین | *pišin* | برنام | «…و علم پیشین، و علم…» | 1 | 681 | *Pišin* |
> | عقلی | *aqli* | برنام | «…که وصف عقلى بود، آن…» | 1 | 594 | *aqli* |
> | قائم | *qāˈem* | برنام | «…که بفعل قائم است بذات…» | 1 | 578 | *qāym* |
> | آفریدگار | *Āfaridgār* | نام | «…و شناختن آفریدگار همۀ چیزها…» | 1 | 538 | *āfaridegār* |
> | ذاتی | *zāti* | برنام | «…و ورا ذاتى است، چنانکه…» | 1 | 531 | *zāti* |
> | مثلا | *masalan* | چون‌واژه | «…چه خواهند مثلا اگر بتازى…» | 1 | 416 | *mosalā* |
> | توهم | *Tavahhom* | نام | «…کردن و توهّم کردن ایشان…» | 1 | 311 | *Tuhham* |
> | حیل | *Hiyal* | نام | «…و علم حیل و هر…» | 1 | 286 | *hil* |
> | ربوبیت | *Robubiyyat* | نام | «…و علم ربوبیت گویند، و…» | 1 | 284 | *robubit* |
> | معلول | *Maˈlul* | نام | «…بودن و معلول بودن و…» | 1 | 230 | *maalul* |
> | هیات | *Heyˈat* | نام | «…و علم هیأت عالم و…» | 1 | 214 | *hiyāt* |
> | متحرک | *motaharrek* | برنام | «…علم اکر متحرّک و علم…» | 1 | 187 | *motahrak* |
> | مفهوم | *mafhum* | برنام | «…آوریم تا مفهوم کنیم بنیروى…» | 1 | 182 | *mofhum* |
> | مسائل | *Masāˈel* | نام | «…و محمولات مسائل وى آن…» | 1 | 154 | *mosāyl* |
> | بعینه | *beˈeyne* | چون‌واژه | «…مایه‌هاى محسوس بعینه و بجنبش‌داران…» | 1 | 129 | *beine* |
> | شرایع | *Šarāyeˈ* | نام | «…علم چگونگى شرایع، و دوّم…» | 1 | 117 | *šarāye* |
> | موسیقی | *Musiqi* | نام | «…و علم موسیقى و علم…» | 1 | 86 | *musiqi* |
> | هندسه | *Hendese* | نام | «…و علم هندسه و علم…» | 1 | 85 | *hendase* |
> | مثلث | *Mosallas* | نام | «…و امّا مثلّث و مربّع…» | 1 | 75 | *mosallas* |
> | زیرین | *zirin* | برنام | «…و علم زیرین خوانند. و…» | 1 | 71 | *zirin* |
> | اثقال | *Asqāl* | نام | «…و علم اثقال و علم…» | 1 | 37 | *asqāl* |
> | مناظر | *Manāzer* | نام | «…و علم مناظر و علم…» | 1 | 19 | *monāzer* |
> | سیاسات | *Siyāsāt* | نام | «…دوّم چگونگى سیاسات، و نخستین…» | 1 | 17 | *Siyāsāt* |
> | الاهیات | *Elāhiyyāt* | نام | «…الاهیات دانشنامهٔ علائی…» | 1 | 0 | *alāhyāt* |
> | محمولات | *Mahmulāt* | نام | «…است، و محمولات مسائل وى…» | 1 | 0 | *mahmulāt* |
>
> Left out on purpose: names (سینا، محمد، علائی), the Arabic formulas of the
> opening (بسم الله الرحمن الرحیم…), and inflected or derived forms of words
> the bank already holds (چیزها، ساخته، نموده، بیشتر، زبانی…), which are
> murfulu's to read.

---

## Issue B — readings missing for words the bank holds

> **Title:** Fourteen spellings whose bank readings the editions' vowel signs reject, or that double a consonant wrongly
>
> ### What we ask
>
> Please check these rows and add the reading the text needs, or correct the
> one there. Each is a word the bank holds, but with a reading that does not
> fit how the word is pronounced in running text. "Marked places" counts the
> places where an edition in murfulu's corpus writes the word's vowel signs,
> and how many of them fit any of the bank's readings.
>
> | spelling | the bank has | proposed | marked places that fit the bank | note |
> |---|---|---|---:|---|
> | شود | *Ševed* (نام) | *šavad*, verb | 0 of 9 | "becomes", 5 times in the sample |
> | افتد | *afted* | *oftad*, verb | 0 of 31 | |
> | برهان | *Barhān* (کارنام) | *Borhān* (نام) | 0 of 26 | "proof" |
> | بلی | *Belli* (نام) | *bali* | 0 of 56 | "yes" |
> | الا | *alā* (صوت) | *ellā* | 203 of 1,794 | "except"; *alā* is the rarer sense |
> | برین | *Berin*, *Borin* | *barin* «upon this» | 0 of 5 | بر + این, 6 times in the sample |
> | ورا | *verā* (جانام) | *varā* «him, her» | 6 of 10 | و + را after a vowel, 8 times in the sample |
> | پاره | *Pare* (نام) | *Pāre* | no marked places | "piece" |
> | جنس | *Janas* (نام) | *Jens* | 0 of 1 | "kind, genus" |
> | جسمی | *Jasmi* (نام) | *jesmi* (برنام) | no marked places | "bodily"; the base جسم *Jesm* is in issue A |
> | گردی | *Gardi* (کارنام) | *Gerdi* (نام) | 11 of 19 | "roundness", beside گرد *gerd* |
> | بسته | *Boste* (نام) | *baste* | no marked places | the participle of بستن |
> | امیدوار | *ommidvār* | *omidvār* | no marked places | the bank's own امید is *Omid*, and all 13 marked places of امید fit it |
> | دوم | *Dovom* (نام) | *dovvom*, ordinal | 8 of 15 | "second": a numeral, not a nām; «نسخه ۲» writes a doubled consonant twice |
>
> شود and افتد are in the earlier list of verb forms held only as nouns. murfulu
> now builds the verb from the bank's stems where the corpus rejects the noun
> reading, so these two read right in prose today; a verb reading in the bank
> would let them read right everywhere.
