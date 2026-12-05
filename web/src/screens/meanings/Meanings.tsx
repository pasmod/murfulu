/**
 * The meaning sentences, and the place the linguist decides on each.
 *
 * His answers of 2026-12-05: a sentence belongs to a rule and a rule with
 * several meanings has several (L10); we draft them, he accepts, corrects or
 * sets each aside, and **only what he accepted is shown to a reader** (L10b).
 * Until he decides, the build screen says nothing about what a word means.
 *
 * **A list, not one card at a time.** The questions screen pages because each
 * question is several paragraphs; a sentence is one line, there are about 220
 * of them, and the work is reading down the list deciding each. A filter by
 * state and a search box find the rest.
 *
 * **A decided sentence stays where it was.** Accept one while looking at the
 * waiting ones and the filter would drop it at once, taking the decision just
 * made off the screen before it could be read back — the same thing the
 * questions screen guards against.
 *
 * **Each sentence shows its examples** (the project lead, 2026-12-05, after
 * eight samples: «آره، همه را»): the words, one line each on what they mean,
 * and where they come from — his table, the corpus with its counts, Dehkhoda
 * — so he judges the sentence with the words it describes. He decides on
 * both together: «درست کردن» lets him reword each explanation or drop an
 * example. Nothing on this screen is hidden.
 */

import { useCallback, useEffect, useMemo, useState } from "react";

import { ApiError } from "../../api/client";
import {
  decide,
  meanings as fetchMeanings,
  type Action,
  type Counts,
  type Example,
  type Sentence,
  type SentenceState,
  type Sentences,
} from "../../api/meanings";
import { Latin } from "../../text/Latin";
import { Mixed } from "../../text/Mixed";
import { Num } from "../../text/Num";
import { RuleNumber } from "../../text/RuleNumber";
import { Waiting } from "../../text/Waiting";
import { SCREENS } from "../../shell/screens";
import styles from "./Meanings.module.css";

const SCREEN = SCREENS.find((one) => one.path === "/meanings")!;

/** The boxes at the top, which are also the filter. */
const TALLIES: { state: SentenceState; label: string }[] = [
  { state: "draft", label: "در انتظار تصمیم" },
  { state: "accepted", label: "پذیرفته" },
  { state: "rejected", label: "کنار گذاشته" },
];

/** What a placeholder stands for, said where the sentence is read. */
const PLACEHOLDER_SAYS: Record<string, string> = {
  "{پایه}": "پایه",
  "{معنای پایه}": "معنای پایه",
  "{کارواژه}": "کارواژه",
  "{می\u200cکند}": "می\u200cکند",
};

/**
 * A sentence with its placeholders set apart.
 *
 * «{پایه}» read as raw braces looks like a fault; set as a marked word it
 * reads as what it is, the place the base word goes.
 */
export function Template({ text }: { text: string }): React.ReactElement {
  const parts = text.split(/(\{[^{}]*\})/);
  return (
    <>
      {parts.map((part, at) =>
        PLACEHOLDER_SAYS[part] ? (
          <span key={at} className={styles.slot} data-slot={part}>
            {PLACEHOLDER_SAYS[part]}
          </span>
        ) : (
          // A fixed string split once; the index is stable for its lifetime.
          <span key={at}>{part}</span>
        ),
      )}
    </>
  );
}

function trouble(failed: unknown): string {
  if (failed instanceof ApiError && failed.trouble === "not-allowed") {
    return "با این حساب نمی‌توانید تصمیم بگیرید.";
  }
  if (failed instanceof ApiError && failed.status === 409) {
    return "این جمله یا نمونه‌هایش پس از باز شدن صفحه تغییر کرده است. صفحه را دوباره باز کنید تا نوشتهٔ تازه را ببینید، سپس تصمیم بگیرید.";
  }
  return failed instanceof Error ? failed.message : String(failed);
}

/** How often the corpus has a spelling, said as the samples say it. */
function counted(counts: Counts): React.ReactElement {
  return (
    <>
      <Num value={counts.count} /> بار در <Num value={counts.texts} /> متن از{" "}
      <Num value={counts.authors} /> پدیدآورنده
    </>
  );
}

/** Where an example comes from: his table, the corpus, Dehkhoda. */
export function Source({ example }: { example: Example }): React.ReactElement {
  const parts: React.ReactNode[] = [];
  if (example.table) parts.push("جدول ۲ دسامبر");
  const others = (example.also ?? []).filter((other) => other.corpus);
  parts.push(
    <>
      {example.corpus ? (
        <>
          پیکره: {counted(example.corpus)}
          {example.count_note_fa ? <>، {example.count_note_fa}</> : null}
        </>
      ) : (
        "در پیکره به این املا دیده نشد"
      )}
      {others.map((other) => (
        <span key={other.fa}>
          {" "}
          (و «{other.fa}» <Num value={other.corpus!.count} /> بار)
        </span>
      ))}
    </>,
  );
  if (example.dehkhoda !== null) {
    parts.push(example.dehkhoda ? "دهخدا دارد" : "دهخدا این املا را ندارد");
  }
  return (
    <span className={styles.source}>
      {parts.map((part, at) => (
        // A fixed list built once per render; the index is its identity.
        <span key={at}>
          {at ? " · " : null}
          {part}
        </span>
      ))}
    </span>
  );
}

/** A sentence's examples: each word, what it means, and its source. */
export function Examples({
  examples,
  note,
}: {
  examples: Example[];
  note: string | null;
}): React.ReactElement | null {
  if (!examples.length && !note) return null;
  return (
    <div className={styles.exampleBox}>
      {examples.length ? (
        <ul className={styles.exampleList}>
          {examples.map((one) => (
            <li
              key={`${one.fa}|${one.latin}`}
              className={styles.example}
              data-fits={one.fits ? undefined : "no"}
            >
              <span className={styles.word}>{one.fa}</span>{" "}
              <Latin className={styles.latin}>{one.latin}</Latin>
              {one.fits ? null : (
                <span className={styles.misfit}>
                  جمله بر این نمونه نمی‌نشیند
                </span>
              )}
              <span className={styles.gloss}>{one.gloss_fa}</span>
              <Source example={one} />
            </li>
          ))}
        </ul>
      ) : null}
      {note ? <p className={styles.exampleNote}>{note}</p> : null}
    </div>
  );
}

/** The latest decision, said in a line. */
function Decided({
  sentence,
}: {
  sentence: Sentence;
}): React.ReactElement | null {
  const last = sentence.decisions.at(-1);
  if (!last) return null;
  const said =
    last.action === "accept"
      ? "پذیرفتید."
      : last.action === "correct"
        ? "با این نوشته پذیرفتید:"
        : "کنار گذاشتید.";
  return (
    <div className={styles.decided} data-action={last.action}>
      <p>{said}</p>
      {last.action === "correct" && sentence.text_fa ? (
        <p className={styles.sentence}>
          <Template text={sentence.text_fa} />
        </p>
      ) : null}
      {/* His version of the examples belongs with his wording; the draft's
          stay under the draft, so «پذیرفتن» accepts exactly what it shows. */}
      {last.action === "correct" && sentence.accepted_examples ? (
        <Examples examples={sentence.accepted_examples} note={null} />
      ) : null}
      {last.note_fa ? (
        <p className={styles.note}>یادداشت: {last.note_fa}</p>
      ) : null}
    </div>
  );
}

export function Card({
  sentence,
  mayDecide,
  onDecided,
}: {
  sentence: Sentence;
  mayDecide: boolean;
  onDecided: (changed: Sentence) => void;
}): React.ReactElement {
  const [writing, setWriting] = useState(false);
  const [text, setText] = useState(sentence.text_fa ?? sentence.draft_fa);
  // His version of each example while he corrects: the explanation he
  // writes, or null for one he drops. Starts from what stands now.
  const standing = sentence.accepted_examples ?? sentence.examples;
  const [glosses, setGlosses] = useState<(string | null)[]>(() =>
    sentence.examples.map(
      (one) =>
        standing.find((kept) => kept.fa === one.fa && kept.latin === one.latin)
          ?.gloss_fa ?? null,
    ),
  );
  const [note, setNote] = useState("");
  const [noting, setNoting] = useState(false);
  const [sending, setSending] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const rule = sentence.rule;
  // A decision already standing is not offered again: accepting the draft
  // twice, or setting aside what is already set aside, would only add a row.
  // A correction may keep the wording and change only the examples, so what
  // counts is how he decided, not whether the text equals the draft.
  const acceptedAsDrafted =
    sentence.state === "accepted" &&
    sentence.decisions.at(-1)?.action === "accept";
  const setAside = sentence.state === "rejected";

  async function send(action: Action): Promise<void> {
    if (sending) return;
    if (action === "correct" && !text.trim()) {
      setFailed("نوشتهٔ تازه خالی است.");
      return;
    }
    if (
      action === "correct" &&
      glosses.some((gloss) => gloss !== null && !gloss.trim())
    ) {
      setFailed(
        "توضیح یکی از نمونه‌ها خالی است. آن را بنویسید یا نمونه را بردارید.",
      );
      return;
    }
    setSending(true);
    setFailed(null);
    try {
      const changed = await decide(sentence.id, {
        action,
        draft_fa: sentence.draft_fa,
        draft_examples: sentence.examples,
        draft_examples_note_fa: sentence.examples_note_fa,
        draft_base_kinds: sentence.base_kinds ?? [],
        text_fa: action === "correct" ? text.trim() : null,
        examples:
          action === "correct"
            ? sentence.examples.flatMap((one, at) => {
                const gloss = glosses[at];
                return gloss === null || gloss === undefined
                  ? []
                  : [{ fa: one.fa, latin: one.latin, gloss_fa: gloss.trim() }];
              })
            : null,
        note_fa: note.trim() || null,
      });
      setWriting(false);
      setNote("");
      setNoting(false);
      onDecided(changed);
    } catch (thrown: unknown) {
      setFailed(trouble(thrown));
    } finally {
      setSending(false);
    }
  }

  return (
    <article className={styles.card} data-state={sentence.state}>
      <header className={styles.head}>
        <span className={styles.number}>
          <RuleNumber id={sentence.rule_id} />
        </span>
        {rule?.affix ? (
          <Latin className={styles.affix}>{rule.affix}</Latin>
        ) : null}
        {rule ? (
          <span className={styles.label}>
            {/* Mixed, so «bā- + نام» keeps its dash on the right side. */}
            <Mixed>{rule.label_fa}</Mixed>
          </span>
        ) : null}
        {rule && rule.examples.length && !sentence.examples.length ? (
          <span className={styles.examples}>
            نمونه:{" "}
            {rule.examples.slice(0, 3).map((one, at) => (
              <span key={one}>
                {at ? "، " : null}
                <Latin>{one}</Latin>
              </span>
            ))}
          </span>
        ) : null}
      </header>

      <p className={styles.sentence}>
        <Template text={sentence.draft_fa} />
      </p>
      {/* **Which bases the sentence is for**, where the rule's senses differ
          by them (S62, 2026-12-05): a reader sees only the sentence that fits
          the base, so he decides on that too. Nothing is hidden here. */}
      {sentence.base_kinds_fa?.length ? (
        <p className={styles.kinds}>
          این جمله تنها برای پایه‌ای است که {sentence.base_kinds_fa.join(" یا ")}{" "}
          باشد.
        </p>
      ) : null}

      {writing ? null : (
        <Examples
          examples={sentence.examples}
          note={sentence.examples_note_fa}
        />
      )}

      {sentence.state !== "draft" ? <Decided sentence={sentence} /> : null}

      {mayDecide && sentence.state !== "withdrawn" ? (
        <div className={styles.decide}>
          {writing ? (
            <label className={styles.field}>
              نوشتهٔ درست
              <span className={styles.hint}>
                «{"{پایه}"}» جای واژهٔ پایه است، «{"{معنای پایه}"}» جای آغاز
                تعریف آن در دهخدا، «{"{کارواژه}"}» جای کارواژه‌ای که کاربن از آن
                است (رفتن) و «{"{می\u200cکند}"}» همان کارواژه در زمان کنون
                (می‌رود).
              </span>
              <textarea
                className={styles.area}
                value={text}
                rows={2}
                onChange={(e) => setText(e.currentTarget.value)}
              />
            </label>
          ) : null}
          {writing && sentence.examples.length ? (
            <fieldset className={styles.exampleEdit}>
              <legend>نمونه‌ها</legend>
              {sentence.examples.map((one, at) => {
                const gloss = glosses[at];
                const dropped = gloss === null || gloss === undefined;
                const put = (value: string | null): void =>
                  setGlosses((was) =>
                    was.map((old, index) => (index === at ? value : old)),
                  );
                return (
                  <div
                    key={`${one.fa}|${one.latin}`}
                    className={styles.exampleRow}
                    data-dropped={dropped ? "yes" : undefined}
                  >
                    <span className={styles.word}>{one.fa}</span>{" "}
                    <Latin className={styles.latin}>{one.latin}</Latin>
                    {dropped ? (
                      <span className={styles.hint}>برداشته شد</span>
                    ) : (
                      <textarea
                        className={styles.area}
                        aria-label={`توضیح ${one.fa}`}
                        value={gloss}
                        rows={2}
                        onChange={(e) => put(e.currentTarget.value)}
                      />
                    )}
                    <button
                      type="button"
                      className={styles.quiet}
                      onClick={() =>
                        put(
                          dropped
                            ? (standing.find(
                                (kept) =>
                                  kept.fa === one.fa &&
                                  kept.latin === one.latin,
                              )?.gloss_fa ?? one.gloss_fa)
                            : null,
                        )
                      }
                    >
                      {dropped ? "بازگرداندن" : "برداشتن این نمونه"}
                    </button>
                  </div>
                );
              })}
            </fieldset>
          ) : null}
          {/* The note is asked for only when he wants to give one: an empty
              box on each of 215 cards made the list three times as long. */}
          {noting ? (
            <label className={styles.field}>
              یادداشت
              <input
                className={styles.input}
                value={note}
                onChange={(e) => setNote(e.currentTarget.value)}
              />
            </label>
          ) : null}
          <div className={styles.buttons}>
            {writing ? (
              <>
                <button
                  type="button"
                  className={styles.primary}
                  disabled={sending}
                  onClick={() => void send("correct")}
                >
                  ثبت نوشتهٔ درست
                </button>
                <button
                  type="button"
                  className={styles.secondary}
                  disabled={sending}
                  onClick={() => setWriting(false)}
                >
                  انصراف
                </button>
              </>
            ) : (
              <>
                {acceptedAsDrafted ? null : (
                  <button
                    type="button"
                    className={styles.primary}
                    disabled={sending}
                    onClick={() => void send("accept")}
                  >
                    {/* Only a corrected sentence is accepted and still offers
                        this: it then takes the draft above, not his wording. */}
                    {sentence.state === "accepted"
                      ? "پذیرفتن پیش‌نویس"
                      : "پذیرفتن"}
                  </button>
                )}
                <button
                  type="button"
                  className={styles.secondary}
                  disabled={sending}
                  onClick={() => setWriting(true)}
                >
                  درست کردن
                </button>
                {setAside ? null : (
                  <button
                    type="button"
                    className={styles.secondary}
                    disabled={sending}
                    onClick={() => void send("reject")}
                  >
                    کنار گذاشتن
                  </button>
                )}
              </>
            )}
            {!noting ? (
              <button
                type="button"
                className={styles.quiet}
                onClick={() => setNoting(true)}
              >
                افزودن یادداشت
              </button>
            ) : null}
          </div>
          {failed ? <p className={styles.trouble}>{failed}</p> : null}
        </div>
      ) : null}
    </article>
  );
}

/** Whether a sentence answers what was typed in the search box. */
function matches(sentence: Sentence, typed: string): boolean {
  const wanted = typed.trim().toLowerCase();
  if (!wanted) return true;
  const rule = sentence.rule;
  return [
    rule?.number,
    rule?.affix,
    rule?.label_fa,
    sentence.rule_id,
    sentence.draft_fa,
    sentence.text_fa,
    ...(rule?.examples ?? []),
    ...sentence.examples.flatMap((one) => [one.fa, one.latin]),
  ].some((one) => one?.toLowerCase().includes(wanted));
}

export function Meanings(): React.ReactElement {
  const [list, setList] = useState<Sentences | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [only, setOnly] = useState<SentenceState>("draft");
  const [typed, setTyped] = useState("");
  // Decided here, so they stay on screen whatever the filter says.
  const [held, setHeld] = useState<Set<number>>(new Set());

  const load = useCallback(() => {
    setError(null);
    fetchMeanings()
      .then(setList)
      .catch((thrown: unknown) => {
        setList(null);
        setError(
          thrown instanceof ApiError && thrown.trouble === "not-built"
            ? "هنوز جمله‌ای ثبت نشده است."
            : trouble(thrown),
        );
      });
  }, []);

  useEffect(load, [load]);

  const onDecided = useCallback((changed: Sentence) => {
    setHeld((was) => new Set(was).add(changed.id));
    setList((was) => {
      if (!was) return was;
      const before = was.sentences.find((one) => one.id === changed.id);
      const counts = { ...was.counts };
      if (before) counts[before.state] -= 1;
      counts[changed.state] += 1;
      return {
        ...was,
        counts,
        sentences: was.sentences.map((one) =>
          one.id === changed.id ? changed : one,
        ),
      };
    });
  }, []);

  const shown = useMemo(
    () =>
      (list?.sentences ?? []).filter(
        (one) =>
          (one.state === only || held.has(one.id)) && matches(one, typed),
      ),
    [list, only, held, typed],
  );

  const decided = list ? list.counts.accepted + list.counts.rejected : 0;
  const total = list ? decided + list.counts.draft : 0;

  return (
    <section className={styles.screen}>
      <h1>{SCREEN.title}</h1>
      <p className={styles.purpose}>{SCREEN.purpose}</p>

      {error ? <p className={styles.trouble}>{error}</p> : null}
      {!list && !error ? <Waiting /> : null}

      {list ? (
        <>
          <p className={styles.summary}>
            از <Num value={total} /> جمله، دربارهٔ <Num value={decided} /> جمله
            تصمیم گرفته‌اید. «پایه» در هر جمله جای واژه‌ای است که دستور روی آن
            کار می‌کند؛ «معنای پایه» جای آغاز تعریف آن واژه در دهخدا؛ «کارواژه»
            جای کارواژه‌ای که کاربن از آن است (رفتن) و «می‌کند» همان کارواژه در
            زمان کنون (می‌رود). زیر هر جمله نمونه‌هایش آمده است، با توضیحی کوتاه
            و منبع هر یک. پذیرفتن، جمله و نمونه‌ها را با هم می‌پذیرد؛ با «درست
            کردن» می‌توانید توضیح هر نمونه را هم بنویسید یا نمونه‌ای را بردارید.
          </p>

          <ul className={styles.tallies}>
            {TALLIES.map((tally) => (
              <li key={tally.state}>
                <button
                  type="button"
                  className={styles.tally}
                  aria-pressed={only === tally.state}
                  onClick={() => {
                    setOnly(tally.state);
                    setHeld(new Set());
                  }}
                >
                  <span className={styles.tallyCount}>
                    <Num value={list.counts[tally.state]} />
                  </span>
                  <span className={styles.tallyLabel}>{tally.label}</span>
                </button>
              </li>
            ))}
          </ul>

          <label className={styles.search}>
            جست‌وجو
            <input
              className={styles.input}
              type="search"
              value={typed}
              placeholder="شمارهٔ ردیف، وند یا بخشی از جمله"
              onChange={(e) => setTyped(e.currentTarget.value)}
            />
          </label>

          {shown.length ? (
            <div className={styles.list}>
              {shown.map((one) => (
                <Card
                  key={one.id}
                  sentence={one}
                  mayDecide={Boolean(list.deciding_as)}
                  onDecided={onDecided}
                />
              ))}
            </div>
          ) : (
            <p className={styles.empty}>
              {typed.trim()
                ? "جمله‌ای با این نوشته پیدا نشد."
                : only === "draft"
                  ? "جمله‌ای در انتظار تصمیم نمانده است."
                  : "هنوز جمله‌ای اینجا نیست."}
            </p>
          )}
        </>
      ) : null}
    </section>
  );
}
