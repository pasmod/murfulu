/**
 * The Daneshnameh sample: Persian, a machine's Latin, and the program's.
 *
 * Ten pages of «دانشنامهٔ علائی» came with «نسخه ۲» (2026-12-10), each with
 * a Latin version made with an AI model. This screen sets the program's own
 * Behnevis beside it, paragraph by paragraph in three columns (one under
 * another on a phone), and sorts every difference by what decides it: a
 * writing rule of the book, with the number «نسخه ۲» gives it and which side
 * follows it where the rule alone settles that; a question to the linguist;
 * or the word's reading, which no writing rule decides.
 *
 * **The Latin is not a reference**, and the screen says so before any
 * number: it is a second reading, made by a machine. The headline counts how
 * often the two agree, not how often the program is right.
 *
 * A marked word is underlined, and the line's style says the verdict, so
 * colour is never the only sign; the kind's name is in its title and in the
 * list of differences under each paragraph.
 */

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { ApiError } from "../../api/client";
import {
  secondReading,
  type ComparedParagraph,
  type DifferenceKind,
  type SecondReading,
  type Side,
} from "../../api/secondReading";
import { Latin } from "../../text/Latin";
import { Num } from "../../text/Num";
import { persianDigits } from "../../text/numbers";
import { Waiting } from "../../text/Waiting";
import { SCREENS } from "../../shell/screens";
import styles from "./Compare.module.css";

const SCREEN = SCREENS.find((one) => one.path === "/texts/compare")!;

/** Who follows the rule, as the reader is told. */
const SIDE: Record<Side, string> = {
  ai: "نسخهٔ هوش مصنوعی از دستور پیروی می‌کند",
  ours: "برنامه از دستور پیروی می‌کند",
  open: "دستور روشن است؛ درستی به خوانش واژه بستگی دارد",
  none: "دستور نوشتن در آن داوری نمی‌کند",
};

/** A share in Persian digits, one decimal, with the Persian decimal sign. */
function percent(part: number, whole: number): string {
  return persianDigits((whole ? (100 * part) / whole : 0).toFixed(1)).replace(".", "٫");
}

export function Compare() {
  const [found, setFound] = useState<SecondReading | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    document.title = `${SCREEN.title} — مورفولو`;
  }, []);

  useEffect(() => {
    const stop = new AbortController();
    secondReading(stop.signal)
      .then(setFound)
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        setError(
          reason instanceof ApiError ? reason : new ApiError("unreachable", 0, String(reason)),
        );
      });
    return () => stop.abort();
  }, []);

  return (
    <article className={styles.screen}>
      <h1>{SCREEN.title}</h1>
      <p className={styles.purpose}>{SCREEN.purpose}</p>
      {error ? (
        <p className={styles.trouble} role="status">
          {error.status === 503
            ? "مدل بهنویس در دسترس نیست، پس برنامه نمی‌تواند این صفحه‌ها را بنویسد."
            : "نتوانستیم سنجش را بیاوریم. کمی بعد دوباره امتحان کنید."}
        </p>
      ) : !found ? (
        <Waiting />
      ) : (
        <Found found={found} />
      )}
    </article>
  );
}

/** The comparison, once it has come. */
function Found({ found }: { found: SecondReading }) {
  const kinds = new Map(found.kinds.map((kind) => [kind.key, kind]));
  const { words = 0, same = 0 } = found.totals;
  const counted = found.kinds
    .map((kind) => ({ kind, n: found.totals[kind.key] ?? 0 }))
    .filter(({ n }) => n > 0)
    .sort((a, b) => b.n - a.n);

  return (
    <>
      <section className={styles.card} aria-labelledby="headline">
        <h2 id="headline" className={styles.title}>
          ده صفحه از دانشنامهٔ علائی، با بهنویسِ برنامه
        </h2>
        <p className={styles.caveat}>
          <strong>نسخهٔ هوش مصنوعی مرجع نیست.</strong> آن را ماشین نوشته است، نه زبان‌شناس، و
          اینجا تنها خوانش دومی است در کنار خوانش برنامه. جایی که دو نسخه یکی نیستند،
          دستورهای بهنویسی فارسی (نسخهٔ ۲) داوری می‌کنند، نه این نسخه؛ و واژه‌ای که هر دو یکسان
          نوشته‌اند نیز ممکن است در هر دو نادرست باشد.
        </p>
        <p className={styles.headline}>
          برنامه <Num value={same} /> واژه از <Num value={words} /> واژهٔ نسخهٔ هوش مصنوعی را
          همان‌گونه می‌نویسد ({percent(same, words)}٪). این شمار می‌گوید دو نسخه چند بار
          همداستان‌اند، نه اینکه برنامه چند بار درست می‌نویسد.
        </p>
      </section>

      <section className={styles.card} aria-labelledby="kinds">
        <h2 id="kinds" className={styles.title}>
          تفاوت‌ها، بر پایهٔ آنچه در آن‌ها داوری می‌کند
        </h2>
        <p className={styles.note}>
          در دو ستون لاتین زیر هر واژه‌ای که دو نسخه در آن یکی نیستند خط کشیده شده است: خط پر
          جایی که دستور به سود یکی از دو نسخه داوری می‌کند، خط نقطه‌چین جایی که درستی به خوانش
          بستگی دارد، و خط بریده جایی که دستور نوشتن در آن داوری نمی‌کند.
        </p>
        <ul className={styles.kinds}>
          {counted.map(({ kind, n }) => (
            <li key={kind.key} className={styles.kind}>
              <p className={styles.kindHead}>
                <span className={`${styles.sample} ${styles[kind.side]}`}>{kind.label_fa}</span>
                <span className={styles.count}>
                  <Num value={n} /> واژه
                </span>
              </p>
              <p className={styles.kindRule}>
                <Decides kind={kind} />
              </p>
              <p className={styles.note}>{kind.what_fa}</p>
            </li>
          ))}
        </ul>
      </section>

      {found.pages.map((page) => (
        <section key={page.page} className={styles.card} aria-labelledby={`page-${page.page}`}>
          <h2 id={`page-${page.page}`} className={styles.title}>
            صفحهٔ <Num value={page.page} />
          </h2>
          {page.paragraphs.map((paragraph, k) => (
            <Paragraph key={k} paragraph={paragraph} kinds={kinds} />
          ))}
        </section>
      ))}
    </>
  );
}

/** What decides a kind: its rule, its question, and who follows it. */
function Decides({ kind }: { kind: DifferenceKind }) {
  return (
    <>
      {kind.rule ? <>دستور {persianDigits(kind.rule)}</> : null}
      {kind.rule && kind.question ? "، " : null}
      {kind.question ? (
        <Link to="/questions">
          پرسش <Latin>{kind.question}</Latin>
        </Link>
      ) : null}
      {kind.rule || kind.question ? " · " : null}
      {SIDE[kind.side]}
    </>
  );
}

function Paragraph({
  paragraph,
  kinds,
}: {
  paragraph: ComparedParagraph;
  kinds: Map<string, DifferenceKind>;
}) {
  return (
    <article className={styles.paragraph}>
      <div className={styles.columns}>
        <div className={styles.column}>
          <p className={styles.caption}>متن فارسی</p>
          <p className={styles.persian}>{paragraph.fa}</p>
        </div>
        <div className={styles.column}>
          <p className={styles.caption}>نسخهٔ هوش مصنوعی</p>
          <Tokens tokens={paragraph.ai_tokens} kinds={kinds} />
        </div>
        <div className={styles.column}>
          <p className={styles.caption}>برنامه</p>
          <Tokens tokens={paragraph.ours_tokens} kinds={kinds} />
        </div>
      </div>
      {paragraph.differences.length ? (
        <details className={styles.differences}>
          <summary>
            <Num value={paragraph.differences.length} /> تفاوت (نسخهٔ هوش مصنوعی در برابر برنامه)
          </summary>
          <ul className={styles.list}>
            {paragraph.differences.map((one, k) => {
              const kind = kinds.get(one.kind);
              return (
                <li key={k} className={styles.row}>
                  <span>
                    <Latin>{one.ai}</Latin>
                    <span className={styles.versus}> در برابر </span>
                    <Latin>{one.ours}</Latin>
                  </span>
                  <span className={styles.rowKind}>
                    {kind ? (
                      <>
                        {kind.label_fa}
                        {kind.rule ? <> · دستور {persianDigits(kind.rule)}</> : null}
                        {kind.question ? (
                          <>
                            {" · پرسش "}
                            <Latin>{kind.question}</Latin>
                          </>
                        ) : null}
                      </>
                    ) : (
                      one.kind
                    )}
                  </span>
                </li>
              );
            })}
          </ul>
        </details>
      ) : null}
    </article>
  );
}

/** A Latin line, each differing word underlined by its verdict. */
function Tokens({
  tokens,
  kinds,
}: {
  tokens: [string, string | null][];
  kinds: Map<string, DifferenceKind>;
}) {
  return (
    <p className={styles.latin} dir="ltr" lang="fa-Latn">
      {tokens.map(([token, key], k) => {
        const kind = key ? kinds.get(key) : undefined;
        return (
          <span key={k}>
            {k ? " " : null}
            {kind ? (
              <mark className={`${styles.mark} ${styles[kind.side]}`} title={kind.label_fa}>
                {token}
              </mark>
            ) : (
              token
            )}
          </span>
        );
      })}
    </p>
  );
}
