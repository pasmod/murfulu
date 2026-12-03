# Automatisches Behnevis nach Version 1: Beispieltexte

## Was die Beispiele zeigen (von Hand, 2026-12-03)

Grundlage ist die Version 1 des Behnevis-Buchs (in unserem Register Version 12),
lokal angewandt, nicht auf dem Server. Die Texte stammen aus dem Ganjoor-Korpus;
moderne Prosa gibt es dort nicht, deshalb steht Iraj Mirzas Gedicht aus dem
20. Jahrhundert für eine Sprache nahe am heutigen Persisch.

1. **Das Hauptproblem sind die Lesungen, nicht die Schreibregeln.** Das System
   ist bei 131 von 370 Wörtern (35 %) unsicher, aber nur 32 Stellen hängen an
   einer Schreibregel, die es nicht allein entscheiden kann. Am schwersten ist
   Bayhaqi (40 von 84 Wörtern unsicher, auch wegen der arabischen Zitate), am
   leichtesten Iraj Mirza (23 von 95).
2. **«است» wird überall «Est» geschrieben.** Das Lesemodell hält «Est» und «ast»
   für gleich wahrscheinlich (je 38 %), und der Gleichstand fällt auf «Est». Das
   häufigste Verb steht so in jeder Prosazeile falsch und großgeschrieben. Das
   ist ein Fehler im Lesemodell, nicht in den neuen Regeln.
3. **Großbuchstaben machen falsche Wortarten sichtbar.** Behnevis schreibt Nomen
   groß. Liest das Modell ein Verb als Nomen («رفت» → «Raft», «نبرد» → «Nabard»,
   «داری» → «Dāri»), steht mitten im Satz ein Großbuchstabe.
4. **Die Ezafe fehlt fast überall.** Regel 17 verlangt für jede Ezafe ein «é»
   («Bārāné Rahmat»). Das System setzt es nur, wo der persische Text die Ezafe
   mit einem Kasra-Zeichen markiert (15 Stellen, meist bei Hafez). Sonst steht
   «Bārān rahmat». Das ist die größte Lücke der Schreibregeln.
5. **ع und ء (Regel 3):** 12 Wörter haben in der Wortbank (karbon) kein «ˈ»
   («neamat» statt «neˈmat»). Das muss karbon liefern (UPSTREAM A19).
6. **Arabische Zitate** liest das System wie persische Wörter. Das Buch hat dafür
   keine Regel; die Frage steht in der Datei für den Linguisten.
7. **Angewandt und richtig** sind die Regeln, die man an Wörtern und
   Reihenfolge erkennt: «را» angehängt (8 Stellen), Großbuchstabe am Satzanfang
   (8), «-í» aus der Liste von Regel 18 (3), Verbpartikel vor «mi» (2, offen
   markiert).

Zwei technische Kleinigkeiten: Das Zeichen «ۀ» (ein Buchstabe für ه mit Hamza)
wird nicht vereinheitlicht, deshalb fand «سینۀ» keine Lesung; ein Halbabstand
(ZWNJ) gelangte in die lateinische Zeile, das ist behoben.

## Gezählt (vom Werkzeug tools/behnevis_sample.py)

4 Texte, 35 Zeilen, 370 Wörter. Markiert: 148 Wörter; davon 131 mit unsicherer Lesung (unter 70 % Konfidenz, die Stufe *unsure* des Leseschirms) und 32 mit einer Schreibregel, die das System nicht allein entscheiden kann. Weitere 54 Wörter liegen auf der mittleren Stufe (70–90 %) und sind nicht markiert.

| Text | Wörter | unsichere Lesung | offene Regel |
|---|---:|---:|---:|
| سعدی، گلستان، دیباچه: نثر آمیخته با شعر (سدهٔ هفتم) | 108 | 35 | 12 |
| حافظ، غزل ۲۵۵: غزل کلاسیک (پنج بیت) | 83 | 33 | 8 |
| بیهقی، تاریخ بیهقی، بر دار کردن حسنک: نثر تاریخی (سدهٔ پنجم) | 84 | 40 | 5 |
| ایرج میرزا، قلب مادر: شعر سدهٔ بیستم، با زبانی نزدیک به گفتار امروز | 95 | 23 | 7 |

## Angewandte Regeln (Anzahl Stellen)

- Regel 17: 15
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
- Regel –: keine Lesung gefunden: 1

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
