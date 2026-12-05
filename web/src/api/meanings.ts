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

export interface Decision {
  action: Action;
  /** His wording, for a correction. */
  text_fa: string | null;
  note_fa: string | null;
  /** The draft as it read when he decided. */
  draft_fa: string;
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
  /** The rule, or null if the pack no longer has it. */
  rule: SentenceRule | null;
  /** Every decision on it, oldest first. */
  decisions: Decision[];
}

export interface Sentences {
  count: number;
  counts: Record<SentenceState, number>;
  /** The two placeholders a sentence may use, as the API spells them. */
  placeholders: { base: string; base_meaning: string };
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
  text_fa?: string | null;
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
