/**
 * Writing an earlier window of this browser could not save, sent now.
 *
 * It goes out exactly as that window would have sent it — its name, its count,
 * the version it was written on — so if the server already has it, it says so,
 * and if somebody wrote since, both are kept.
 */

import { ApiError } from "../../../api/client";
import { save } from "../../../api/documents";
import { type Copy, kept, letGo } from "./copies";
import { pack } from "./pack";

export interface Left {
  /** How many windows' writing was brought in. */
  sent: number;
  /** What the server would not take. It stays in this browser. */
  refused: Copy[];
  /** What did not get there for now: the server was busy, or not reached. */
  waiting: number;
}

/** What is being sent just now, so that asking twice sends once. */
const going = new Map<string, Promise<Left>>();

/** *own* is the asking window's name: it sees to its own writing itself. */
export function sendLeft(slug: string, own?: string): Promise<Left> {
  const already = going.get(slug);
  if (already) return already;
  const sending = sendAll(slug, own).finally(() => going.delete(slug));
  going.set(slug, sending);
  return sending;
}

async function sendAll(slug: string, own?: string): Promise<Left> {
  const left: Left = { sent: 0, refused: [], waiting: 0 };
  for (const copy of kept(slug)) {
    if (copy.window === own) continue;
    try {
      const { outcome } = await save(slug, {
        base: copy.base,
        window: copy.window,
        step: copy.step,
        packed: pack(copy.document),
      });
      letGo(slug, copy.window, copy.step);
      if (outcome !== "unchanged") left.sent += 1;
    } catch (reason) {
      const status = reason instanceof ApiError ? reason.status : 0;
      if (status >= 400 && status < 500 && status !== 401) left.refused.push(copy);
      else left.waiting += 1;
    }
  }
  return left;
}
