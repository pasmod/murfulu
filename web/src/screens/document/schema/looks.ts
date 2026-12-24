/**
 * What the page draws on top of the text without the text knowing: the Latin
 * stretches, which way each line runs, the empty lines that only make room,
 * and the label on a second version of a paragraph.
 *
 * All of it is recomputed from the document, so none of it is ever saved, and
 * a word changed from Persian to Latin turns around as it is typed.
 */

import { Extension } from "@tiptap/core";
import type { Node } from "@tiptap/pm/model";
import { Plugin, PluginKey } from "@tiptap/pm/state";
import { Decoration, DecorationSet, type EditorView } from "@tiptap/pm/view";

import { directionOf, latinStretches } from "./latin";

/** A line break in a paragraph, as one character no pattern matches. */
const BREAK = "\n";

function look(line: Node, at: number, into: Decoration[]): void {
  const text = line.textBetween(0, line.content.size, undefined, BREAK);
  const dir = (line.attrs.dir as string | null) ?? directionOf(text);
  // Persian is the page's own direction; only the other one is written out.
  if (dir === "ltr") into.push(Decoration.node(at, at + line.nodeSize, { dir }));
  for (const { from, to } of latinStretches(text)) {
    into.push(
      Decoration.inline(at + 1 + from, at + 1 + to, {
        class: "doc-latin",
        lang: "fa-Latn",
        dir: "ltr",
      }),
    );
  }
}

/** Whether an empty line only makes room above or below a table. */
function isGap(document: Node, line: Node, index: number): boolean {
  if (line.type.name !== "paragraph" || line.content.size) return false;
  const near = [index - 1, index + 1].map((at) =>
    at >= 0 && at < document.childCount ? document.child(at) : null,
  );
  return near.some((one) => one?.type.name === "table");
}

function twinLabel(view: EditorView, position: () => number | undefined): HTMLElement {
  const label = document.createElement("div");
  label.className = "doc-twin";
  label.contentEditable = "false";
  const said = label.appendChild(document.createElement("span"));
  said.textContent = "نسخهٔ دیگرِ همین بند";
  const button = label.appendChild(document.createElement("button"));
  button.type = "button";
  button.textContent = "برداشتن این نشان";
  button.addEventListener("click", () => {
    const at = position();
    if (at === undefined) return;
    const node = view.state.doc.nodeAt(at);
    if (!node) return;
    view.dispatch(view.state.tr.setNodeAttribute(at, "twin", null));
    view.focus();
  });
  return label;
}

function decorate(document: Node, editable: boolean): DecorationSet {
  const made: Decoration[] = [];
  document.forEach((node, at, index) => {
    if (isGap(document, node, index)) {
      made.push(Decoration.node(at, at + node.nodeSize, { class: "doc-gap" }));
    }
  });
  document.descendants((node, at) => {
    if (node.attrs.twin) {
      made.push(
        Decoration.node(at, at + node.nodeSize, { class: "doc-second" }),
        ...(editable
          ? [
              Decoration.widget(at, twinLabel, {
                side: -1,
                key: "twin",
                ignoreSelection: true,
                stopEvent: () => true,
              }),
            ]
          : []),
      );
    }
    if (!node.isTextblock) return true;
    look(node, at, made);
    return false;
  });
  return DecorationSet.create(document, made);
}

const KEY = new PluginKey<DecorationSet>("looks");

export const Looks = Extension.create({
  name: "looks",
  addProseMirrorPlugins() {
    const { editor } = this;
    return [
      new Plugin<DecorationSet>({
        key: KEY,
        state: {
          init: (_, state) => decorate(state.doc, editor.options.editable),
          apply: (change, before) =>
            change.docChanged ? decorate(change.doc, editor.options.editable) : before,
        },
        props: { decorations: (state) => KEY.getState(state) },
      }),
    ];
  },
});
