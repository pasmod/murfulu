# Behnevis nach Version 1, gemessen an den Beispielen des Linguisten

Stand 2026-12-03, Nacht (erster Bericht am frühen Abend, zweiter am späten Abend). Gemessen mit `tools/measure_behnevis_gold.py` an
`rules/behnevis_gold.yaml`: alle Prosa-Beispielsätze der Schreibregeln 17–23
des Buchs (101 Sätze) und die drei Gedichte nach Regel 24 (Hafez «درخت دوستی
بنشان», der Vierzeiler «این قافلهٔ عمر», Saadi «به جهان خرم از آنم»), 121
Zeilen mit 786 Wörtern. Die Behnevis-Zeilen sind Buchstabe für Buchstabe aus
dem Buch kopiert. Das Persisch der Prosasätze gibt das Buch nur für einen Satz;
für die übrigen 100 hat das Projekt es selbst geschrieben, in gewöhnlichem
Persisch ohne Vokalzeichen und ohne Kasra der Ezafe. Das Persisch der Gedichte
kommt aus dem Korpus (Ganjoor).

Ein Wort zählt als gleich, wenn es Buchstabe für Buchstabe dem Wort des
Linguisten entspricht. Satzzeichen zählen nicht, und die Zeichen für ع und ء
(ˈ, ʿ, ') gelten als eins. Jedes abweichende Wort zählt unter genau einer Art,
in dieser Reihenfolge: Lesung, Ezafe, Großbuchstabe, andere Schreibregel;
Zusammen- oder Getrenntschreibung, wo die Wortgrenzen anders liegen. Zwei Wörter
mit «Bārf» (wohl ein Tippfehler für «Barf») zählen nicht.

Die Stände: **a)** vor Commit 12e7892, also nur die Lesungen ohne
Schreibregeln; **b)** Commit 12e7892, die Schreibregeln der Version 1;
**c)** mit den Korrekturen vom selben Abend: «است» wird als «ast» gelesen,
und «ۀ» wird wie «ه» nachgeschlagen.
**d)** später am Abend: Verben werden an ihrer Stellung erkannt (Satzende, vor
einem Hilfsverb, im Vers der bloße Präsensstamm) und aus den Stämmen des
Wortbestands gebildet, mit den Endungen des Konjugationskapitels des Buchs
(`rules/behnevis_verbs.yaml`, unbestätigt); ein Wort mit Endung nach einem
Halbleerzeichen wird als Wort plus Endung gelesen; -í (Regel 18) wird gesetzt,
wo die Stellung es zeigt (vor einem Relativ-«که», nach «یک», vor einem
Zahlwort); die Ezafe wird vor einem Personalpronomen gesetzt; die festen
Konjunktionen von Regel 23 werden so geschrieben, wie ihre Liste sie schreibt;
dazu die Vorschläge der Fragen L61 (jedes Verspaar beginnt groß) und L62
(Gleitlaut y nach der persischen Schreibung), beide unbestätigt.

**e)** in der Nacht, die Lesungen: die Wortfamilien des Wortbestands wiegen
die Lesungen gegen die markierten Stellen der Editionen (*Gol* vor *Gel*),
ohne die angezeigte Sicherheit zu erhöhen; drei weitere Fälle der Verben nach
Stellung (geratene Form, Pronomen mit Kopula, vokativisches «ای»); Regel 13 in
Prosa: ein Wort aus der Liste der Regel vor einem weiteren Wort wird als
Präposition mit é geschrieben (unbestätigt). **f)** die Ezafe, die der Text
nicht schreibt, nur in Prosa und nur Nomen oder Adjektiv plus Adjektiv
(unbestätigt; auf den vier Korpustexten in Prosa keine falsche gesetzt, im
Vers 2 falsche von 3, daher im Vers aus). **g)** die Lesezeile auf dem
Leseschirm und das Gewicht der Wortfamilie auf ihre Größe begrenzt: an den
Wörtern ändert sich nichts.

**Die zwei Hälften.** Seit d) sind die Beispiele geteilt: die
Entwicklungshälfte (386 Wörter), an der Korrekturen entworfen werden, und die
zurückgehaltene Hälfte (400 Wörter: die Regeln 20, 21 und 23 und die Gedichte
von Khayyam und Saadi), die nur gemessen wird. Die Teilung wurde festgelegt,
nachdem eine vollständige Liste der Abweichungen einmal ausgegeben worden
war; sie ist also nicht ganz blind für diesen ersten Blick. Im Stand c) lagen
die Hälften bei 60,1 % (232 von 386) und 62,3 % (249 von 400).

Regel 17 fällt von 10 auf 8 gleiche Wörter, weil L62 nach dem Persischen
*Gofteyé* und *Xāneyé* schreibt, wo das Beispiel *Gofteé* und *Xāneé*
schreibt; das ist der gewollte Preis des Vorschlags, bis der Linguist
entscheidet.

## Wörter wie beim Linguisten

| Stand | Wörter gleich | Anteil | Prosa | Verse | Zeilen ganz gleich |
|---|---:|---:|---:|---:|---:|
| a) vor Commit 12e7892 | 400 von 786 | 50,9 % | 51,0 % | 50,6 % | 1 von 121 |
| b) Commit 12e7892 | 472 von 786 | 60,1 % | 61,6 % | 53,8 % | 8 von 121 |
| c) mit den Korrekturen | 481 von 786 | 61,2 % | 63,1 % | 53,8 % | 8 von 121 |
| d) später Abend | 560 von 786 | 71,2 % | 74,0 % | 60,1 % | 17 von 121 |
| e) Lesungen | 580 von 786 | 73,8 % | 76,8 % | 62,0 % | 20 von 121 |
| f) Ezafe | 585 von 786 | 74,4 % | 77,5 % | 62,0 % | 24 von 121 |
| g) Leseschirm | 585 von 786 | 74,4 % | 77,5 % | 62,0 % | 24 von 121 |

## Entwicklungs- und zurückgehaltene Hälfte

Verbessert wird nur mit Blick auf die Entwicklungshälfte; die zurückgehaltene wird nur gemessen (rules/behnevis_gold_causes.yaml).

| Stand | Entwicklung | zurückgehalten |
|---|---:|---:|
| d) später Abend | 73,1 % (282 von 386) | 69,5 % (278 von 400) |
| e) Lesungen | 76,7 % (296 von 386) | 71,0 % (284 von 400) |
| f) Ezafe | 78,0 % (301 von 386) | 71,0 % (284 von 400) |
| g) Leseschirm | 78,0 % (301 von 386) | 71,0 % (284 von 400) |

## Ursachen der Abweichungen

| Art | Ursache | Entwicklung | zurückgehalten |
|---|---|---:|---:|
| a (karbon) | Die Schreibung fehlt im Wortbestand von karbon (Lehnwort, Name): die Lesung ist geraten, die Großschreibung fehlt | 32 | 39 |
| a (karbon) | Der Wortbestand hat die Schreibung, aber nicht die Lesung des Linguisten (dust nur klein, jānnā statt jānā) | 7 | 9 |
| a (murfulu) | Das Lesemodell wählt unter den Lesungen des Wortbestands die seltenere (Gel statt Gol) | 2 | 10 |
| a (murfulu) | -í (Regel 18), wo nur die Bedeutung es zeigt, nicht die Stellung (Ketābí xaridam): offen gelassen | 3 | 3 |
| a (murfulu) | Ezafe, die der persische Text nicht schreibt, nicht gesetzt (braucht eine Satzanalyse) | 10 | 6 |
| a (murfulu) | Anders zusammen- oder getrennt geschrieben | 1 | 15 |
| a (murfulu) | Wortart oder Wortform falsch erkannt (Verb, Präposition, Kopula, Endung), obwohl der Wortbestand das Grundwort hat | 10 | 22 |
| b | Nomen nach einem Zahlwort klein (se ruz, hezār tumān), obwohl Regel 3b Nomen großschreibt | 5 | 0 |
| b | Nomen eines zusammengesetzten Verbs: die Beispiele schreiben es mal klein (kār mikonam), mal groß (Hesāb konim) | 4 | 7 |
| b | Großschreibung im Vers hängt an Satzzeichen, die der klassische Text nicht hat | 2 | 1 |
| b | Zwischen zwei Vokalen mal y, mal nicht (Āqāyí, aber Kiluí; Hamsāyeyé, aber Bāqčeé) | 4 | 1 |
| c | Das Beispiel schreibt -i, wo die Wortliste von Regel 18 -í schreibt (basi, xeili) | 3 | 0 |
| c | Das Beispiel schreibt «be», «az» oder «barāyé» getrennt vor einem Pronomen, das Regel 11 anhängt | 2 | 0 |
| c | Das Beispiel schreibt eine Konjunktion aus der Liste von Regel 23 getrennt (az in Ruy für azinruy) | 0 | 3 |

- a, unser Fehler oder der von karbon: 65 in der Entwicklungshälfte, 104 in der zurückgehaltenen
- b, Regel unklar oder deckt den Fall nicht: 15 in der Entwicklungshälfte, 9 in der zurückgehaltenen
- c, Beispiel widerspricht der eigenen Regel: 5 in der Entwicklungshälfte, 3 in der zurückgehaltenen

## Abweichungen im Stand g) Leseschirm

| Art | Wörter | davon Prosa | davon Verse |
|---|---:|---:|---:|
| Lesung (Aussprache) | 75 | 52 | 23 |
| Ezafe nicht markiert | 16 | 11 | 5 |
| Großbuchstabe | 76 | 52 | 24 |
| Zusammen- oder Getrenntschreibung | 24 | 18 | 6 |
| andere Schreibregel | 10 | 8 | 2 |
| Arabisch | 0 | 0 | 0 |

Die Ezafe des Linguisten fehlt beim System an 21 Wörtern, auch dort, wo das Wort noch anders abweicht (in der Tabelle zählt jedes Wort nur unter einer Art, eine falsche Lesung zuerst).

Anteil gleicher Wörter je Regel des Buchs:

- Regel 17: 75,0 % (15 von 20)
- Regel 18: 73,9 % (82 von 111)
- Regel 19: 83,6 % (148 von 177)
- Regel 20: 100,0 % (2 von 2)
- Regel 21: 16,7 % (2 von 12)
- Regel 22: 83,3 % (5 von 6)
- Regel 23: 77,7 % (233 von 300)
- Regel 24: 62,0 % (98 von 158)

## Beispiele je Art (erste fünf)

**Lesung (Aussprache):** *yuro* in „Māhí hezār yuro darāmad dāram.“ — System: „Māhí hezār yvaru Darāmad dāram.“; *Kiluí* in „Kiluí sad hezār tumān.“ — System: „Kiluyí sad hezār Tumān.“; *Metrí* in „Metrí dah yuro.“ — System: „Matarí dah yvaru.“; *yuro* in „Metrí dah yuro.“ — System: „Matarí dah yvaru.“; *Sāˈatí* in „Sā'atí bist yuro.“ — System: „Sāati bist yvaru.“

**Ezafe nicht markiert:** *delnegarāné* in „Man delnegarāné toam.“ — System: „Man delnegarān toam.“; *Dasturhāyé* in „Dasturhāyé Vāžesāzi“ — System: „Dasturhāy vāžesāzi“; *Čerāqé* in „Avvalin Čerāqé qermezí ke didid, bepičid be rāst.“ — System: „Avlin Čerāq qoromzí ke didid, bepičid be rāst.“; *Čerāqé* in „Avvalin Čerāqé qermezí, ke didid, bepičid be rāst.“ — System: „Avlin Čerāq qoromzí, ke didid, bepičid be rāst.“; *Golé* in „Golé Rozí, ke xošbu bāšad, injā yāft nemišavad.“ — System: „Gol razi, ke xošbu bāšad, injā yāft nemišavad.“

**Großbuchstabe:** *Vāžesāzi* in „Dasturhāyé Vāžesāzi“ — System: „Dasturhāy vāžesāzi“; *bār* in „Ruzí do bār varzeš mikonam.“ — System: „Ruzí do Bār Varzeš mikonam.“; *varzeš* in „Ruzí do bār varzeš mikonam.“ — System: „Ruzí do Bār Varzeš mikonam.“; *darāmad* in „Māhí hezār yuro darāmad dāram.“ — System: „Māhí hezār yvaru Darāmad dāram.“; *bār* in „Sālí yek bār be Irān miravam.“ — System: „Sālí yek Bār be Irān miravam.“

**Zusammen- oder Getrenntschreibung:** *Be* in „Be man begu, Tanhāyi čegune ast.“ — System: „Beman begu, Tanhāyi čegune ast.“; *man* in „Be man begu, Tanhāyi čegune ast.“ — System: „Beman begu, Tanhāyi čegune ast.“; *az* in „In Ketābhāyí, ke mibini, az āné man hastand.“ — System: „In ketābhāyí, ke mibini, azān man hastand.“; *āné* in „In Ketābhāyí, ke mibini, az āné man hastand.“ — System: „In ketābhāyí, ke mibini, azān man hastand.“; *be* in „be in Xāter“ — System: „Bein xāter“

**andere Schreibregel:** *Gofteé* in „Gofteé urā šenidam“ — System: „Gofteyé urā šenidam“; *Xāneé* in „Xāneé mā“ — System: „Xāneyé mā“; *Ketābí* in „Ketābí xaridam.“ — System: „Ketābi xaridam.“; *Mardí* in „Mardí āmad.“ — System: „Mardi āmad.“; *Ādamí* in „Ādamí ham nist, ke ruyé u Hesāb konim.“ — System: „Ādami ham nist, ke ruyé u hesāb konim.“

## Häufige Verbformen (Stand g) Leseschirm)

| Verbform | Vorkommen | wie der Linguist | gelesen als (Anzahl) |
|---|---:|---:|---|
| است | 9 | 9 | ast (9) |
| نیست | 1 | 1 | nist (1) |
| هست | 1 | 1 | hast (1) |
| بود | 17 | 17 | bud (17) |
| شد | 2 | 2 | šod (2) |
| باشد | 1 | 1 | bāšad (1) |
| شده | 1 | 1 | šode (1) |
| کرد | 1 | 1 | kard (1) |
| کند | 1 | 1 | konad (1) |
| دارد | 2 | 0 | Dārd (2) |
| داشت | 2 | 2 | dāšt (2) |
| آمد | 4 | 4 | āmad (4) |
| رفت | 1 | 0 | Raft (1) |
| گفت | 1 | 1 | goft (1) |
| شدند | 2 | 2 | šodand (2) |
| دارم | 2 | 2 | dāram (2) |
| آرد | 6 | 5 | ārad (5), Ārd (1) |
