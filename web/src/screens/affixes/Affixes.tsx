/**
 * Affixes by meaning — the screen the project started from.
 *
 * A writer arrives with a meaning and leaves with an affix. So the meaning is
 * what is large on the page, and the affixes sit under it; the reverse would
 * be a grammar book with the index at the back, which is the thing this is
 * meant to replace.
 *
 * **Every Persian word here comes from the rule pack.** The gloss, the affix's
 * Persian spelling and the examples are all transcribed from the source
 * grammar. Nothing on this screen is written by a component.
 *
 * **The affixes the source says nothing about are shown, separately.**
 * Measured: 81 of 189. Hiding them would leave a reader believing the
 * inventory is complete; mixing them in would let them believe those affixes
 * had been checked and found meaningless.
 *
 * **And nineteen of those eighty-one are not affixes at all** — ten
 * compounding templates, six slots, three zero-derivations. Twelve of them
 * have a dash where the affix goes, because the source writes a dash: a
 * template joins two words with nothing between them. Rendered straight, that
 * was twelve identical blank chips in a row on a screen called *affixes*.
 * They are not dropped — a reader would then take the inventory for affixes
 * only — but they are shown as what they are, with their example, which is
 * the one readable thing about a rule whose affix is nothing.
 */

import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import {
  affixes as fetchAffixes,
  type AffixEntry,
  type Affixes as Data,
  type Meaning,
} from "../../api/affixes";
import { ApiError } from "../../api/client";
import { Latin } from "../../text/Latin";
import { RuleNumber } from "../../text/RuleNumber";
import { Num } from "../../text/Num";
import { Waiting } from "../../text/Waiting";
import { SCREENS } from "../../shell/screens";
import { type Suggestion, Suggest } from "../../suggest/Suggest";
import styles from "./Affixes.module.css";
import { MeaningCard } from "./MeaningCard";

const SCREEN = SCREENS.find((one) => one.path === "/affixes")!;

/**
 * The three kinds that put something in front of, after, or inside a word.
 * Everything else in the pack builds without an affix.
 */
const AFFIXING = new Set(["suffix", "prefix", "infix"]);

/** Meanings offered under the box at once. There are 42 in all. */
const SUGGESTED = 8;

type MeaningItem = Suggestion;

function isAffix(rule: AffixEntry): boolean {
  return AFFIXING.has(rule.kind);
}

export function Affixes() {
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    document.title = `${SCREEN.title} — مورفولو`;
    const stop = new AbortController();
    fetchAffixes(undefined, stop.signal)
      .then(setData)
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        setError(
          reason instanceof ApiError
            ? reason
            : new ApiError("unreachable", 0, String(reason)),
        );
      });
    return () => stop.abort();
  }, []);

  // Two lists out of the one the API sends, split on what a rule *is*: the
  // affixes the source records no meaning for, and the rules that build with
  // no affix at all. Both are shown; neither is counted as the other.
  const silent = useMemo(
    () => (data?.without_a_meaning ?? []).filter(isAffix),
    [data],
  );
  const joined = useMemo(
    () => (data?.without_a_meaning ?? []).filter((one) => !isAffix(one)),
    [data],
  );

  /** The meanings whose name starts with the letters, then those holding them. */
  const meanings = useCallback(
    (text: string): MeaningItem[] => {
      const wanted = text.trim().toLowerCase();
      const name = (meaning: Meaning) => meaning.gloss_fa ?? meaning.tag;
      const rank = (meaning: Meaning) => {
        if (name(meaning).startsWith(wanted)) return 0;
        if (name(meaning).includes(wanted)) return 1;
        if (meaning.tag.toLowerCase().includes(wanted)) return 2;
        return meaning.affixes.some((one) => one.affix.includes(wanted)) ? 3 : null;
      };
      return (data?.meanings ?? [])
        .map((meaning) => ({ meaning, at: rank(meaning) }))
        .filter((one): one is { meaning: Meaning; at: number } => one.at !== null)
        .sort((a, b) => a.at - b.at)
        .slice(0, SUGGESTED)
        .map(({ meaning }) => ({
          key: meaning.tag,
          text: name(meaning),
          view: (
            <>
              <span className={styles.offerName}>{name(meaning)}</span>
              <span className={styles.offerAffixes}>
                {meaning.affixes.slice(0, 3).map((one, at) => (
                  <span key={one.rule_id}>
                    {at > 0 ? "، " : null}
                    <Latin affix>{one.affix}</Latin>
                  </span>
                ))}
              </span>
              <span className={styles.offerCount}>
                <Num value={meaning.affixes.length} /> وند
              </span>
            </>
          ),
        }));
    },
    [data],
  );

  const shown = useMemo(() => {
    if (!data) return [];
    const wanted = filter.trim();
    if (!wanted) return data.meanings;
    return data.meanings.filter(
      (meaning) =>
        (meaning.gloss_fa ?? "").includes(wanted) ||
        meaning.tag.toLowerCase().includes(wanted.toLowerCase()) ||
        meaning.affixes.some((one) => one.affix.includes(wanted)),
    );
  }, [data, filter]);

  /**
   * The meanings offered as buttons, because the box cannot be guessed.
   *
   * A `type="search"` box with a placeholder says *type anything*, and the
   * vocabulary it accepts is a closed set of 42 words transcribed from the
   * source grammar — a reader who types «مکان» gets nothing and learns
   * nothing. Reported by the project lead on 2026-08-18. So the set is on the
   * screen: the richest handful as buttons, and every one of the 42 offered
   * under the box while typing. Both are read off the API; no meaning is
   * written here.
   *
   * The list under the box was the browser's own `datalist` until 2026-11-14,
   * when every search box came to suggest the same way: a `datalist` cannot
   * be moved through with the keys the other boxes answer to, shows nothing
   * on some phones, and could not say how many affixes a meaning holds.
   */
  const suggested = useMemo(() => {
    const all = [...(data?.meanings ?? [])];
    all.sort((a, b) => b.affixes.length - a.affixes.length);
    return all.slice(0, 6);
  }, [data]);

  return (
    <article className={styles.screen}>
      <h1>{SCREEN.title}</h1>
      <p className={styles.purpose}>{SCREEN.purpose}</p>

      {error ? (
        <p className={styles.trouble} role="status">
          نتوانستیم دستورها را بیاوریم. کمی بعد دوباره امتحان کنید.
        </p>
      ) : null}

      {!data && !error ? <Waiting /> : null}

      {data ? (
        <>
          <label className={styles.filterLabel} htmlFor="meaning">
            دنبال یک معنا بگردید
          </label>
          <Suggest
            id="meaning"
            className={styles.filter}
            boxClassName={styles.filterBox}
            type="search"
            dir="auto"
            placeholder="جا"
            value={filter}
            onChange={setFilter}
            source={meanings}
            listLabel="معناها"
            onPick={(one) => setFilter(one.text)}
          />

          {/* The buttons carry how many affixes each meaning holds: a reader
              choosing between «جا» and «ابزار» is choosing between 6 and 1,
              and that is the only thing distinguishing them before the click. */}
          <p className={styles.suggests}>
            <span className={styles.suggestsSays}>برای نمونه:</span>
            {suggested.map((meaning) => (
              <button
                key={meaning.tag}
                type="button"
                className={styles.suggest}
                aria-pressed={filter.trim() === (meaning.gloss_fa ?? meaning.tag)}
                onClick={() => setFilter(meaning.gloss_fa ?? meaning.tag)}
              >
                {meaning.gloss_fa ?? meaning.tag}
                <span className={styles.suggestCount}>
                  <Num value={meaning.affixes.length} />
                </span>
              </button>
            ))}
            {filter.trim() ? (
              <button
                type="button"
                className={styles.suggest}
                onClick={() => setFilter("")}
              >
                همهٔ معناها
              </button>
            ) : null}
          </p>

          <p className={styles.total} role="status">
            <Num value={shown.length} /> معنا از <Num value={data.count} /> معنا.
          </p>

          <ul className={styles.meanings}>
            {shown.map((meaning) => (
              <MeaningCard key={meaning.tag} meaning={meaning} />
            ))}
          </ul>

          {silent.length > 0 ? (
            <section className={styles.silent} aria-labelledby="silent">
              <h2 id="silent" className={styles.silentTitle}>
                وندهایی که دستورنامه معنایی برایشان ننوشته است
              </h2>
              <p className={styles.silentNote}>
                <Num value={silent.length} /> وند. این وندها بی‌معنا نیستند؛ فقط
                دستورنامه دربارهٔ معنایشان چیزی نگفته است.
              </p>
              <ul className={styles.silentList}>
                {silent.map((one) => (
                  <li key={one.rule_id}>
                    <Latin affix>{one.affix}</Latin>
                    {one.affix_fa ? (
                      <span className={styles.fa}>{one.affix_fa}</span>
                    ) : null}
                  </li>
                ))}
              </ul>
            </section>
          ) : null}

          {/* The rules that make a word out of no affix at all. On an affixes
              screen they used to be a row of blank chips, because the source
              writes a dash where a template's affix would go — and a dash is
              the honest answer, since a template joins two words with nothing
              between them. Shown here by what they build instead: the rule
              and its example, both followable. */}
          {joined.length > 0 ? (
            <section className={styles.silent} aria-labelledby="joined">
              <h2 id="joined" className={styles.silentTitle}>
                دستورهایی که وندی ندارند
              </h2>
              <p className={styles.silentNote}>
                <Num value={joined.length} /> دستور. این‌ها با وند واژه
                نمی‌سازند: یا دو واژه را به هم می‌چسبانند، یا بی‌آنکه چیزی اضافه
                کنند، گونهٔ واژه را عوض می‌کنند. نمونه‌هایشان بهتر از هر توضیحی
                نشان می‌دهند چه می‌کنند.
              </p>
              <ul className={styles.joinedList}>
                {joined.map((one) => (
                  <li key={one.rule_id} className={styles.joinedItem}>
                    <Link className={styles.rule} to={`/rules?rule=${one.rule_id}`}>
                      <RuleNumber id={one.rule_id} />
                    </Link>
                    {one.examples.length > 0 ? (
                      <span className={styles.examples}>
                        {one.examples.slice(0, 3).map((example) => (
                          <Latin key={example}>{example}</Latin>
                        ))}
                      </span>
                    ) : (
                      <span className={styles.noExample}>نمونه‌ای ثبت نشده</span>
                    )}
                  </li>
                ))}
              </ul>
            </section>
          ) : null}
        </>
      ) : null}
    </article>
  );
}
