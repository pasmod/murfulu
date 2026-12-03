# Automatisches Behnevis nach Version 1: Beispieltexte

## Was die Beispiele zeigen (von Hand, 2026-12-03, abends neu erzeugt)

Grundlage ist die Version 1 des Behnevis-Buchs (in unserem Register Version 12),
lokal angewandt, nicht auf dem Server. Die Datei beginnt jetzt mit den
Beispielen des Linguisten selbst: das System schreibt die Beispielsätze der
Regeln 17–23 und die drei Gedichte nach Regel 24, und neben jeder Zeile steht
die Zeile des Linguisten. Danach folgen die vier Texte aus dem Ganjoor-Korpus;
moderne Prosa gibt es dort nicht, deshalb steht Iraj Mirzas Gedicht aus dem
20. Jahrhundert für eine Sprache nahe am heutigen Persisch.

1. **An den Beispielen des Linguisten schreibt das System 61,2 % der Wörter
   genau wie der Linguist** (481 von 786); vor den Schreibregeln waren es
   50,9 %. Die Messung mit allen drei Ständen steht in
   [behnevis-gold.de.md](behnevis-gold.de.md).
2. **Das Hauptproblem sind die Lesungen, nicht die Schreibregeln.** In den
   Korpustexten ist das System bei 127 von 370 Wörtern (34 %) unsicher, aber nur
   31 Stellen hängen an einer Schreibregel, die es nicht allein entscheiden
   kann. Am schwersten ist Bayhaqi (39 von 84 Wörtern unsicher, auch wegen der
   arabischen Zitate), am leichtesten Iraj Mirza (23 von 95).
3. **«است» ist behoben.** Das Lesemodell hielt «Est» und «ast» für gleich
   wahrscheinlich (je 38 %), und der Gleichstand fiel auf «Est». Jetzt steht
   «است» in der Liste der Funktionswörter und wird «ast» gelesen, wie das Buch
   es schreibt.
4. **Andere Verben werden weiter als Nomen gelesen und großgeschrieben.**
   Behnevis schreibt Nomen groß. Kennt die Wortbank für eine Schreibung nur ein
   Nomen, steht mitten im Satz ein Großbuchstabe: «بود» → «Bud» (an den
   Beispielen des Linguisten 17 von 17 Malen), «آمد» → «Āmad», «رفت» → «Raft».
5. **Die Ezafe fehlt fast überall.** Regel 17 verlangt für jede Ezafe ein «é»
   («Bārāné Rahmat»). Das System setzt es nur, wo der persische Text die Ezafe
   markiert (jetzt 16 Stellen in den Korpustexten, meist bei Hafez, seit «ۀ»
   erkannt wird). An den Beispielen des Linguisten fehlt sie an 33 Wörtern.
6. **ع und ء (Regel 3):** 12 Wörter haben in der Wortbank (karbon) kein «ˈ»
   («neamat» statt «neˈmat»). Das muss karbon liefern (UPSTREAM A19).
7. **Arabische Zitate** liest das System wie persische Wörter. Das Buch hat dafür
   keine Regel; die Frage steht in der Datei für den Linguisten.
8. **Angewandt und richtig** sind die Regeln, die man an Wörtern und
   Reihenfolge erkennt: «را» angehängt (8 Stellen), Großbuchstabe am Satzanfang
   (8), «-í» aus der Liste von Regel 18 (3), Verbpartikel vor «mi» (2, offen
   markiert).

Die Datei endet mit neun Fragen an den Linguisten; vier davon (6–9) kamen aus
dem Vergleich mit den eigenen Beispielen hinzu.

## Gezählt (vom Werkzeug tools/behnevis_sample.py)

4 Texte, 35 Zeilen, 370 Wörter. Markiert: 143 Wörter; davon 127 mit unsicherer Lesung (unter 70 % Konfidenz, die Stufe *unsure* des Leseschirms) und 31 mit einer Schreibregel, die das System nicht allein entscheiden kann. Weitere 54 Wörter liegen auf der mittleren Stufe (70–90 %) und sind nicht markiert.

| Text | Wörter | unsichere Lesung | offene Regel |
|---|---:|---:|---:|
| سعدی، گلستان، دیباچه: نثر آمیخته با شعر (سدهٔ هفتم) | 108 | 32 | 12 |
| حافظ، غزل ۲۵۵: غزل کلاسیک (پنج بیت) | 83 | 33 | 8 |
| بیهقی، تاریخ بیهقی، بر دار کردن حسنک: نثر تاریخی (سدهٔ پنجم) | 84 | 39 | 5 |
| ایرج میرزا، قلب مادر: شعر سدهٔ بیستم، با زبانی نزدیک به گفتار امروز | 95 | 23 | 6 |

## Angewandte Regeln (Anzahl Stellen)

- Regel 17: 16
- Regel 10: 8
- Regel 3b: 6
- Regel 18: 3
- Regel 24: 2

## Offene Regelentscheidungen (Anzahl Stellen)

- Regel 3: ع oder ء im Wort, aber die Lesung hat kein ˈ (Sache von karbon): 12
- Regel 18: -í (unbestimmt, „ein“) oder -i (Adjektiv)?: 8
- Regel 13: Nomen oder Präposition mit é?: 5
- Regel 12: Vokativ «ey»: Regel 12 schreibt «Eydust» zusammen, die Beispiele von Regel 24 «ey Del» getrennt: 3
- Regel 4: Verbpartikel oder Präposition?: 2
- Regel 11: Pronomen allein oder vor einem Nomen? nach der Großschreibung des nächsten Worts entschieden: 1

## Die Beispiele des Linguisten (erster Abschnitt der Datei)

481 von 786 Wörtern (61.2 %) schreibt das System genau wie der Linguist; 8 von 121 Zeilen ganz. Abweichungen (jedes Wort einmal, eine falsche Lesung zuerst): Lesung (Aussprache) 116, Ezafe nicht markiert 23, Großbuchstabe 122, Zusammen- oder Getrenntschreibung 21, andere Schreibregel 23, Arabisch 0. Die Ezafe des Linguisten fehlt an 33 Wörtern.

## Die unsichersten Lesungen

- علی → oli (0 %)
- آورد → Āvard (2 %; sonst Āverd, āvard)
- الغیظ → olloqiza (8 %; sonst alloqiza, alqiza)
- المحسنین → almhsanin (9 %; sonst alamhsanin, almhsnin)
- دلت → Dalat (11 %; sonst Delat, Dolat)
- رفت → Raft (12 %; sonst Rafat)
- القدرة → alqadre (12 %; sonst aleqadre, aloqadre)
- بهرات → Bahrāt (12 %; sonst bahréāt, Bahrāyat)
- تنگش → tangaš (12 %; sonst Tengaš, Tongaš)
- الحقّ → alhq (12 %; sonst alhaq, alehq)
- الکاظمین → alakāzamin (13 %; sonst alakāzmin, alkāzamin)
- خویش → Xiš (13 %; sonst xiš, Xoyaš)
- قوله → qoule (14 %; sonst qaule, qavle)
- موجب → mowjeb (15 %; sonst movjeb, mawjeb)
- زند → zanad (15 %; sonst Zand, Zend)
