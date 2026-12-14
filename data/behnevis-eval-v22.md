# Automatic Behnevis, corpus v22: what each threshold costs

Made by `tools/evaluate_behnevis.py`; the model by `tools/build_behnevis.py`.

## Where the text's words get their reading (context-free, by running words)

| source | share of running words |
|---|---:|
| function | 31.5% |
| bank | 24.1% |
| letters | 22.2% |
| choice | 11.8% |
| inflected | 10.5% |
| none | 0.0% |

## 1. Marked words, poets held out (21,899 words, signs hidden)

| threshold | words at or above | of those right |
|---:|---:|---:|
| 0.00 | 100% | 43.2% |
| 0.50 | 42% | 57.0% |
| 0.60 | 33% | 59.5% |
| 0.70 | 28% | 60.9% |
| 0.80 | 22% | 62.5% |
| 0.90 | 18% | 63.4% |
| 0.95 | 6% | 71.7% |

By source, all confidences:

| source | words | right |
|---|---:|---:|
| bank | 3,619 | 38.4% |
| choice | 3,863 | 68.6% |
| function | 1,170 | 41.1% |
| inflected | 2,412 | 51.7% |
| letters | 10,835 | 34.0% |

## 1b. Several readings: the choice alone, poets held out (2,702)

Places where the text's signs leave one of the bank's readings; the model
chooses without the signs. Right means it chose that one, a capital aside:
the signs say the sound only.

| threshold | places at or above | of those right |
|---:|---:|---:|
| 0.00 | 100% | 77.6% |
| 0.50 | 85% | 83.5% |
| 0.60 | 67% | 87.6% |
| 0.70 | 52% | 91.3% |
| 0.80 | 40% | 93.8% |
| 0.90 | 29% | 95.7% |
| 0.95 | 15% | 96.2% |

## 2. Unknown words: the letter model on held-out bank words (5,507)

| threshold | words at or above | of those right |
|---:|---:|---:|
| 0.00 | 100% | 55.1% |
| 0.50 | 56% | 73.5% |
| 0.60 | 44% | 79.1% |
| 0.70 | 34% | 84.2% |
| 0.80 | 26% | 88.6% |
| 0.90 | 18% | 90.9% |
| 0.95 | 13% | 93.2% |

## 3. What a threshold leaves to a person

Running words of corpus v22: 25,532,059. Each spelling read without
neighbours, so a word the context would settle counts as unsure here.
Hours for Hafez's ghazals (62,300 words) assume 600 words
an hour by hand and 900 checked proposals an hour — assumptions,
not measurements;
by hand they take 104 hours.

| threshold | taken as read | checked by a person | hours for Hafez |
|---:|---:|---:|---:|
| 0.50 | 72% | 28% | 19 |
| 0.60 | 67% | 33% | 23 |
| 0.70 | 63% | 37% | 25 |
| 0.80 | 57% | 43% | 30 |
| 0.90 | 54% | 46% | 32 |
| 0.95 | 12% | 88% | 61 |

## 4. With what certainty

A lower bound is the accuracy we are sure of at the stated level. Two
corrections keep it honest (the review of 2026-11-14):

- **Poets, not words.** The choice was measured on whole poets held out;
  a poet's words hang together, so its bound comes from drawing the poets
  again (a cluster bootstrap), not from the words as independent answers.
  Unknown words were held out one by one, so theirs is the exact
  Clopper–Pearson bound.
- **Ten thresholds searched.** A target is proven only where the bound at
  alpha / 10 = 0.005 (Bonferroni) lies above it,
  so the search among thresholds cannot flatter the result.

Valid for these two measured sets; not for a single bank reading or a
function word, whose confidence is assumed.

### Several readings (the choice, poets held out)

| threshold | places | units | accuracy | 95 % sure of | 95 % sure, all ten |
|---:|---:|---:|---:|---:|---:|
| 0.50 | 2,287 | 36 | 83.5% | 81.2% | 79.8% |
| 0.60 | 1,803 | 35 | 87.6% | 86.0% | 85.3% |
| 0.70 | 1,414 | 31 | 91.3% | 89.6% | 88.6% |
| 0.80 | 1,093 | 28 | 93.8% | 91.4% | 89.7% |
| 0.85 | 949 | 26 | 94.2% | 91.7% | 90.2% |
| 0.90 | 773 | 25 | 95.7% | 93.7% | 92.5% |
| 0.93 | 527 | 23 | 95.8% | 93.1% | 91.1% |
| 0.95 | 394 | 19 | 96.2% | 93.5% | 91.6% |
| 0.97 | 229 | 15 | 99.6% | 97.9% | 96.8% |
| 0.99 | 122 | 10 | 100.0% | 74.1% | 58.9% |

| target | lowest threshold that proves it (all ten) | places left |
|---:|---:|---:|
| 90% | 0.85 | 35% |
| 95% | 0.97 | 8% |
| 98% | not reached | — |
| 99% | not reached | — |

### Unknown words (the letters, bank words held out)

| threshold | places | units | accuracy | 95 % sure of | 95 % sure, all ten |
|---:|---:|---:|---:|---:|---:|
| 0.50 | 3,073 | 3,073 | 73.5% | 72.2% | 71.4% |
| 0.60 | 2,448 | 2,448 | 79.1% | 77.7% | 76.9% |
| 0.70 | 1,859 | 1,859 | 84.2% | 82.7% | 81.9% |
| 0.80 | 1,425 | 1,425 | 88.6% | 87.1% | 86.2% |
| 0.85 | 1,209 | 1,209 | 90.2% | 88.6% | 87.7% |
| 0.90 | 980 | 980 | 90.9% | 89.3% | 88.3% |
| 0.93 | 823 | 823 | 92.3% | 90.6% | 89.6% |
| 0.95 | 722 | 722 | 93.2% | 91.5% | 90.4% |
| 0.97 | 596 | 596 | 93.6% | 91.7% | 90.6% |
| 0.99 | 448 | 448 | 94.6% | 92.5% | 91.3% |

| target | lowest threshold that proves it (all ten) | places left |
|---:|---:|---:|
| 90% | 0.95 | 13% |
| 95% | not reached | — |
| 98% | not reached | — |
| 99% | not reached | — |

### One threshold set beforehand: 0.70, 99.9% sure

Tested once, so no correction for searching is needed.

- Several readings: at least 88.0% right.
- Unknown words: at least 81.4% right.

**100 % cannot be proven by any test.** With every answer right the bound
is alpha^(1/n); at 99.9% certainty 688 right answers in a row prove 99 %, 6,905 prove 99.9 %.
A text without a single error needs a person to read every word.
