/**
 * The copy of unsaved writing kept in this browser.
 *
 * **It is written before anything is sent and removed only when the server has
 * said it holds the text.** So a crash, an empty battery or a train tunnel
 * costs nothing: the next time the document is opened in this browser, what
 * is still here is sent first — under the name of the window that wrote it,
 * so the server knows what it already has.
 *
 * One copy per window, because two windows of one browser may both hold
 * writing the server has not seen.
 */

import type { Content } from "../../../api/documents";

export interface Copy {
  slug: string;
  window: string;
  step: number;
  /** The version it was written on. */
  base: number;
  at: string;
  document: Content;
}

const PREFIX = "murfulu.document.";

const name = (slug: string, window: string) => `${PREFIX}${slug}.${window}`;

/** Keep it. False when the browser will not: private mode, or no room left. */
export function keep(copy: Copy): boolean {
  try {
    localStorage.setItem(name(copy.slug, copy.window), JSON.stringify(copy));
    return true;
  } catch {
    return false;
  }
}

/** Let go of a window's copy, unless it holds more than *step*. */
export function letGo(slug: string, window: string, step: number): void {
  try {
    const kept = read(name(slug, window));
    if (!kept || kept.step <= step) localStorage.removeItem(name(slug, window));
  } catch {
    // Nothing can be kept here, so there is nothing to let go of.
  }
}

function read(key: string): Copy | null {
  try {
    const copy = JSON.parse(localStorage.getItem(key) ?? "null") as Copy | null;
    const whole =
      copy &&
      typeof copy.window === "string" &&
      Number.isInteger(copy.step) &&
      Number.isInteger(copy.base) &&
      copy.document?.type === "doc";
    return whole ? copy : null;
  } catch {
    return null;
  }
}

/** Every copy of a document this browser still holds, the oldest first. */
export function kept(slug: string): Copy[] {
  const found: Copy[] = [];
  try {
    for (let at = 0; at < localStorage.length; at += 1) {
      const key = localStorage.key(at);
      if (!key?.startsWith(`${PREFIX}${slug}.`)) continue;
      const copy = read(key);
      if (copy) found.push(copy);
    }
  } catch {
    return [];
  }
  return found.sort((one, other) => one.at.localeCompare(other.at));
}

/** A window's own random name. */
export function newWindow(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(12));
  return [...bytes].map((one) => one.toString(16).padStart(2, "0")).join("");
}
