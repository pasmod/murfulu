/**
 * Where the Latin runs are in a Persian sentence — see {@link Mixed} in
 * `Mixed.tsx` for why they have to be set apart.
 */

// With the modifier letters Behnevis writes for ع and ء (ˈ, ʿ).
const LETTER = "A-Za-z\\u00C0-\\u024F\\u1E00-\\u1EFF\\u02B0-\\u02FF";
const WORD = `[-‒]?[${LETTER}][${LETTER}0-9'’]*(?:[-‒][${LETTER}0-9]+)*[-‒]?`;
/**
 * Words joined by spaces, and by the Latin punctuation of a quoted Behnevis
 * sentence — «Be man begu, Tanhāyi čegune ast.» — so its comma and full stop
 * stay inside the island; cut there, they took the Persian order and the
 * sentence read backwards (raised 2026-12-03 on the questions screen). A
 * full stop after the last word belongs to the Latin only where a closing
 * quote, a bracket or the end of the text follows; otherwise it is the
 * Persian sentence's own. A Persian comma «،» always ends the run. An
 * ellipsis after the last word, as in a cut-off reading «alakāzamin
 * olloqiza …», follows the same rule; left outside, it stood before the
 * words at phone width (question L66, 2026-12-03). An ellipsis between two
 * Latin words, a reading cut in its middle («Qāl alle azzkre … almhsanin»),
 * joins them like a space: cut there, the end stood before the start.
 */
const RUN = new RegExp(
  `${WORD}(?:[ ,.;:!?…]+${WORD})*(?:(?: ?…|[.!?]+)(?=[»)"”]|$))?`,
  "g",
);

/** The sentence split into Persian text and Latin runs, in reading order. */
export function splitLatin(text: string): { latin: boolean; text: string }[] {
  const parts: { latin: boolean; text: string }[] = [];
  let at = 0;
  for (const found of text.matchAll(RUN)) {
    const start = found.index ?? 0;
    if (start > at) parts.push({ latin: false, text: text.slice(at, start) });
    parts.push({ latin: true, text: found[0] });
    at = start + found[0].length;
  }
  if (at < text.length) parts.push({ latin: false, text: text.slice(at) });
  return parts;
}
