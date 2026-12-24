/**
 * Bringing the text in the window to the text on the server, in the smallest
 * steps there are.
 *
 * Another window has written, or a save came back merged. Setting the whole
 * text anew would throw the caret to the end and lose the undo history, so
 * the two are compared block by block and only what differs is replaced. The
 * caret, the selection and what can be undone move with the text around it.
 */

import type { Node } from "@tiptap/pm/model";
import type { EditorState, Transaction } from "@tiptap/pm/state";

interface Piece {
  from: number;
  to: number;
  now: Node;
  start: number;
  end: number;
}

/** Beyond this many comparisons the whole stretch is replaced instead. */
const MANY = 1_000_000;

/** The children both have, in order: pairs of places, by the longest run. */
function shared(was: Node, now: Node): [number, number][] {
  const [rows, columns] = [was.childCount, now.childCount];
  let head = 0;
  while (head < rows && head < columns && was.child(head).eq(now.child(head))) head += 1;
  let tail = 0;
  while (
    tail < Math.min(rows, columns) - head &&
    was.child(rows - 1 - tail).eq(now.child(columns - 1 - tail))
  ) {
    tail += 1;
  }
  const [height, width] = [rows - head - tail, columns - head - tail];
  // Every line of a very long text changed at once: only its ends are compared.
  const few = height * width <= MANY;
  const longest = Array.from({ length: few ? height + 1 : 0 }, () => new Uint16Array(width + 1));
  for (let a = few ? height - 1 : -1; a >= 0; a -= 1) {
    for (let b = width - 1; b >= 0; b -= 1) {
      longest[a]![b] = was.child(head + a).eq(now.child(head + b))
        ? longest[a + 1]![b + 1]! + 1
        : Math.max(longest[a + 1]![b]!, longest[a]![b + 1]!);
    }
  }
  const pairs: [number, number][] = [];
  for (let at = 0; at < head; at += 1) pairs.push([at, at]);
  for (let a = 0, b = 0; few && a < height && b < width; ) {
    if (was.child(head + a).eq(now.child(head + b))) {
      pairs.push([head + a, head + b]);
      a += 1;
      b += 1;
    } else if (longest[a + 1]![b]! >= longest[a]![b + 1]!) a += 1;
    else b += 1;
  }
  for (let at = tail; at > 0; at -= 1) pairs.push([rows - at, columns - at]);
  return pairs;
}

/** What differs between two nodes of one kind; *at* is the first one's inside. */
function compare(was: Node, now: Node, at: number, found: Piece[]): void {
  if (was.isTextblock) {
    const start = was.content.findDiffStart(now.content);
    const end = was.content.findDiffEnd(now.content);
    if (start === null || !end) return;
    // The two ends can cross when the same letters stand on both sides.
    const over = Math.max(0, start - Math.min(end.a, end.b));
    found.push({ from: at + start, to: at + end.a + over, now, start, end: end.b + over });
    return;
  }
  let [a, b, from, start] = [0, 0, at, 0];
  for (const [toA, toB] of [...shared(was, now), [was.childCount, now.childCount]] as const) {
    const pairwise = toA - a === toB - b;
    let [to, end] = [from, start];
    for (let one = a; one < toA; one += 1) to += was.child(one).nodeSize;
    for (let one = b; one < toB; one += 1) end += now.child(one).nodeSize;
    if (pairwise) {
      for (; a < toA; a += 1, b += 1) {
        const [one, other] = [was.child(a), now.child(b)];
        const [next, then] = [from + one.nodeSize, start + other.nodeSize];
        if (one.sameMarkup(other) && !one.isLeaf) compare(one, other, from + 1, found);
        else found.push({ from, to: next, now, start, end: then });
        [from, start] = [next, then];
      }
    } else {
      found.push({ from, to, now, start, end });
      [from, start] = [to, end];
    }
    if (toA < was.childCount && toB < now.childCount) {
      from += was.child(toA).nodeSize;
      start += now.child(toB).nodeSize;
    }
    [a, b] = [toA + 1, toB + 1];
  }
}

/** One transaction that makes *state*'s document say what *next* says. */
export function towards(state: EditorState, next: Node): Transaction | null {
  if (state.doc.eq(next)) return null;
  const found: Piece[] = [];
  compare(state.doc, next, 0, found);
  const change = state.tr;
  // From the end, so that the places still to come do not move.
  for (const { from, to, now, start, end } of found.reverse()) {
    change.replace(from, to, now.slice(start, end));
  }
  if (!change.doc.eq(next)) {
    // Never leave the window saying something else than the server.
    const whole = state.tr.replaceWith(0, state.doc.content.size, next.content);
    return whole.setMeta("addToHistory", false).setMeta("remote", true);
  }
  return change.setMeta("addToHistory", false).setMeta("remote", true);
}
