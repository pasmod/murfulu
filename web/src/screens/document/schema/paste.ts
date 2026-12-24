/**
 * What comes in from the clipboard, made ours.
 *
 * Word puts a page of its own on the clipboard: conditional comments, a class
 * and a font on every run, empty `<o:p>` elements, lists that are paragraphs
 * with a bullet typed in front. The schema already drops every element,
 * attribute and style it has no name for; this turns the few things that carry
 * meaning into what the schema reads, and takes out what it would misread:
 *
 * * Word's paragraphs-as-lists become lists;
 * * black is the ink of the page, not a colour somebody chose;
 * * a table inside a table is opened and its lines kept;
 * * alignment is kept only when it is centred: Word writes «right» on every
 *   Persian paragraph, where it means nothing;
 * * the invisible direction marks go — the page finds the direction itself.
 *
 * The clipboard is parsed into a document of its own that is never shown, so
 * nothing in it runs and nothing is fetched.
 */

import { withoutControls } from "./latin";
import { hexOf } from "./nodes";

const GONE = "style, script, meta, link, title, xml, img, svg, picture, video, audio, object, iframe, input, button, select, textarea, noscript, template";

/** Ink as good as black, in any of the ways Word and the browsers write it. */
function isInk(hex: string): boolean {
  return [1, 3, 5].every((at) => parseInt(hex.slice(at, at + 2), 16) < 0x30);
}

function rename(element: Element, name: string): HTMLElement {
  const made = element.ownerDocument.createElement(name);
  for (const { name: attribute, value } of element.attributes) {
    made.setAttribute(attribute, value);
  }
  made.append(...element.childNodes);
  element.replaceWith(made);
  return made;
}

/** The style as Word wrote it: `mso-…` is dropped by the browser's own reading. */
function rawStyle(element: Element): string {
  return element.getAttribute("style") ?? "";
}

interface Point {
  line: HTMLElement;
  depth: number;
  ordered: boolean;
}

/** A Word paragraph that is a point of a list, its typed bullet taken off. */
function asPoint(line: HTMLElement): Point | null {
  const level = /mso-list:\s*l\d+\s+level(\d+)/i.exec(rawStyle(line));
  if (!level) return null;
  const bullet = [...line.querySelectorAll("span")].find((one) =>
    /mso-list:\s*ignore/i.test(rawStyle(one)),
  );
  const sign = bullet?.textContent?.trim() ?? "";
  bullet?.remove();
  return { line, depth: Number(level[1]), ordered: /^[(\p{N}]|^\p{L}{1,4}[.)]/u.test(sign) };
}

function gatherLists(body: HTMLElement): void {
  const open: { depth: number; list: HTMLElement }[] = [];
  let last: Element | null = null;
  for (const line of body.querySelectorAll<HTMLElement>("p, h1, h2, h3, h4, h5, h6")) {
    const point = asPoint(line);
    if (!point) continue;
    // A paragraph between two points ends the list, as it does in Word.
    if (!last || line.previousElementSibling !== last) open.length = 0;
    while (open.length && open[open.length - 1]!.depth > point.depth) open.pop();
    let top = open[open.length - 1];
    if (!top || top.depth < point.depth) {
      const list = body.ownerDocument.createElement(point.ordered ? "ol" : "ul");
      const inside = top?.list.lastElementChild;
      if (inside) inside.append(list);
      else line.before(list);
      top = { depth: point.depth, list };
      open.push(top);
    }
    const item = body.ownerDocument.createElement("li");
    item.append(point.line);
    top.list.append(item);
    last = open[0]!.list;
  }
}

/** Colours a person chose, as `#rrggbb`; everything else about a style gone. */
function dress(element: HTMLElement): void {
  const { style } = element;
  const ink = hexOf(style.color) ?? hexOf(element.getAttribute("color"));
  const behind = hexOf(style.backgroundColor) ?? named(style.backgroundColor);
  const cell = element.matches("td, th");
  const inHeading = element.closest("h1, h2, h3, h4") !== null;
  const says = {
    bold: /^(bold|bolder|[6-9]00)$/.test(style.fontWeight),
    italic: style.fontStyle === "italic",
    underline: style.textDecoration.includes("underline"),
    strike: style.textDecoration.includes("line-through"),
    centre: style.textAlign === "center" || element.getAttribute("align") === "center",
  };
  element.removeAttribute("style");
  if (cell && behind && behind !== "#ffffff") element.style.backgroundColor = behind;
  if (says.centre && element.matches("p, h1, h2, h3, h4")) {
    element.setAttribute("data-align", "center");
  }
  if (!element.matches("span, font, b, strong, i, em, u, s, mark")) return;
  const wrap = (name: string, change?: (made: HTMLElement) => void): void => {
    const made = element.ownerDocument.createElement(name);
    made.append(...element.childNodes);
    element.append(made);
    change?.(made);
  };
  if (says.bold && !inHeading) wrap("strong");
  if (says.italic) wrap("em");
  if (says.underline) wrap("u");
  if (says.strike) wrap("s");
  if (ink && !isInk(ink) && !inHeading) wrap("span", (one) => { one.style.color = ink; });
  if (behind && behind !== "#ffffff") {
    wrap("mark", (one) => {
      one.dataset.color = behind;
      one.style.backgroundColor = behind;
    });
  }
}

/** The colour names Word's highlighter writes. */
function named(value: string): string | null {
  const names: Record<string, string> = {
    yellow: "#ffff00",
    lime: "#00ff00",
    aqua: "#00ffff",
    cyan: "#00ffff",
    fuchsia: "#ff00ff",
    magenta: "#ff00ff",
    red: "#ff0000",
    silver: "#c0c0c0",
  };
  return names[value.trim().toLowerCase()] ?? null;
}

const BLOCKS = "p, h1, h2, h3, h4, ul, ol, table, div, blockquote, pre";

/** What is in a cell, whole and in order, with loose words set as a line. */
function linesOf(cell: Element): Element[] {
  const lines: Element[] = [];
  let loose: HTMLElement | null = null;
  for (const one of [...cell.childNodes]) {
    if (one instanceof Element && one.matches(BLOCKS)) {
      lines.push(one);
      loose = null;
      continue;
    }
    if (!loose) {
      if (!one.textContent?.trim()) continue;
      loose = cell.ownerDocument.createElement("p");
      lines.push(loose);
    }
    loose.append(one);
  }
  return lines;
}

/** A table inside a cell becomes its lines: a document has no such thing. */
function openInnerTables(body: HTMLElement): void {
  // The innermost first, so that each one only has cells of its own.
  for (const inner of [...body.querySelectorAll("td table, th table")].reverse()) {
    inner.replaceWith(...[...inner.querySelectorAll("caption, td, th")].flatMap(linesOf));
  }
}

function tidyText(body: HTMLElement): void {
  const walker = body.ownerDocument.createTreeWalker(body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    node.nodeValue = withoutControls(node.nodeValue ?? "").replace(/\u00a0/g, " ");
  }
  for (const line of body.querySelectorAll("p")) {
    if (!line.textContent?.trim() && !line.querySelector("br")) line.replaceChildren();
  }
}

/** The clipboard's HTML, as the HTML the schema reads. */
export function cleanPasted(html: string): string {
  // Our own copy: every attribute in it is one we wrote.
  if (html.includes("data-pm-slice")) return html;
  const page = new DOMParser().parseFromString(
    html.replace(/<!--[\s\S]*?-->/g, "").replace(/<!\[[^\]]*\]>/g, ""),
    "text/html",
  );
  const { body } = page;
  for (const one of body.querySelectorAll(GONE)) one.remove();
  for (const one of [...body.querySelectorAll("*")]) {
    // Word's own elements — o:p, w:sdt, st1:place — are only wrappers.
    if (one.localName.includes(":")) one.replaceWith(...one.childNodes);
  }
  for (const line of [...body.querySelectorAll("p.MsoTitle")]) rename(line, "h1");
  for (const line of [...body.querySelectorAll("h5, h6")]) rename(line, "h4");
  for (const cell of [...body.querySelectorAll("thead td")]) rename(cell, "th");
  gatherLists(body);
  openInnerTables(body);
  tidyText(body);
  for (const one of body.querySelectorAll<HTMLElement>("*")) dress(one);
  return body.innerHTML;
}

export function cleanPastedText(text: string): string {
  return withoutControls(text);
}
