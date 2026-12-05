/**
 * A Dehkhoda definition as karbon holds it, saying so when it was cut.
 *
 * **karbon keeps only the first 200 characters of a definition.** In the
 * lexicon snapshot of 2026-11-11, 19,311 of the 57,211 definitions (33.8%)
 * stop there, usually mid-sentence. A «…» alone was the only sign, and a
 * reader could take it for the dictionary's own punctuation — or, on the
 * reading panel, there was no sign at all. The linguist's answer L10c
 * (2026-12-05): the base meaning comes from Dehkhoda, and a cut one is marked
 * honestly. So a cut definition ends in «…» **and** a line saying the rest is
 * in Dehkhoda and the app holds only its opening.
 *
 * *truncated* is karbon's own flag where the API sends it; without it the
 * length decides, which in that snapshot agrees with the flag on every row.
 */

import { LEXICON, wasCut } from "./lexicon";
import styles from "./Definition.module.css";

/** What the line under a cut definition says. */
export const CUT_NOTE = `دنبالهٔ این تعریف در دهخدا هست؛ ${LEXICON} تنها ۲۰۰ نویسهٔ نخست آن را نگه داشته است.`;

export function isCut(text: string, truncated?: boolean | null): boolean {
  return truncated ?? wasCut(text);
}

export function DefinitionText({
  text,
  truncated,
}: {
  text: string;
  /** karbon's flag, if the API sent it. */
  truncated?: boolean | null;
}): React.ReactElement {
  const cut = isCut(text, truncated);
  return (
    <>
      {text}
      {cut ? (
        <>
          …
          <span className={styles.cut} data-cut="true">
            {CUT_NOTE}
          </span>
        </>
      ) : null}
    </>
  );
}
