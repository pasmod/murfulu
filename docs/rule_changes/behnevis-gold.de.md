# Behnevis nach Version 1, gemessen an den Beispielen des Linguisten

Stand 2026-12-03, abends. Gemessen mit `tools/measure_behnevis_gold.py` an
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

Die drei Stände: **a)** vor Commit 12e7892, also nur die Lesungen ohne
Schreibregeln; **b)** Commit 12e7892, die Schreibregeln der Version 1;
**c)** mit den Korrekturen vom selben Abend: «است» wird als «ast» gelesen,
und «ۀ» wird wie «ه» nachgeschlagen.

## Wörter wie beim Linguisten

| Stand | Wörter gleich | Anteil | Prosa | Verse | Zeilen ganz gleich |
|---|---:|---:|---:|---:|---:|
| a) vor Commit 12e7892 | 400 von 786 | 50,9 % | 51,0 % | 50,6 % | 1 von 121 |
| b) Commit 12e7892 | 472 von 786 | 60,1 % | 61,6 % | 53,8 % | 8 von 121 |
| c) mit den Korrekturen | 481 von 786 | 61,2 % | 63,1 % | 53,8 % | 8 von 121 |

## Abweichungen im Stand c) mit den Korrekturen

| Art | Wörter | davon Prosa | davon Verse |
|---|---:|---:|---:|
| Lesung (Aussprache) | 116 | 89 | 27 |
| Ezafe nicht markiert | 23 | 18 | 5 |
| Großbuchstabe | 122 | 90 | 32 |
| Zusammen- oder Getrenntschreibung | 21 | 15 | 6 |
| andere Schreibregel | 23 | 20 | 3 |
| Arabisch | 0 | 0 | 0 |

Die Ezafe des Linguisten fehlt beim System an 33 Wörtern, auch dort, wo das Wort noch anders abweicht (in der Tabelle zählt jedes Wort nur unter einer Art, eine falsche Lesung zuerst).

Anteil gleicher Wörter je Regel des Buchs:

- Regel 17: 50,0 % (10 von 20)
- Regel 18: 54,9 % (61 von 111)
- Regel 19: 65,0 % (115 von 177)
- Regel 20: 100,0 % (2 von 2)
- Regel 21: 16,7 % (2 von 12)
- Regel 22: 33,3 % (2 von 6)
- Regel 23: 68,0 % (204 von 300)
- Regel 24: 53,8 % (85 von 158)

## Beispiele je Art (erste fünf)

**Lesung (Aussprache):** *Golé* in „Golé zibā“ — System: „Gel zibā“; *bozorg* in „Šahré bozorg“ — System: „Šahr Bazrag“; *toam* in „Man delnegarāné toam.“ — System: „Man delnegarān tavām.“; *sefid* in „Sagé sefid“ — System: „Sag safid“; *yuro* in „Māhí hezār yuro darāmad dāram.“ — System: „Māhi hezār yvaru Darāmad Dārem.“

**Ezafe nicht markiert:** *Šahré* in „Šahré bozorg“ — System: „Šahr Bazrag“; *delnegarāné* in „Man delnegarāné to hastam.“ — System: „Man delnegarān to hastam.“; *delnegarāné* in „Man delnegarāné toam.“ — System: „Man delnegarān tavām.“; *Dasturhāyé* in „Dasturhāyé Vāžesāzi“ — System: „Dasturhāy vāžesāzi“; *Sagé* in „Sagé sefid“ — System: „Sag safid“

**Großbuchstabe:** *Vāžesāzi* in „Dasturhāyé Vāžesāzi“ — System: „Dasturhāy vāžesāzi“; *bār* in „Ruzí do bār varzeš mikonam.“ — System: „Ruzí do Bār Varzeš mikonam.“; *varzeš* in „Ruzí do bār varzeš mikonam.“ — System: „Ruzí do Bār Varzeš mikonam.“; *darāmad* in „Māhí hezār yuro darāmad dāram.“ — System: „Māhi hezār yvaru Darāmad Dārem.“; *bār* in „Sālí yek bār be Irān miravam.“ — System: „Sāli yak Bār be Irān miravam.“

**Zusammen- oder Getrenntschreibung:** *Be* in „Be man begu, Tanhāyi čegune ast.“ — System: „Beman begu, Tanhāyi čegune ast.“; *man* in „Be man begu, Tanhāyi čegune ast.“ — System: „Beman begu, Tanhāyi čegune ast.“; *az* in „In Ketābhāyí, ke mibini, az āné man hastand.“ — System: „In ketābehāyi, ke mibini, azān man hastand.“; *āné* in „In Ketābhāyí, ke mibini, az āné man hastand.“ — System: „In ketābehāyi, ke mibini, azān man hastand.“; *be* in „be in Xāter“ — System: „Bein xāter“

**andere Schreibregel:** *Māhí* in „Māhí hezār yuro darāmad dāram.“ — System: „Māhi hezār yvaru Darāmad Dārem.“; *Sālí* in „Sālí yek bār be Irān miravam.“ — System: „Sāli yak Bār be Irān miravam.“; *Ketābí* in „Ketābí xaridam.“ — System: „Ketābi xaridam.“; *Mardí* in „Mardí āmad.“ — System: „Mardi Āmad.“; *Ādamí* in „Ādamí ham nist, ke ruyé u Hesāb konim.“ — System: „Ādami ham Nist, ke Ruy u hesāb konim.“

## Häufige Verbformen (Stand c) mit den Korrekturen)

| Verbform | Vorkommen | wie der Linguist | gelesen als (Anzahl) |
|---|---:|---:|---|
| است | 9 | 9 | ast (9) |
| نیست | 1 | 0 | Nist (1) |
| هست | 1 | 0 | Hast (1) |
| بود | 17 | 0 | Bud (17) |
| شد | 2 | 0 | Šod (2) |
| باشد | 1 | 1 | bāšad (1) |
| شده | 1 | 0 | Šadde (1) |
| کرد | 1 | 0 | Kard (1) |
| کند | 1 | 0 | kond (1) |
| دارد | 2 | 0 | Dārd (2) |
| داشت | 2 | 0 | Dāšt (2) |
| آمد | 4 | 0 | Āmad (4) |
| رفت | 1 | 0 | Raft (1) |
| گفت | 1 | 1 | goft (1) |
| شدند | 2 | 2 | šodand (2) |
| دارم | 2 | 0 | Dārem (2) |
| آرد | 6 | 5 | ārad (5), Ārd (1) |

## Was die Zahlen sagen (von Hand)

1. **Die Schreibregeln bringen gut 9 Prozentpunkte** (a → b: 50,9 → 60,1 %).
   Das meiste davon sind Großbuchstaben am Satzanfang (163 → 122 Abweichungen)
   und Zusammenschreibung («را», Endungen, feste Konjunktionen: 48 → 21).
2. **Die Korrektur von «است» bringt 9 Wörter** (b → c: 60,1 → 61,2 %): alle 9
   «است» der Beispiele stimmen jetzt, vorher keines. «ۀ» kommt in den
   Beispielen nicht vor; es wirkt in den Korpustexten (Bayhaqi).
3. **Andere häufige Verben haben dasselbe Problem wie «است»**, unverändert in
   allen drei Ständen: ohne «است» stimmen nur 9 von 45 Verbformen. «بود» wird
   17 von 17 Malen «Bud» geschrieben, «آمد» 4 von 4 Malen «Āmad»; ebenso
   «نیست» (Nist), «هست» (Hast), «شد» (Šod), «شده» (Šadde), «داشت», «دارد»,
   «دارم», «کرد», «رفت». Die Wortbank (karbon) kennt für diese Schreibungen nur
   ein Nomen oder ein anderes Wort, kein Verb. Das ist der größte Einzelposten
   unter den Großbuchstaben: Von den 122 Abweichungen schreibt das System
   71-mal groß, wo der Linguist klein schreibt, meist eben solche Verben.
   Rund zehnmal ist es der Nomenteil eines zusammengesetzten Verbs oder eine
   Maßeinheit («varzeš kardan», «anjām dādan», «tumān»), die der Linguist klein
   schreibt, obwohl Regel 3 Nomen groß schreibt (Frage an den Linguisten). Die
   übrigen 51 schreibt das System klein, wo der Linguist groß schreibt, vor
   allem Nomen mit angehängtem «-rā» oder «-í» («Ketābírā» 6-mal) und Nomen in
   den Gedichten.
4. **Was es kostet, die Ezafe nicht zu raten:** Sie fehlt an 33 Wörtern (4 %
   der Wörter); bei 23 davon ist sie die einzige Abweichung. Das System setzt
   sie weiterhin nur, wo der persische Text sie markiert.
5. **Zusammen- oder Getrenntschreibung (21 Wörter)** widerspricht teils dem
   Buch selbst: «Be man begu» (Regel 18) gegen «beman dāde budi» (Regel 19);
   «azinruy» in der Liste von Regel 23 gegen «az in Ruy» in Regel 21 und im
   Beispiel von Regel 23. Beides steht als Frage in der Datei für den
   Linguisten.
6. **Grenzen.** Die Sätze sind kurz und vom Linguisten für die Regeln gewählt,
   und das Persisch von 100 Sätzen hat das Projekt geschrieben: Der Wert misst
   auch diese Wahl (etwa den Halbabstand in «می‌کنم»). Er gilt für diese
   Beispiele, nicht für beliebige Texte. Die Lesungen kommen aus demselben
   Modell (Version 22) in allen drei Ständen.
