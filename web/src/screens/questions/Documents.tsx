/**
 * The way into a document to write in, at the top of the questions.
 *
 * Some of what we ask the linguist is one running text with tables and answer
 * boxes, and it opens full screen at an address of its own
 * (`screens/document`). Here it is one line: what it is, and when it was last
 * written in.
 *
 * **It never stands in the way of the questions.** While the list is on its
 * way, or when it cannot be had, there is nothing here; the questions below
 * say what is wrong with the connection, once.
 */

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { documents, type Summary } from "../../api/documents";
import { kept } from "../document/saving/copies";
import { when } from "../document/when";
import styles from "./Documents.module.css";

export function Documents() {
  const [all, setAll] = useState<Summary[]>([]);

  useEffect(() => {
    const stop = new AbortController();
    documents(stop.signal)
      .then((found) => setAll(found.documents ?? []))
      .catch(() => {
        // The questions below say so.
      });
    return () => stop.abort();
  }, []);

  if (!all.length) return null;
  return (
    <ul className={styles.list} aria-label="سندها">
      {all.map((one) => (
        <li key={one.slug}>
          {/* A whole page load, not a step inside the app: a page left open
              since before a deploy would ask for an editor that is gone. */}
          <Link
            className={styles.document}
            to={`/questions/document/${one.slug}`}
            reloadDocument
          >
            <span className={styles.name}>
              <span className={styles.title}>{one.title_fa}</span>
              {one.line_fa ? <span className={styles.line}>{one.line_fa}</span> : null}
              <span className={styles.saved}>
                {one.written_in
                  ? `آخرین ذخیره: ${when(one.saved_at)}`
                  : "هنوز چیزی در آن نوشته نشده است"}
              </span>
              {kept(one.slug).length ? (
                <span className={styles.unsaved}>
                  در این مرورگر نوشته‌ای هست که هنوز ذخیره نشده؛ با باز کردن سند ذخیره می‌شود.
                </span>
              ) : null}
            </span>
            <span className={styles.open}>باز کردن و نوشتن</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
