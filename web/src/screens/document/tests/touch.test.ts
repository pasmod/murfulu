/** A tap that the browser put into the wrong paragraph (see `schema/touch.ts`). */

import type { Editor } from "@tiptap/core";
import { afterEach, beforeEach, expect, it, vi } from "vitest";

import type { Content } from "../../../api/documents";
import { createEditor } from "../editor";

const line = (said: string): Content => ({
  type: "paragraph",
  content: [{ type: "text", text: said }],
});

let editor: Editor;

beforeEach(() => {
  vi.useFakeTimers();
  editor = createEditor({
    element: document.body.appendChild(document.createElement("div")),
    content: { type: "doc", content: [line("یک."), line("دو سه")] },
    editable: true,
  });
  vi.spyOn(editor.view, "hasFocus").mockReturnValue(true);
  // jsdom has no layout: every point is the end of the first paragraph.
  vi.spyOn(editor.view, "posAtCoords").mockReturnValue({ pos: 4, inside: 0, affinity: 0 });
});

afterEach(() => {
  editor.destroy();
  document.body.replaceChildren();
  vi.useRealTimers();
});

const tap = (detail = 1) => {
  editor.view.dom.dispatchEvent(new Event("touchend", { bubbles: true }));
  editor.view.dom.dispatchEvent(new MouseEvent("click", { bubbles: true, detail }));
};

it("puts the caret back into the paragraph that was touched", () => {
  editor.commands.setTextSelection(8);
  tap();
  vi.advanceTimersByTime(100);
  expect(editor.state.selection.head).toBe(4);
});

it("leaves the browser's place in the right paragraph alone", () => {
  editor.commands.setTextSelection(2);
  tap();
  vi.advanceTimersByTime(100);
  expect(editor.state.selection.head).toBe(2);
});

it("does not touch a selection, a double tap or a mouse", () => {
  editor.commands.setTextSelection({ from: 7, to: 9 });
  tap();
  vi.advanceTimersByTime(100);
  expect(editor.state.selection.empty).toBe(false);

  editor.commands.setTextSelection(8);
  tap(2);
  vi.advanceTimersByTime(1_000);
  editor.view.dom.dispatchEvent(new MouseEvent("click", { bubbles: true, detail: 1 }));
  vi.advanceTimersByTime(100);
  expect(editor.state.selection.head).toBe(8);
});
