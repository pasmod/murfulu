/**
 * The table: how it is drawn, and what the keys do in one.
 *
 * **It scrolls inside itself.** A six-column table does not fit a phone, and
 * the page must not go sideways for it, so every table stands in a box of its
 * own that does. The columns keep the proportions of the Word file.
 *
 * **An answer box is a table of one cell** (`box`), as in the Word file. The
 * keys that make a table grow do nothing there: Tab in the last cell adds a
 * row to a table, and in an answer box it would add a second, empty box.
 *
 * **The arrows follow the eye.** ProseMirror's own table keys take ← to mean
 * *back*, which in a right-to-left cell is the way forward: at the end of a
 * cell the caret went one letter back instead of on to the next cell.
 */

import { Table } from "@tiptap/extension-table";
import type { Node } from "@tiptap/pm/model";
import { Selection, TextSelection } from "@tiptap/pm/state";
import { CellSelection, cellAround, nextCell } from "@tiptap/pm/tables";
import type { NodeView } from "@tiptap/pm/view";
import type { Editor } from "@tiptap/core";

import { directionOf } from "./latin";

/** Whether this table is an answer box: one cell, or marked as one. */
export function isBox(table: Node): boolean {
  return Boolean(table.attrs.box) || (table.childCount === 1 && table.child(0).childCount === 1);
}

/** Each column's share of the width, in per cent. */
export function columnShares(table: Node): number[] {
  const widths: (number | null)[] = [];
  table.child(0).forEach((cell) => {
    const given = cell.attrs.colwidth as number[] | null;
    for (let at = 0; at < (cell.attrs.colspan as number); at += 1) {
      widths.push(given?.[at] ?? null);
    }
  });
  const known = widths.filter((one): one is number => one !== null);
  const middle = known.length ? known.reduce((a, b) => a + b, 0) / known.length : 1;
  const full = widths.map((one) => one ?? middle);
  const sum = full.reduce((a, b) => a + b, 0);
  return full.map((one) => Math.round((one / sum) * 10_000) / 100);
}

class TableView implements NodeView {
  readonly dom: HTMLElement;
  readonly contentDOM: HTMLElement;
  private readonly table: HTMLTableElement;
  private readonly columns: HTMLElement;
  private node: Node;

  constructor(node: Node, editable: boolean) {
    this.node = node;
    this.dom = document.createElement("div");
    this.table = this.dom.appendChild(document.createElement("table"));
    this.columns = this.table.appendChild(document.createElement("colgroup"));
    this.contentDOM = this.table.appendChild(document.createElement("tbody"));
    if (!editable) {
      // Only read, there is no caret to move into a wide table's far cells:
      // the box itself takes the focus, and the arrows scroll it.
      this.dom.tabIndex = 0;
      this.dom.setAttribute("role", "region");
      this.dom.setAttribute("aria-label", "جدول");
    }
    this.draw();
  }

  private draw(): void {
    const box = isBox(this.node);
    const shares = columnShares(this.node);
    this.dom.dataset.table = box ? "box" : "grid";
    this.table.style.setProperty("--doc-columns", String(shares.length));
    this.columns.replaceChildren(
      ...shares.map((share) => {
        const column = document.createElement("col");
        column.style.inlineSize = `${share}%`;
        return column;
      }),
    );
  }

  update(node: Node): boolean {
    if (node.type !== this.node.type) return false;
    this.node = node;
    this.draw();
    return true;
  }

  ignoreMutation(change: { type: string; target: globalThis.Node }): boolean {
    return (
      change.type === "attributes" &&
      (change.target === this.dom ||
        change.target === this.table ||
        this.columns.contains(change.target))
    );
  }
}

/** Whether the line the caret is in runs right to left. */
function runsLeftward(line: Node): boolean {
  return ((line.attrs.dir as string | null) ?? directionOf(line.textContent)) === "rtl";
}

/** ← or → at the edge of a cell, or a selection grown by one cell. */
function arrow(editor: Editor, side: "left" | "right", grow: boolean): boolean {
  const { view, state } = editor;
  const { selection } = state;
  if (selection instanceof CellSelection) {
    if (!grow) return false;
    const next = nextCell(selection.$headCell, "horiz", side === "left" ? 1 : -1);
    if (next) {
      view.dispatch(state.tr.setSelection(new CellSelection(selection.$anchorCell, next)));
    }
    return true;
  }
  if (!(selection instanceof TextSelection) || !cellAround(selection.$head)) return false;
  if (!grow && !selection.empty) return false;
  if (!view.endOfTextblock(side)) return false;
  const onwards = (side === "left") === runsLeftward(selection.$head.parent);
  const { $head } = selection;
  if (grow) {
    const cell = cellAround($head)!;
    const within = state.doc.resolve(onwards ? $head.after() : $head.before());
    // Only where the cell ends; between two of its lines the browser knows.
    if (within.parent !== cell.nodeAfter) return false;
    if (within.index() !== (onwards ? within.parent.childCount : 0)) return false;
    const next = nextCell(cell, "horiz", side === "left" ? 1 : -1);
    if (next) view.dispatch(state.tr.setSelection(new CellSelection(cell, next)));
    return true;
  }
  const edge = state.doc.resolve(onwards ? $head.after() : $head.before());
  const next = Selection.findFrom(edge, onwards ? 1 : -1);
  if (next) view.dispatch(state.tr.setSelection(next).scrollIntoView());
  return true;
}

/** Tab in an answer box: on to the text after it. */
function leaveBox(editor: Editor, back: boolean): boolean {
  const { $head } = editor.state.selection;
  for (let depth = $head.depth; depth > 0; depth -= 1) {
    if ($head.node(depth).type.name !== "table") continue;
    if (!isBox($head.node(depth))) return false;
    const edge = editor.state.doc.resolve(back ? $head.before(depth) : $head.after(depth));
    const next = Selection.findFrom(edge, back ? -1 : 1, true);
    if (next) editor.view.dispatch(editor.state.tr.setSelection(next).scrollIntoView());
    return true;
  }
  return false;
}

export const BoxTable = Table.extend({
  // Before the keys of `prosemirror-tables`, which would answer first.
  priority: 1100,

  addAttributes() {
    return {
      box: {
        default: null,
        parseHTML: (element: HTMLElement) =>
          element.getAttribute("data-box") === "true" ? true : null,
        renderHTML: ({ box }: Record<string, unknown>) =>
          box ? { "data-box": "true" } : {},
      },
      twin: { default: null, rendered: false },
    };
  },

  addNodeView() {
    return ({ node, editor }) => new TableView(node, editor.isEditable);
  },

  addKeyboardShortcuts() {
    const inherited = this.parent?.() ?? {};
    const { editor } = this;
    return {
      ...inherited,
      Tab: (props) => leaveBox(editor, false) || (inherited.Tab?.(props) ?? false),
      "Shift-Tab": (props) =>
        leaveBox(editor, true) || (inherited["Shift-Tab"]?.(props) ?? false),
      ArrowLeft: () => arrow(editor, "left", false),
      ArrowRight: () => arrow(editor, "right", false),
      "Shift-ArrowLeft": () => arrow(editor, "left", true),
      "Shift-ArrowRight": () => arrow(editor, "right", true),
    };
  },
});
