/** A document made small enough to send every few seconds: gzip, then base64. */

import { gzipSync, strToU8 } from "fflate";

import type { Content } from "../../../api/documents";

/** Attributes whose default is 1, and says nothing. */
const ONES = new Set(["colspan", "rowspan", "start"]);

/** The tree without what the server would leave out anyway. */
export function lean(node: Content): Content {
  const made: Content = { type: node.type };
  const attributes = Object.entries(node.attrs ?? {}).filter(
    ([name, value]) => value !== null && !(ONES.has(name) && value === 1),
  );
  if (attributes.length) made.attrs = Object.fromEntries(attributes);
  if (node.text !== undefined) made.text = node.text;
  if (node.marks?.length) made.marks = node.marks;
  if (node.content?.length) made.content = node.content.map(lean);
  return made;
}

export function pack(document: Content): string {
  const bytes = gzipSync(strToU8(JSON.stringify(document)));
  let said = "";
  // In pieces: a call takes only so many arguments.
  for (let at = 0; at < bytes.length; at += 8192) {
    said += String.fromCharCode(...bytes.subarray(at, at + 8192));
  }
  return btoa(said);
}
