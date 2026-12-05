/**
 * A built word's two values — how well it is built, and what the corpus says
 * — and the sentence that says why: the cells of the build table that carry
 * the evidence.
 *
 * **The project lead's choice of 2026-11-21 (second)**: the single score of
 * the same day capped a word the corpus lacks at 30 of 100, so good new words
 * sank. Now «ساخت» is a number from 0 to 100 with a bar, from the rules alone,
 * and «در پیکره» says what the corpus has in its own words; the figures
 * behind both are behind «شواهد» (`Signals.tsx`). The API decides both
 * (`murfulu/scoring/score.py`). Unconfirmed until the linguist rules (L36).
 *
 * **Nothing here says a word does not exist.** A zero is «نیامده»: the corpus
 * is classical poetry, and a modern word can be missing from it and still be
 * in use (OPEN_QUESTIONS S33). The legend under the table says so once.
 */

import type { BuiltForm, FormScore } from "../../api/generate";
import { Latin } from "../../text/Latin";
import { RuleNumber } from "../../text/RuleNumber";
import { Num } from "../../text/Num";
import { FUNCTION_WORD_HOMOGRAPH } from "../../text/lexicon";
import { persianNumber } from "../../text/numbers";
import type { Scored } from "./scoring";
import styles from "./Score.module.css";

/** How well built: the number and its bar; a dash where nothing was sent. */
export function ScoreCell({ form }: { form: Scored }) {
  const value = form.score?.build ?? null;
  if (value === null) {
    return (
      <span className={styles.none} title="سنجیده نشده">
        —
      </span>
    );
  }
  return (
    <span
      className={styles.score}
      aria-label={`ساخت ${persianNumber(value)} از ${persianNumber(100)}`}
    >
      <b>
        <Num value={value} />
      </b>
      <span className={styles.bar} aria-hidden="true">
        <i style={{ inlineSize: `${Math.max(0, Math.min(100, value))}%` }} />
      </span>
    </span>
  );
}

/** What the corpus has, short enough for a cell. */
export function CorpusCell({ form }: { form: Scored }) {
  const found = form.attestation;
  if (!found) return <span className={styles.faint}>سنجیده نشده</span>;
  if (found.function_word || found.headword_homograph) {
    return <span className={styles.letters}>به معنای واژه‌ای دیگر</span>;
  }
  if (found.level === "none")
    return <span className={styles.faint}>نیامده</span>;
  if (found.level === "spelling") {
    // The count first, as on every other row, then what it is worth: «همین
    // حروف در ۱۶۵ متن» said whose count it was and not what that means, and
    // the project lead could not read it (2026-11-22).
    return (
      <span className={styles.letters}>
        <Num value={found.doc_count} /> متن{" "}
        <span className={styles.maybe}>شاید واژه‌ای دیگر با همین املا</span>
      </span>
    );
  }
  return (
    <span>
      <Num value={found.doc_count} /> متن
    </span>
  );
}

function affixWord(affix: string | null | undefined): string | null {
  if (!affix) return null;
  if (affix.startsWith("-")) return "پسوند";
  if (affix.endsWith("-")) return "پیشوند";
  return null;
}

/** The rule the word is built with: the last step's affix, or its rule. */
export function MadeWith({ form }: { form: BuiltForm }) {
  const steps = form.paths[0] ?? [];
  const last = steps[steps.length - 1];
  if (!last) return null;
  return (
    <span className={styles.made}>
      {affixWord(last.affix) ? (
        <Latin affix className={styles.affix}>
          {last.affix!}
        </Latin>
      ) : (
        <RuleNumber id={last.rule_id} className={styles.ruleId} />
      )}
      <span className={styles.faint}>
        {" "}
        در <Num value={steps.length} /> گام
      </span>
    </span>
  );
}

/** The rule half of the sentence: how often the weakest rule builds a real word. */
function ruleSays(score: FormScore): React.ReactNode {
  const rule = score.weakest_rule;
  if (
    !rule ||
    rule.types === null ||
    rule.attested === null ||
    rule.types <= 0
  ) {
    return score.unmeasured_step
      ? "یکی از دستورهای این واژه هنوز سنجیده نشده است، و برای آن میانهٔ دستورهای سنجیده‌شده را گرفته‌ایم"
      : "دستورهای این واژه هنوز سنجیده نشده‌اند";
  }
  const who = affixWord(rule.affix);
  const named = who ? (
    <>
      {who} <Latin affix>{rule.affix}</Latin>
    </>
  ) : (
    <>
      دستور <RuleNumber id={rule.rule_id} />
    </>
  );
  const rate = rule.attested / rule.types;
  if (rule.attested === 0) {
    return (
      <>
        {named} <Num value={rule.types} /> واژه می‌سازد و هیچ‌کدام در پیکره
        نیامده است
      </>
    );
  }
  if (rate < 0.001) {
    return (
      <>
        {named} <Num value={rule.types} /> واژه می‌سازد و تنها{" "}
        {rule.attested === 1 ? (
          "یکی"
        ) : (
          <>
            <Num value={rule.attested} /> تا
          </>
        )}{" "}
        از آن‌ها در پیکره آمده است
      </>
    );
  }
  const per = rate < 0.01 ? 1000 : 100;
  return (
    <>
      {named} از هر <Num value={per} /> واژه‌ای که می‌سازد، حدود{" "}
      <Num value={Math.max(1, Math.round(rate * per))} /> تا در پیکره آمده است
    </>
  );
}

/** The corpus half: what the corpus says about this word, in words. */
function corpusSays(form: BuiltForm): React.ReactNode {
  const found = form.attestation;
  if (!found) return null;
  if (found.function_word) return FUNCTION_WORD_HOMOGRAPH;
  if (found.headword_homograph) {
    return "این املا در پیکره آمده است، ولی همیشه به معنای واژه‌ای دیگر";
  }
  if (found.level === "none") return "در پیکره نیامده است";
  if (found.level === "spelling") {
    return (
      <>
        املای این واژه در <Num value={found.doc_count} /> متن آمده است، ولی
        شاید آن‌جا
        {form.inflection
          ? " شکل صرف‌شدهٔ واژه‌ای دیگر باشد"
          : " واژه‌ای دیگر با همین املا باشد"}
      </>
    );
  }
  return (
    <>
      در <Num value={found.doc_count} /> متن از{" "}
      <Num value={found.author_count} /> نویسنده آمده است
    </>
  );
}

/**
 * Why the word has its score, in one or two plain sentences: what the corpus
 * says, then what the rule says. Shown at the top of the evidence.
 */
export function Reason({ form }: { form: BuiltForm }) {
  const corpus = corpusSays(form);
  if (corpus === null) return null;
  if (corpus === FUNCTION_WORD_HOMOGRAPH) {
    return <p className={styles.reason}>{corpus}</p>;
  }
  return (
    <p className={styles.reason}>
      {corpus}.{form.score ? <> {ruleSays(form.score)}.</> : null}
    </p>
  );
}

/**
 * The line under the table: what the corpus is, in which version — said once
 * for the list (DECISIONS 2026-11-13), and again beside every count behind
 * «شواهد».
 */
export function ScoreLegend({
  corpusVersion,
}: {
  corpusVersion: string | null;
}) {
  return (
    <p className={styles.legend}>
      پیکره متن‌های کهن فارسی است و بیشترش شعر
      {corpusVersion ? (
        <>
          {" "}
          (نسخهٔ <Latin>{corpusVersion}</Latin>)
        </>
      ) : null}
      . واژه‌ای که در آن نیامده، شاید امروز به کار برود یا واژهٔ تازهٔ خوبی
      باشد. هر دو عدد سنجشی تقریبی‌اند، نه داوری دربارهٔ واژه.
    </p>
  );
}
