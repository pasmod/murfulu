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

/**
 * One key for every step, never written twice: another window may be bringing
 * this one's text to the server, and must not take away a newer copy with the
 * one it has read.
 */
const keysOf = (slug: string, window: string) => `${PREFIX}${slug}.${window}.`;

function keys(start: string): string[] {
  const found: string[] = [];
  for (let at = 0; at < localStorage.length; at += 1) {
    const key = localStorage.key(at);
    if (key?.startsWith(start)) found.push(key);
  }
  return found;
}

const stepOf = (key: string) => Number(key.slice(key.lastIndexOf(".") + 1));

/** Keep it. False when the browser will not: private mode, or no room left. */
export function keep(copy: Copy): boolean {
  const { slug, window, step } = copy;
  try {
    localStorage.setItem(`${keysOf(slug, window)}${step}`, JSON.stringify(copy));
    letGo(slug, window, step - 1);
    return true;
  } catch {
    return false;
  }
}

/** Let go of a window's copies up to *step*. */
export function letGo(slug: string, window: string, step: number): void {
  try {
    for (const key of keys(keysOf(slug, window))) {
      if (stepOf(key) <= step) localStorage.removeItem(key);
    }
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

/** What this browser still holds of a document: each window's last, oldest first. */
export function kept(slug: string): Copy[] {
  const last = new Map<string, Copy>();
  try {
    for (const key of keys(`${PREFIX}${slug}.`)) {
      const copy = read(key);
      if (copy && copy.step >= (last.get(copy.window)?.step ?? 0)) last.set(copy.window, copy);
    }
  } catch {
    return [];
  }
  return [...last.values()].sort((one, other) => one.at.localeCompare(other.at));
}

/** A window's own random name. */
export function newWindow(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(12));
  return [...bytes].map((one) => one.toString(16).padStart(2, "0")).join("");
}
