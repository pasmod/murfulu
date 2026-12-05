/**
 * The meaning sentences: our drafts, and the linguist's decision on each.
 *
 * His answers of 2026-12-05 (L10, L10b): a sentence belongs to a rule, a rule
 * with several meanings has several, we draft them, he accepts, corrects or
 * sets each aside, and **only what he accepted is shown to a reader**. As with
 * the questions, there is no author field: the API decides who decided.
 */

import { get, post } from "./client";

/** Where a sentence stands. A withdrawn draft is ours, taken back unasked. */
export type SentenceState = "draft" | "accepted" | "rejected" | "withdrawn";

/** What he can do with one: show it as it is, show his wording, or not show it. */
export type Action = "accept" | "correct" | "reject";

export interface SentenceRule {
  id: string;
  /** His number for the rule in his version 4, or empty. */
  number: string;
  kind: string;
  affix: string | null;
  label_fa: string;
  explanation_fa: string | null;
  examples: string[];
  input_types: string[];
  output_types: string[];
  active: boolean;
}

/** How often the corpus has a spelling: times, texts, authors. */
export interface Counts {
  count: number;
  texts: number;
  authors: number;
}

/**
 * One example of a sentence: a word the rule builds, said in a line, and
 * where it comes from. Never an invented word: it is in his table of
 * 2 December, or the corpus has it, or both.
 */
export interface Example {
  fa: string;
  latin: string;
  /** One short plain sentence on what the word means. */
  gloss_fa: string;
  /** One of his own table's examples. */
  table: boolean;
  /** The corpus counts of the spelling, or null where it does not occur. */
  corpus: Counts | null;
  /** Whether Dehkhoda (the lexicon's copy) has this spelling. */
  dehkhoda: boolean | null;
  /** False where the sentence does not fit this word; the gloss says why. */
  fits: boolean;
  /** Other spellings of the same word, with their counts. */
  also?: { fa: string; corpus: Counts | null }[];
  /** What the count also covers: another word spelled the same. */
  count_note_fa?: string;
}

/** His version of one example, for a correction: our word, his explanation. */
export interface ExampleIn {
  fa: string;
  latin: string;
  gloss_fa: string;
}

export interface Decision {
  action: Action;
  /** His wording, for a correction. */
  text_fa: string | null;
  note_fa: string | null;
  /** The draft as it read when he decided. */
  draft_fa: string;
  /** The examples as they stood when he decided. */
  draft_examples: Example[] | null;
  /** His examples, for a correction. */
  examples: Example[] | null;
  created_at: string | null;
}

export interface Sentence {
  id: number;
  rule_id: string;
  /** Which meaning of the rule, in English, for us: «place», «time». */
  sense: string;
  position: number;
  /** Our draft. */
  draft_fa: string;
  /** What a reader sees: the draft he accepted, or his wording. */
  text_fa: string | null;
  state: SentenceState;
  /** Our own note on the draft, in English; not shown to him. */
  note_en: string | null;
  /** Our examples for the draft. */
  examples: Example[];
  /** What we say about the examples, above all why there are few. */
  examples_note_fa: string | null;
  /** The examples as accepted: ours, or his correction of them. */
  accepted_examples: Example[] | null;
  /**
   * The bases the sentence speaks of, where the rule's senses differ by them
   * — kam- of a noun and of a present stem — with their Persian names. Empty
   * for every base the rule takes. Absent from an API older than 2026-12-05.
   */
  base_kinds?: string[];
  base_kinds_fa?: string[];
  /** The rule, or null if the pack no longer has it. */
  rule: SentenceRule | null;
  /** Every decision on it, oldest first. */
  decisions: Decision[];
}

export interface Sentences {
  count: number;
  counts: Record<SentenceState, number>;
  /** The placeholders a sentence may use, as the API spells them. */
  placeholders: {
    base: string;
    base_meaning: string;
    verb: string;
    does: string;
  };
  deciding_as: string | null;
  sentences: Sentence[];
}

export interface DecisionIn {
  action: Action;
  /**
   * The draft as the screen showed it. Refused with 409 if our loader has
   * reworded it since: he decides on the wording he read, never on another.
   */
  draft_fa: string;
  /** The examples as the screen showed them, refused with 409 the same way. */
  draft_examples: Example[];
  draft_examples_note_fa: string | null;
  /** The bases the card said the sentence is for; refused with 409 the same way. */
  draft_base_kinds: string[];
  text_fa?: string | null;
  /** For a correction: ours with his explanations, less any he dropped. */
  examples?: ExampleIn[] | null;
  note_fa?: string | null;
}

/** Every sentence but the withdrawn, or only those in one state. */
export async function meanings(state?: SentenceState): Promise<Sentences> {
  return get<Sentences>("/meanings", { state });
}

/** Accept, correct or set aside one sentence. */
export async function decide(id: number, given: DecisionIn): Promise<Sentence> {
  return post<Sentence>(`/meanings/${id}/decision`, given);
}
