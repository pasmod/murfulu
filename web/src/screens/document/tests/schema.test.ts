/**
 * The editor's schema against the server's allowlist, and what the page draws.
 *
 * A name that is only here is typed, saved and gone after a reload; a name
 * that is only there makes a stored document unreadable. Both lists are read
 * from their sources, so neither can move alone.
 */

import type { Editor } from "@tiptap/core";
import { getSchema } from "@tiptap/core";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { Content } from "../../../api/documents";
import { createEditor, show } from "../editor";
import { documentExtensions, hexOf } from "../schema/nodes";
import { columnShares } from "../schema/table";

const SERVER = readFileSync(
  join(process.cwd(), "../src/murfulu/documents/schema.py"),
  "utf8",
);

const text = (said: string, ...marks: object[]): Content => ({
  type: "text",
  text: said,
  ...(marks.length ? { marks: marks as Content["marks"] } : {}),
});
const line = (...content: Content[]): Content => ({ type: "paragraph", content });
const doc = (...content: Content[]): Content => ({ type: "doc", content });

let editor: Editor | null = null;

function opened(content: Content, onWritten = vi.fn()): Editor {
  editor = createEditor({
    element: document.body.appendChild(document.createElement("div")),
    content,
    editable: true,
    onWritten,
  });
  return editor;
}

function press(on: Editor, key: string): void {
  const event = new KeyboardEvent("keydown", { key });
  on.view.someProp("handleKeyDown", (handle) => handle(on.view, event));
}

afterEach(() => {
  editor?.destroy();
  editor = null;
  document.body.replaceChildren();
});

describe("the schema", () => {
  const schema = getSchema(documentExtensions());

  it("has the server's marks and no other", () => {
    const block = /^MARKS[^=]*= \{([\s\S]*?)^\}/m.exec(SERVER)![1]!;
    const theirs = [...block.matchAll(/^ {4}"(\w+)":/gm)].map((one) => one[1]);
    expect(Object.keys(schema.marks).sort()).toEqual(theirs.sort());
  });

  it("has the server's attributes and no other", () => {
    const names = (block: string) =>
      [...block.matchAll(/"(\w+)": _/g)].map((one) => one[1]!).sort();
    const lines = names(/^_LINE[^=]*= \{([\s\S]*?)^\}/m.exec(SERVER)![1]!);
    expect(Object.keys(schema.nodes.paragraph!.spec.attrs!).sort()).toEqual(lines);
    expect(Object.keys(schema.nodes.heading!.spec.attrs!).sort()).toEqual(
      [...lines, "level"].sort(),
    );
    const cell = names(/^ {4}"tableCell": \{([\s\S]*?)^ {4}\}/m.exec(SERVER)![1]!);
    expect(Object.keys(schema.nodes.tableCell!.spec.attrs!).sort()).toEqual(cell);
    expect(Object.keys(schema.nodes.tableHeader!.spec.attrs!).sort()).toEqual(cell);
    expect(Object.keys(schema.nodes.table!.spec.attrs!).sort()).toEqual(["box", "twin"]);
    expect(Object.keys(schema.nodes.orderedList!.spec.attrs!)).toEqual(["start"]);
  });

  it("has no table inside a table, no picture and no link", () => {
    expect(schema.nodes.tableCell!.contentMatch.matchType(schema.nodes.table!)).toBeNull();
    expect(Object.keys(schema.nodes)).not.toContain("image");
    expect(Object.keys(schema.marks)).not.toContain("link");
  });
});

describe("opening a text", () => {
  it("shows it as it is, and that is not writing", () => {
    const written = vi.fn();
    const given = doc(line(text("یک")), line());
    const shown = opened(given, written);
    expect(shown.getText()).toContain("یک");
    expect(written).not.toHaveBeenCalled();
  });

  it("refuses one it cannot read, instead of an empty page that saves itself", () => {
    expect(() => opened(doc({ type: "nonsense" }))).toThrow();
    expect(() => opened(doc({ type: "tableRow" }))).toThrow();
  });
});

describe("what is typed", () => {
  it("stays as typed: a star and a hyphen are the linguist's own signs", () => {
    const shown = opened(doc(line()));
    for (const letter of "*raft* - ") shown.commands.insertContent({ type: "text", text: letter });
    expect(shown.getJSON().content![0]!.type).toBe("paragraph");
    expect(shown.getText()).toBe("*raft* - ");
  });
});

describe("how it is drawn", () => {
  it("sets Latin apart and turns a Latin line around", () => {
    const shown = opened(doc(line(text("واژهٔ Ketāb است")), line(text("Ketāb xub ast."))));
    const [first, second] = [...shown.view.dom.querySelectorAll("p")];
    expect(first!.getAttribute("dir")).toBeNull();
    expect(first!.querySelector(".doc-latin")!.textContent).toBe("Ketāb");
    expect(second!.getAttribute("dir")).toBe("ltr");
    // Nothing of it is in the text that is saved.
    expect(JSON.stringify(shown.getJSON())).not.toMatch(/doc-latin|"ltr"/);
  });

  it("labels the second of two versions, and takes the mark off on a press", () => {
    const written = vi.fn();
    const shown = opened(
      doc(line(text("یک")), { ...line(text("دو")), attrs: { twin: true } }),
      written,
    );
    const label = shown.view.dom.querySelector(".doc-twin")!;
    expect(label.textContent).toContain("نسخهٔ دیگرِ همین بند");
    label.querySelector("button")!.click();
    expect(shown.view.dom.querySelector(".doc-twin")).toBeNull();
    expect(shown.getText()).toContain("دو");
    expect(written).toHaveBeenCalledOnce();
  });
});

describe("a table", () => {
  const cell = (said: string, width?: number): Content => ({
    type: "tableCell",
    attrs: width ? { colwidth: [width] } : {},
    content: [line(text(said))],
  });
  const table = (...rows: Content[][]): Content => ({
    type: "table",
    content: rows.map((content) => ({ type: "tableRow", content })),
  });

  it("keeps the proportions of its columns", () => {
    const shown = opened(doc(table([cell("یک", 100), cell("دو", 300)])));
    expect(columnShares(shown.state.doc.child(0))).toEqual([25, 75]);
    const columns = shown.view.dom.querySelectorAll("col");
    expect(columns).toHaveLength(2);
  });

  it("grows by a row on Tab in its last cell; an answer box does not", () => {
    const grid = opened(doc(table([cell("یک"), cell("دو")]), line(text("پس"))));
    grid.commands.setTextSelection(10);
    press(grid, "Tab");
    expect(grid.state.doc.child(0).childCount).toBe(2);
    grid.destroy();

    const box = opened(doc(table([cell("پاسخ")]), line(text("پس"))));
    box.commands.setTextSelection(6);
    press(box, "Tab");
    expect(box.state.doc.child(0).childCount).toBe(1);
    expect(box.state.selection.$head.parent.textContent).toBe("پس");
  });
});

describe("another window's writing", () => {
  const before = doc(line(text("یک")), line(text("دو")), line(text("سه")));

  it("comes in without moving the caret or being taken for ours", () => {
    const written = vi.fn();
    const shown = opened(before, written);
    shown.commands.setTextSelection(6);
    show(shown, doc(line(text("نو")), line(text("یک و نیم")), line(text("دو")), line(text("سه"))));
    expect(shown.getText({ blockSeparator: "|" })).toBe("نو|یک و نیم|دو|سه");
    expect(shown.state.selection.$head.parent.textContent).toBe("دو");
    expect(shown.state.selection.$head.parentOffset).toBe(1);
    expect(written).not.toHaveBeenCalled();
  });

  it("arrives exactly and soon when every line of a very long text is another", () => {
    const long = (sign: string) =>
      doc(...Array.from({ length: 1500 }, (_, at) => line(text(`${sign} ${at}`))));
    const next = long("ب");
    const shown = opened(long("الف"));
    show(shown, next);
    expect(shown.state.doc.eq(shown.schema.nodeFromJSON(next))).toBe(true);
  });

  it("is not undone by our undo", () => {
    const shown = opened(before);
    shown.chain().setTextSelection(3).insertContent({ type: "text", text: "!" }).run();
    show(shown, doc(line(text("یک!")), line(text("دو")), line(text("سه و چهار"))));
    shown.commands.undo();
    expect(shown.getText({ blockSeparator: "|" })).toBe("یک|دو|سه و چهار");
  });

  it.each([
    ["nothing left", doc(line())],
    ["another order", doc(line(text("سه")), line(text("یک")), line(text("دو")))],
    ["a repeated letter", doc(line(text("یک")), line(text("ددو")), line(text("سسه")))],
    ["another kind", doc({ type: "heading", attrs: { level: 2 }, content: [text("یک")] })],
    ["a mark", doc(line(text("یک", { type: "bold" })), line(text("دو")), line(text("سه")))],
  ])("arrives exactly: %s", (_, next) => {
    const shown = opened(before);
    show(shown, next);
    expect(shown.state.doc.eq(shown.schema.nodeFromJSON(next))).toBe(true);
  });
});

describe("a colour", () => {
  it.each([
    ["rgb(170, 0, 0)", "#aa0000"],
    ["#A00", "#aa0000"],
    ["rgba(1, 2, 3, 0.5)", null],
    ["url(x)", null],
    ["", null],
  ])("%s", (given, hex) => {
    expect(hexOf(given)).toBe(hex);
  });
});
