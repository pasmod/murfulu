/**
 * A rule, named the way the linguist names it.
 *
 * Every rule has a permanent id of ours (V-023) and a number in the
 * linguist's own document («ردیف ۱۴۳»). He sees only the second: our ids
 * mean nothing to him, and his numbers move with each version he sends
 * (version 4 of 2026-12-02 moved most of them), so the number comes from the
 * API (`/rules/numbers`), never from the screen. The id stays in the
 * element's `title` and `data-rule` for whoever debugs it.
 *
 * A rule with no number — an August rule retired before his numbered
 * versions, a glide, a stem rule — shows its id, and so does every rule
 * while the numbers are loading or if they cannot be loaded.
 */

import { Latin } from "./Latin";
import { ruleLabel, useRuleNumbers } from "./ruleNumbers";

export interface RuleNumberProps {
  /** Our permanent id, as the API sends it. */
  id: string;
  className?: string;
}

export function RuleNumber({ id, className }: RuleNumberProps) {
  const numbers = useRuleNumbers();
  const number = numbers?.[id];
  if (!number) return <Latin className={className}>{id}</Latin>;
  return (
    <span className={className} data-rule={id} title={id}>
      {ruleLabel(id, numbers)}
    </span>
  );
}
