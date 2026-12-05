/**
 * The linguist's numbers for the rules, loaded once and shared.
 *
 * See RuleNumber.tsx for why every screen names a rule by his number.
 */

import { useEffect, useState } from "react";

import { ruleNumbers } from "../api/rules";
import { persianNumber } from "./numbers";

let pending: Promise<Record<string, string>> | null = null;
let known: Record<string, string> | null = null;

/** The numbers, fetched once per page load and shared by every caller. */
function load(): Promise<Record<string, string>> {
  if (!pending) {
    pending = ruleNumbers()
      .then((body) => {
        known = body.numbers;
        return body.numbers;
      })
      .catch(() => {
        // Try again on the next mount rather than remembering a failure.
        pending = null;
        return {};
      });
  }
  return pending;
}

/** For tests: forget what was loaded. */
export function forgetRuleNumbers(): void {
  pending = null;
  known = null;
}

/** Rule id → the linguist's number; null until loaded. */
export function useRuleNumbers(): Record<string, string> | null {
  const [numbers, setNumbers] = useState<Record<string, string> | null>(known);
  useEffect(() => {
    if (known) return;
    let live = true;
    load().then((found) => {
      if (live) setNumbers(found);
    });
    return () => {
      live = false;
    };
  }, []);
  return numbers;
}

/** His number for one rule as text, or the id when he gives it none. */
export function ruleLabel(
  id: string,
  numbers: Record<string, string> | null,
): string {
  const number = numbers?.[id];
  if (!number) return id;
  const value = Number(number);
  return Number.isFinite(value) ? persianNumber(value) : number;
}
