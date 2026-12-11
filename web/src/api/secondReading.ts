/**
 * The Daneshnameh sample: the program's Behnevis beside a machine's Latin.
 *
 * `GET /texts/second-reading` (`murfulu.behnevis.second_reading`): ten pages
 * of «دانشنامهٔ علائی», each paragraph in Persian, in a Latin made with an AI
 * model, and as the program writes it, every difference sorted by the writing
 * rule or the question that decides it. The Latin is a second reading, not a
 * reference. Nothing here writes.
 */

import { get } from "./client";

/** Who follows the rule: the Latin, the program, either, or no rule decides. */
export type Side = "ai" | "ours" | "open" | "none";

export interface DifferenceKind {
  key: string;
  /** The rule's number as «نسخه ۲» writes it, or null: no writing rule. */
  rule: string | null;
  side: Side;
  label_fa: string;
  what_fa: string;
  /** The question to the linguist that asks about it, if any. */
  question: string | null;
}

export interface Difference {
  ai: string;
  ours: string;
  kind: string;
}

export interface ComparedParagraph {
  fa: string;
  ai: string;
  ours: string;
  /** Each token as written, with its difference's kind or null. */
  ai_tokens: [string, string | null][];
  ours_tokens: [string, string | null][];
  differences: Difference[];
}

export interface SecondReading {
  source: { file: string; sha256: string; received: string; latin: string };
  /** `words` and `same` over every paragraph, and each kind's words. */
  totals: Record<string, number>;
  kinds: DifferenceKind[];
  pages: { page: number; paragraphs: ComparedParagraph[] }[];
}

export function secondReading(signal?: AbortSignal): Promise<SecondReading> {
  return get<SecondReading>("/texts/second-reading", {}, signal);
}
