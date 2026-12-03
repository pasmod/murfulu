# Automatisches Behnevis nach Version 1: Beispieltexte

## Was die Beispiele zeigen (von Hand, 2026-12-03, spät abends neu erzeugt)

Grundlage ist die Version 1 des Behnevis-Buchs (in unserem Register Version 12),
lokal angewandt, nicht auf dem Server. Die Datei beginnt mit den Beispielen
des Linguisten selbst: das System schreibt die Beispielsätze der Regeln 17–23
und die drei Gedichte nach Regel 24, und neben jeder Zeile steht die Zeile des
Linguisten. Danach folgen die vier Texte aus dem Ganjoor-Korpus; moderne Prosa
gibt es dort nicht, deshalb steht Iraj Mirzas Gedicht aus dem 20. Jahrhundert
für eine Sprache nahe am heutigen Persisch.

1. **An den Beispielen des Linguisten schreibt das System 71,2 % der Wörter
   genau wie der Linguist** (560 von 786); am frühen Abend waren es 61,2 %, vor
   den Schreibregeln 50,9 %. Die Messung mit allen Ständen, den zwei Hälften
   und den Ursachen steht in [behnevis-gold.de.md](behnevis-gold.de.md).
2. **Verben werden jetzt an ihrer Stellung erkannt** und aus den Stämmen des
   Wortbestands gebildet: «بود» wird an den Beispielen 17 von 17 Malen *bud*
   gelesen, nicht mehr *Bud*. Ohne «است» sind 41 von 45 Verbformen richtig,
   vorher 9.
3. **Das Hauptproblem bleiben die Lesungen.** In den Korpustexten ist das
   System bei 122 von 370 Wörtern (33 %) unsicher (vorher 127), und 28 Stellen
   hängen an einer Schreibregel, die es nicht allein entscheiden kann (vorher
   31). Der größte Rest liegt bei karbon: 71 Wörter der Beispiele fehlen im
   Wortbestand ganz (UPSTREAM B15).
4. **Die Ezafe fehlt weiter dort, wo der persische Text sie nicht markiert**,
   außer vor einem Personalpronomen (*Barādaré man*). An den Beispielen des
   Linguisten fehlt sie an 30 Wörtern; sie zu setzen braucht eine Satzanalyse.
5. **Zwei Vorschläge sind vorläufig gebaut** (unbestätigt, Fragen L61 und L62):
   im Vers beginnt jedes Verspaar groß, und der Gleitlaut y folgt der
   persischen Schreibung (*Xāneyé*).
6. **Arabische Zitate** liest das System weiter wie persische Wörter (Frage L66).

Die Datei endet mit einem Hinweis auf die Fragen L58–L66 in der App; die
neun Fragen vom 2026-12-03 sind dort aufgegangen oder als Entscheidung
festgehalten (DECISIONS 2026-12-03, fünfter Eintrag).

## Gezählt (vom Werkzeug tools/behnevis_sample.py)

4 Texte, 35 Zeilen, 370 Wörter. Markiert: 136 Wörter; davon 122 mit unsicherer Lesung (unter 70 % Konfidenz, die Stufe *unsure* des Leseschirms) und 28 mit einer Schreibregel, die das System nicht allein entscheiden kann. Weitere 54 Wörter liegen auf der mittleren Stufe (70–90 %) und sind nicht markiert.

| Text | Wörter | unsichere Lesung | offene Regel |
|---|---:|---:|---:|
| سعدی، گلستان، دیباچه: نثر آمیخته با شعر (سدهٔ هفتم) | 108 | 32 | 10 |
| حافظ، غزل ۲۵۵: غزل کلاسیک (پنج بیت) | 83 | 30 | 8 |
| بیهقی، تاریخ بیهقی، بر دار کردن حسنک: نثر تاریخی (سدهٔ پنجم) | 84 | 38 | 5 |
| ایرج میرزا، قلب مادر: شعر سدهٔ بیستم، با زبانی نزدیک به گفتار امروز | 95 | 22 | 5 |

## Angewandte Regeln (Anzahl Stellen)

- Regel 17: 19
- Regel 24: 14
- Regel 10: 8
- Regel 3b: 6
- Regel 18: 5

## Offene Regelentscheidungen (Anzahl Stellen)

- Regel 3: ع oder ء im Wort, aber die Lesung hat kein ˈ (Sache von karbon): 12
- Regel 18: -í (unbestimmt, „ein“) oder -i (Adjektiv)?: 6
- Regel 13: Nomen oder Präposition mit é?: 4
- Regel 12: Vokativ «ey»: Regel 12 schreibt «Eydust» zusammen, die Beispiele von Regel 24 «ey Del» getrennt: 3
- Regel 4: Verbpartikel oder Präposition?: 2
- Regel 11: Pronomen allein oder vor einem Nomen? nach der Großschreibung des nächsten Worts entschieden: 1

## Die Beispiele des Linguisten (erster Abschnitt der Datei)

560 von 786 Wörtern (71.2 %) schreibt das System genau wie der Linguist; 17 von 121 Zeilen ganz. Abweichungen (jedes Wort einmal, eine falsche Lesung zuerst): Lesung (Aussprache) 94, Ezafe nicht markiert 20, Großbuchstabe 78, Zusammen- oder Getrenntschreibung 24, andere Schreibregel 10, Arabisch 0. Die Ezafe des Linguisten fehlt an 30 Wörtern.

## Die unsichersten Lesungen

- علی → oli (0 %)
- آورد → āvard (2 %; sonst Āvard, Āverd)
- الغیظ → olloqiza (8 %; sonst alloqiza, alqiza)
- المحسنین → almhsanin (9 %; sonst alamhsanin, almhsnin)
- دلت → Dalat (11 %; sonst Delat, Dolat)
- رفت → raft (12 %; sonst Raft, Rafat)
- القدرة → alqadre (12 %; sonst aleqadre, aloqadre)
- بهرات → Bahrāt (12 %; sonst bahréāt, Bahrāyat)
- تنگش → tangaš (12 %; sonst Tengaš, Tongaš)
- الحقّ → alhq (12 %; sonst alhaq, alehq)
- الکاظمین → alakāzamin (13 %; sonst alakāzmin, alkāzamin)
- قوله → qoule (14 %; sonst qaule, qavle)
- موجب → mowjeb (15 %; sonst movjeb, mawjeb)
- زند → zanad (15 %; sonst Zand, Zend)
- شکرش → Šakreš (15 %; sonst Šokoraš, Šekkaraš)
