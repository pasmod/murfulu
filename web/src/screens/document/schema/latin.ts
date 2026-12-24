/**
 * Lines of Persian with Latin in them: which stretches are Latin, and which
 * way a line runs.
 *
 * **Worked out from the letters, never stored.** The writer types; the screen
 * finds the Latin and sets it left to right in the Latin face. Nothing is
 * marked, so nothing has to be unmarked when a word is changed.
 *
 * The twin of `src/murfulu/documents/text.py`. The cases both must agree on
 * are in `tests/document_lines.json`, and `latin.test.ts` reads them.
 */

const LETTER = "A-Za-z\\u00c0-\\u00d6\\u00d8-\\u00f6\\u00f8-\\u024f\\u1e00-\\u1eff";
/** Accents, the ˈ and ʼ of Behnevis: part of a word, never the start of one. */
const PART = `${LETTER}\\u0300-\\u036f\\u02b0-\\u02ff'\\u2019`;
/** Except ˈ, which can stand first. */
const WORD = `\\u02c8?[${LETTER}][${PART}0-9]*`;

/**
 * One Latin stretch: words with the spaces, commas, hyphens and slashes
 * between them, and the hyphen that makes -ār a suffix or nā- a prefix.
 *
 * Python says with a look-behind that the hyphen before counts only where no
 * letter or digit stands before it. An iPad from before 2023 cannot read a
 * look-behind and would not open the page, so that half is `latinStretches`.
 */
const LATIN = new RegExp(
  `-?${WORD}(?:(?:, | - | |-|\\u2013|/)${WORD})*(?:-(?![\\p{L}\\p{N}_]))?`,
  "gu",
);
const WORD_ENDS = /[\p{L}\p{N}_]$/u;
const LATIN_LETTER = new RegExp(`[${LETTER}]`, "g");
const PERSIAN_LETTER = /[\u0620-\u064a\u066e-\u06d3\u06fa-\u06ff\u0750-\u077f]/g;

/** The marks that steer direction and draw nothing; see the Python twin. */
const CONTROLS = /[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/g;

export function withoutControls(text: string): string {
  return text.replace(CONTROLS, "");
}

export interface Stretch {
  from: number;
  to: number;
}

/** Where the Latin stretches of a line are. */
export function latinStretches(text: string): Stretch[] {
  return [...text.matchAll(LATIN)].map((found) => {
    const joined = found[0].startsWith("-") && WORD_ENDS.test(text.slice(0, found.index));
    return {
      from: found.index + (joined ? 1 : 0),
      to: found.index + found[0].length,
    };
  });
}

/**
 * Which way a line runs when nobody said: `ltr` for a Latin line.
 *
 * A line is Latin when it has Latin letters and no Persian ones, or when it
 * starts in Latin and the Persian is a word here and there. A line with no
 * letters yet is Persian: that is what will be written in it.
 */
export function directionOf(text: string): "rtl" | "ltr" {
  const latin = text.match(LATIN_LETTER)?.length ?? 0;
  const persian = text.match(PERSIAN_LETTER)?.length ?? 0;
  if (!latin) return "rtl";
  if (!persian) return "ltr";
  const startsLatin = text.search(LATIN_LETTER) < text.search(PERSIAN_LETTER);
  return startsLatin && latin > 8 * persian ? "ltr" : "rtl";
}
