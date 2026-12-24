/**
 * What a document may hold, as the editor's schema.
 *
 * The editor's half of the allowlist in `src/murfulu/documents/schema.py`:
 * the same blocks, the same marks, the same attributes. A node that is only
 * here would be typed, saved and gone after a reload; one that is only there
 * would make a stored document unreadable. `nodes.test.ts` holds the two
 * against each other.
 *
 * **No input rules and no paste rules.** They turn `*raft*` into italics and
 * `- ` into a list, and a linguist writes an asterisk before a form that does
 * not exist and a hyphen before a suffix. What is typed stays as typed.
 */

import type { Extensions } from "@tiptap/core";
import { Bold } from "@tiptap/extension-bold";
import { Document } from "@tiptap/extension-document";
import { HardBreak } from "@tiptap/extension-hard-break";
import { Heading } from "@tiptap/extension-heading";
import { Highlight } from "@tiptap/extension-highlight";
import { Italic } from "@tiptap/extension-italic";
import { BulletList, ListItem, OrderedList } from "@tiptap/extension-list";
import { Paragraph } from "@tiptap/extension-paragraph";
import { Strike } from "@tiptap/extension-strike";
import { TableCell, TableHeader, TableRow } from "@tiptap/extension-table";
import { Text } from "@tiptap/extension-text";
import { Color, TextStyle } from "@tiptap/extension-text-style";
import { Underline } from "@tiptap/extension-underline";
import { Dropcursor, Gapcursor, UndoRedo } from "@tiptap/extensions";
import { Mark } from "@tiptap/core";

import { BoxTable } from "./table";

/** The blocks a table cell or a list item may hold. No table inside a table. */
const INNER = "(paragraph | heading | bulletList | orderedList)";

/** An attribute kept in the page as `data-…`, so copy and paste carry it. */
function kept(name: string, allowed: readonly string[] | "flag") {
  const attribute = `data-${name.replace(/[A-Z]/g, (one) => `-${one.toLowerCase()}`)}`;
  return {
    default: null,
    keepOnSplit: name === "dir" || name === "align",
    parseHTML: (element: HTMLElement): string | true | null => {
      const value = element.getAttribute(attribute);
      if (allowed === "flag") return value === "true" ? true : null;
      return value !== null && allowed.includes(value) ? value : null;
    },
    renderHTML: (attributes: Record<string, unknown>) =>
      attributes[name] ? { [attribute]: String(attributes[name]) } : {},
  };
}

function lineAttributes() {
  return {
    dir: kept("dir", ["rtl", "ltr"]),
    align: kept("align", ["center", "end", "justify"]),
    newPage: kept("newPage", "flag"),
    twin: { ...kept("twin", "flag"), parseHTML: () => null },
  };
}

const HEX = /^#[0-9a-f]{6}$/;

/** `rgb(…)`, `#abc` and `#aabbcc` as `#aabbcc`; anything else is no colour. */
export function hexOf(value: string | null | undefined): string | null {
  const given = (value ?? "").trim().toLowerCase();
  if (HEX.test(given)) return given;
  const short = /^#([0-9a-f])([0-9a-f])([0-9a-f])$/.exec(given);
  if (short) return `#${short.slice(1).map((one) => one + one).join("")}`;
  const parts = /^rgba?\((\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})(?:,\s*1)?\)$/.exec(given);
  if (!parts) return null;
  const channels = parts.slice(1, 4).map(Number);
  if (channels.some((one) => one > 255)) return null;
  return `#${channels.map((one) => one.toString(16).padStart(2, "0")).join("")}`;
}

function cellAttributes() {
  return {
    colspan: { default: 1 },
    rowspan: { default: 1 },
    colwidth: {
      default: null,
      parseHTML: (element: HTMLElement) => {
        const widths = element.getAttribute("data-colwidth")?.split(",").map(Number);
        return widths?.every((one) => Number.isInteger(one) && one > 0) ? widths : null;
      },
      renderHTML: ({ colwidth }: Record<string, unknown>) =>
        Array.isArray(colwidth) ? { "data-colwidth": colwidth.join(",") } : {},
    },
    background: {
      default: null,
      parseHTML: (element: HTMLElement) => hexOf(element.style.backgroundColor),
      renderHTML: ({ background }: Record<string, unknown>) =>
        background ? { style: `background-color: ${String(background)}` } : {},
    },
  };
}

/**
 * Colours as `#rrggbb` and nothing else: a browser gives back `rgb(192, 0, 0)`
 * for what Word wrote as `#C00000`, and the server takes only the one form.
 */
const Ink = Color.extend({
  addGlobalAttributes: () => [
    {
      types: ["textStyle"],
      attributes: {
        color: {
          default: null,
          parseHTML: (element: HTMLElement) => hexOf(element.style.color),
          renderHTML: ({ color }: Record<string, unknown>) =>
            color ? { style: `color: ${String(color)}` } : {},
        },
      },
    },
  ],
});

/** What a highlight without a colour of its own is drawn in. */
const YELLOW = "#fff2a8";

const Marker = Highlight.extend({
  addAttributes: () => ({
    color: {
      default: null,
      parseHTML: (element: HTMLElement) =>
        hexOf(element.getAttribute("data-color")) ??
        hexOf(element.style.backgroundColor) ??
        YELLOW,
      renderHTML: ({ color }: Record<string, unknown>) =>
        color
          ? { "data-color": String(color), style: `background-color: ${String(color)}` }
          : {},
    },
  }),
});

/** A stretch set left to right with the punctuation that belongs to it. */
const Latin = Mark.create({
  name: "latin",
  inclusive: false,
  parseHTML: () => [{ tag: "span[data-latin]" }],
  renderHTML: () => ["span", { "data-latin": "true" }, 0],
});

export function documentExtensions(): Extensions {
  return [
    Document,
    Text,
    HardBreak,
    Paragraph.extend({ addAttributes: lineAttributes }),
    Heading.extend({
      addAttributes() {
        return { ...this.parent?.(), ...lineAttributes() };
      },
    }).configure({ levels: [1, 2, 3, 4] }),
    BulletList,
    OrderedList.extend({
      addAttributes: () => ({
        start: {
          default: 1,
          parseHTML: (element: HTMLElement) => Number(element.getAttribute("start")) || 1,
        },
      }),
    }),
    ListItem.extend({ content: `paragraph ${INNER}*` }),
    BoxTable,
    TableRow,
    TableCell.extend({ content: `${INNER}+`, addAttributes: cellAttributes }),
    TableHeader.extend({ content: `${INNER}+`, addAttributes: cellAttributes }),
    Bold,
    Italic,
    Underline,
    Strike,
    TextStyle,
    Ink,
    Marker.configure({ multicolor: true }),
    Latin,
    UndoRedo.configure({ depth: 500 }),
    Dropcursor.configure({ class: "doc-drop", color: false }),
    Gapcursor,
  ];
}
