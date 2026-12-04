/**
 * One unit of a text: a couplet, a verse half, a prose paragraph or a note.
 *
 * Each word stands over its Behnevis — **every** reading the bank has, one
 * under another and all alike, because none is proposed — and the words run
 * right to left and wrap like text (the project lead's direction A,
 * 2026-11-13). A couplet's halves stand side by side where the window has
 * room and one under the other on a phone, the second set in. A note is the
 * source's own words: shown, never split into words, never counted.
 *
 * Under a line the program has read, the line stands once more as the
 * book's writing rules write its readings — words joined, capitals, é — left
 * to right, each Latin form set apart (2026-12-03). A form has the dashed box
 * of an unsure reading where the word above has it, or where a rule is left
 * for a person to decide: red means "look here" in both rows (2026-12-04).
 */

import { Fragment } from "react";
import type React from "react";

import type {
  AutoReading,
  TextUnit,
  TextWord,
  WordKnown,
  WrittenPart,
} from "../../api/texts";
import { Latin } from "../../text/Latin";
import { Num } from "../../text/Num";
import { KIND } from "./kinds";
import { LEVEL_FA, NOT_IN_BANK, type Saved, inBank, markedFor, percent } from "./levels";
import styles from "./Reader.module.css";

export interface Chosen {
  line: number;
  word: number;
}

export interface UnitViewProps {
  unit: TextUnit;
  words: Record<string, WordKnown>;
  chosen: Chosen | null;
  /** Readings saved for words of the window, by `unit:line:word`. */
  saved?: ReadonlyMap<string, Saved>;
  onChoose: (chosen: Chosen | null) => void;
  /** The id of the panel a chosen word opens, for `aria-controls`. */
  panelId: string;
  /** The spelling a citation led here for, when this is its unit. */
  found: string | null;
  /** The word's panel, drawn under the lines while a word here is chosen. */
  panel: React.ReactNode;
}

export function UnitView({
  unit,
  words,
  chosen,
  saved,
  onChoose,
  panelId,
  found,
  panel,
}: UnitViewProps) {
  if (unit.kind === "note") {
    return (
      <li className={styles.note} id={`unit-${unit.index}`}>
        <span className={styles.noteKind}>{KIND.note}</span>
        {unit.lines.map((line, index) => (
          <p key={index} className={styles.noteText}>
            {line.text}
          </p>
        ))}
      </li>
    );
  }

  const verse = unit.kind === "couplet";
  return (
    <li
      className={found !== null ? `${styles.unit} ${styles.hit}` : styles.unit}
      id={`unit-${unit.index}`}
      data-kind={unit.kind}
    >
      <span className={styles.number}>
        {unit.number !== null ? <Num value={unit.number} /> : null}
        <span className={styles.kind}>{KIND[unit.kind]}</span>
      </span>
      <div className={styles.body}>
        {found !== null ? (
          <p className={styles.hitNote}>شاهدمثالِ «{found}» از همین سطر است</p>
        ) : null}
        <div className={verse ? styles.couplet : styles.flow}>
          {unit.lines.map((line, lineIndex) => (
            <div key={lineIndex} className={styles.half}>
              <div className={styles.line} data-position={line.position ?? ""}>
                {(line.words ?? []).map((word, wordIndex) => (
                  <WordButton
                    key={wordIndex}
                    word={word}
                    known={word.s ? words[word.s] : undefined}
                    open={chosen?.line === lineIndex && chosen.word === wordIndex}
                    mine={saved?.get(`${unit.index}:${lineIndex}:${wordIndex}`)}
                    sought={found !== null && word.s === found}
                    panelId={panelId}
                    onPress={(open) =>
                      onChoose(open ? null : { line: lineIndex, word: wordIndex })
                    }
                  />
                ))}
              </div>
              {line.written_parts && line.written_parts.length > 0 ? (
                <WrittenLine
                  parts={line.written_parts}
                  unsure={(wordIndex) =>
                    shownUnsure(
                      (line.words ?? [])[wordIndex],
                      saved?.get(`${unit.index}:${lineIndex}:${wordIndex}`),
                    )
                  }
                />
              ) : null}
            </div>
          ))}
        </div>
        {panel}
      </div>
    </li>
  );
}

/** Marks that open a quotation or a bracket: no space after them. */
const OPENING = new Set(["«", "(", "[", "“", "‹"]);
/** Marks that close one: no space before them. */
const CLOSING = new Set(["»", ")", "]", "”", "›"]);

/** What the written line says of a form whose reading is unsure. */
const UNSURE_READING = "خوانش نامطمئن";

/**
 * Whether the word row shows this word with the dashed box of an unsure
 * reading: the program read it unsure and no reader has saved a reading for
 * it (a saved one stands in its place, marked as done).
 */
function shownUnsure(word: TextWord | undefined, mine: Saved | undefined): boolean {
  return !mine && word?.auto?.level === "unsure";
}

/**
 * The line as the writing rules write the program's readings: a
 * left-to-right line, each Latin form in its own isolated span, so a
 * neighbour's direction cannot reorder it. A part carries the dashed box of
 * an unsure reading where the word row shows one on any word it holds, or
 * where a rule is left open on it (2026-12-04: before, only the open rule,
 * and the two rows' reds read as contradicting each other). Its title and a
 * screen reader name each reason; the word's panel lists the rules in full.
 * Only the red is shared: the line keeps no sure or mid marks.
 */
function WrittenLine({
  parts,
  unsure,
}: {
  parts: WrittenPart[];
  unsure: (wordIndex: number) => boolean;
}) {
  return (
    <p className={styles.written} dir="ltr">
      <span className="visually-hidden">به‌نویسیِ این سطر: </span>
      {parts.map((part, index) => {
        const previous = index > 0 ? parts[index - 1] : undefined;
        const space =
          previous !== undefined && !OPENING.has(previous.text) && !CLOSING.has(part.text);
        const open = part.open.length > 0;
        const doubtful = part.latin && (part.words ?? [part.word]).some(unsure);
        const reasons = [
          ...(doubtful ? [UNSURE_READING] : []),
          ...(open ? [`دستوری باز: ${part.open.join("؛ ")}`] : []),
        ];
        return (
          <Fragment key={index}>
            {space ? " " : null}
            <span
              className={styles.writtenPart}
              data-open={open || undefined}
              data-unsure={doubtful || undefined}
              title={reasons.length > 0 ? reasons.join("؛ ") : undefined}
            >
              {part.latin ? <Latin>{part.text}</Latin> : <bdi>{part.text}</bdi>}
              {reasons.length > 0 ? (
                <span className="visually-hidden"> ({reasons.join("؛ ")})</span>
              ) : null}
            </span>
            {part.after}
          </Fragment>
        );
      })}
    </p>
  );
}

function WordButton({
  word,
  known,
  open,
  mine,
  sought,
  panelId,
  onPress,
}: {
  word: TextWord;
  known: WordKnown | undefined;
  open: boolean;
  mine: Saved | undefined;
  sought: boolean;
  panelId: string;
  onPress: (open: boolean) => void;
}) {
  if (!word.s) {
    // Not a counted word — an opening «, a number, a Latin name: part of the
    // text, isolated so its direction cannot reorder its neighbours.
    return <bdi className={styles.punctuation}>{word.fa}</bdi>;
  }
  if (word.auto) {
    return (
      <AutoWord
        word={word}
        auto={word.auto}
        mine={mine}
        open={open}
        sought={sought}
        panelId={panelId}
        onPress={onPress}
      />
    );
  }
  const readings = known?.readings ?? [];
  const against = new Set(word.against ?? []);
  const state = readings.length === 0 ? "none" : readings.length === 1 ? "one" : "several";
  const fitting = readings.filter((one) => !against.has(one.id));
  const ruledOut = readings.filter((one) => against.has(one.id));
  const said =
    readings.length === 0
      ? "بانک واژه خوانشی برایش ندارد"
      : [
          fitting.map((one) => one.latin).join("، "),
          ruledOut.length > 0
            ? `اعراب متن با ${ruledOut.map((one) => one.latin).join("، ")} جور نیست`
            : "",
        ]
          .filter(Boolean)
          .join("؛ ");
  return (
    <button
      type="button"
      className={styles.word}
      data-state={state}
      data-sought={sought || undefined}
      aria-expanded={open}
      aria-controls={open ? panelId : undefined}
      aria-label={`${word.fa}: ${said}`}
      onClick={() => onPress(open)}
    >
      <span className={styles.fa}>
        {/* The vowels of the bank's one reading, where it has only one; the
            plain word stays in the label and the keys. */}
        {word.fa_marked ?? word.fa}
        {word.after ? <span className={styles.after}>{word.after}</span> : null}
      </span>
      <span className={styles.latins}>
        {readings.length === 0 ? (
          <span className={styles.unread}>؟</span>
        ) : (
          readings.map((one) => (
            <Latin
              key={one.id}
              className={against.has(one.id) ? `${styles.latin} ${styles.ruledOut}` : styles.latin}
            >
              {one.latin}
            </Latin>
          ))
        )}
      </span>
    </button>
  );
}

/**
 * A word with the automatic Behnevis's one reading under it, drawn by its
 * level: a line (sure), dots (mid) or a dashed box (unsure) — never colour
 * alone. A press opens the panel, where another reading can be picked or
 * typed (direction A, 2026-11-14). A reading saved for this word stands in
 * its place, with a check mark and its own colour, so a reader sees what is
 * done (the project lead, 2026-11-14).
 *
 * **A reading the bank does not hold carries a star before it** (the project
 * lead, 2026-11-22: show which readings are karbon's, the recorded ones) —
 * the linguist's mark for a form that is not attested. The star marks what
 * is left to record, so a text all of whose readings are the bank's shows
 * none. It follows the reading in the markup: the page runs right to left,
 * so that is where a Latin form's left side is.
 */
function AutoWord({
  word,
  auto,
  mine,
  open,
  sought,
  panelId,
  onPress,
}: {
  word: TextWord;
  auto: AutoReading;
  mine: Saved | undefined;
  open: boolean;
  sought: boolean;
  panelId: string;
  onPress: (open: boolean) => void;
}) {
  const held = inBank(auto, mine ? mine.latin : auto.latin);
  const star = held ? null : (
    <span className={styles.star} aria-hidden="true">
      *
    </span>
  );
  return (
    <button
      type="button"
      className={styles.word}
      data-level={mine ? "mine" : auto.level}
      data-held={held ? undefined : "no"}
      data-sought={sought || undefined}
      aria-expanded={open}
      aria-controls={open ? panelId : undefined}
      aria-label={
        (mine
          ? `${word.fa}: ${mine.latin}، ثبت‌شده`
          : `${word.fa}: ${auto.latin}، ${LEVEL_FA[auto.level]} (${percent(auto.confidence)})`) +
        (held ? "" : `، ${NOT_IN_BANK}`)
      }
      onClick={() => onPress(open)}
    >
      <span className={styles.fa}>
        {markedFor(auto, mine) ?? word.fa}
        {word.after ? <span className={styles.after}>{word.after}</span> : null}
      </span>
      <span className={styles.latins}>
        {mine ? (
          <span className={`${styles.latin} ${styles.auto}`}>
            <span className={styles.tick} aria-hidden="true">
              ✓
            </span>
            <Latin>{mine.latin}</Latin>
            {star}
          </span>
        ) : (
          <span className={`${styles.latin} ${styles.auto}`}>
            <Latin>{auto.latin}</Latin>
            {star}
          </span>
        )}
      </span>
    </button>
  );
}
