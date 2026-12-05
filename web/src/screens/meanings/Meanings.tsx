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
 */

import { useCallback, useEffect, useMemo, useState } from "react";

import { ApiError } from "../../api/client";
import {
  decide,
  meanings as fetchMeanings,
  type Action,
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
    return "این جمله پس از باز شدن صفحه تغییر کرده است. صفحه را دوباره باز کنید تا نوشتهٔ تازه را ببینید، سپس تصمیم بگیرید.";
  }
  return failed instanceof Error ? failed.message : String(failed);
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
  const [note, setNote] = useState("");
  const [noting, setNoting] = useState(false);
  const [sending, setSending] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const rule = sentence.rule;
  // A decision already standing is not offered again: accepting the draft
  // twice, or setting aside what is already set aside, would only add a row.
  const acceptedAsDrafted =
    sentence.state === "accepted" && sentence.text_fa === sentence.draft_fa;
  const setAside = sentence.state === "rejected";

  async function send(action: Action): Promise<void> {
    if (sending) return;
    if (action === "correct" && !text.trim()) {
      setFailed("نوشتهٔ تازه خالی است.");
      return;
    }
    setSending(true);
    setFailed(null);
    try {
      const changed = await decide(sentence.id, {
        action,
        draft_fa: sentence.draft_fa,
        text_fa: action === "correct" ? text.trim() : null,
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
        {rule && rule.examples.length ? (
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

      {sentence.state !== "draft" ? <Decided sentence={sentence} /> : null}

      {mayDecide && sentence.state !== "withdrawn" ? (
        <div className={styles.decide}>
          {writing ? (
            <label className={styles.field}>
              نوشتهٔ درست
              <span className={styles.hint}>
                «{"{پایه}"}» جای واژهٔ پایه است و «{"{معنای پایه}"}» جای آغاز
                تعریف آن در دهخدا.
              </span>
              <textarea
                className={styles.area}
                value={text}
                rows={2}
                onChange={(e) => setText(e.currentTarget.value)}
              />
            </label>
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
                    پذیرفتن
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
            کار می‌کند؛ «معنای پایه» جای آغاز تعریف آن واژه در دهخدا.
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
