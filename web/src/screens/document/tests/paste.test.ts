/** What Word puts on the clipboard, and what is left of it. Invented text. */

import type { Editor } from "@tiptap/core";
import { afterEach, describe, expect, it } from "vitest";

import type { Content } from "../../../api/documents";
import { createEditor } from "../editor";
import { lean } from "../saving/pack";
import { cleanPasted } from "../schema/paste";

let editor: Editor | null = null;

/** The document after pasting *html* into an empty one. */
function pasted(html: string): Content[] {
  editor = createEditor({
    element: document.body.appendChild(document.createElement("div")),
    content: { type: "doc", content: [{ type: "paragraph" }] },
    editable: true,
  });
  // jsdom has no clipboard event of its own.
  editor.view.pasteHTML(html, new Event("paste") as ClipboardEvent);
  return lean(editor.getJSON()).content!;
}

afterEach(() => {
  editor?.destroy();
  document.body.replaceChildren();
});

const WORD = `<html xmlns:o="urn:schemas-microsoft-com:office:office"><head>
<style><!-- p.MsoNormal {margin:0cm; font-family:"Calibri"} --></style>
<!--[if gte mso 9]><xml><w:WordDocument>rubbish</w:WordDocument></xml><![endif]--></head>
<body lang=DE style='tab-interval:35.4pt'><!--StartFragment-->`;

describe("a paste from Word", () => {
  it("leaves the words, what was made bold, and none of the rest", () => {
    const made = pasted(`${WORD}
<p class=MsoNormal dir=RTL style='text-align:right;direction:rtl'><span lang=FA
style='font-family:"Arial",sans-serif;color:black'>این&nbsp;یک </span><b><span lang=FA
style='color:#C00000'>آزمایش</span></b><span dir=LTR></span><span lang=EN-US dir=LTR
style='mso-bidi-language:FA'><span dir=LTR></span>\u200eKetāb\u200e</span><o:p></o:p></p>
<p class=MsoNormal dir=RTL><o:p>&nbsp;</o:p></p><!--EndFragment--></body></html>`);
    expect(made[0]).toEqual({
      type: "paragraph",
      content: [
        { type: "text", text: "این یک " },
        {
          type: "text",
          text: "آزمایش",
          marks: [
            { type: "textStyle", attrs: { color: "#c00000" } },
            { type: "bold" },
          ],
        },
        { type: "text", text: "Ketāb" },
      ],
    });
    expect(JSON.stringify(made)).not.toMatch(/rubbish|Mso|Calibri/);
  });

  it("makes lists of Word's paragraphs that look like lists", () => {
    const point = (level: number, sign: string, said: string) =>
      `<p class=MsoListParagraph dir=RTL style='mso-list:l0 level${level} lfo1'><![if !supportLists]><span
style='font-family:Symbol'><span style='mso-list:Ignore'>${sign}<span style='font:7.0pt "Times New Roman"'>&nbsp;&nbsp;
</span></span></span><![endif]><span lang=FA>${said}</span></p>`;
    const made = pasted(
      `${WORD}${point(1, "·", "یک")}${point(2, "o", "درون")}${point(1, "·", "دو")}<p>میان</p>${point(1, "1.", "نخست")}</body>`,
    );
    expect(made.map((one) => one.type)).toEqual(["bulletList", "paragraph", "orderedList"]);
    const [first, second] = made[0]!.content!;
    expect(first!.content!.map((one) => one.type)).toEqual(["paragraph", "bulletList"]);
    expect(JSON.stringify(first)).toContain("درون");
    expect(JSON.stringify(made)).not.toMatch(/·|1\./);
    expect(second!.content![0]!.content![0]!.text).toBe("دو");
  });

  it("keeps a table, its head row and its shading, and opens one inside a cell", () => {
    const made = pasted(`${WORD}<table class=MsoTableGrid border=1 style='border-collapse:collapse'>
<thead><tr><td width=100 style='background:#E6EFF5'><p class=MsoNormal><b>سر</b></p></td></tr></thead>
<tr><td width=100 style='width:75pt'><p>یک</p><table><tr><td><p>درون</p></td></tr></table></td></tr>
</table></body>`);
    const table = made.find((one) => one.type === "table")!;
    const [head, body] = table.content!;
    expect(head!.content![0]!.type).toBe("tableHeader");
    expect(head!.content![0]!.attrs).toEqual({ background: "#e6eff5" });
    expect(body!.content![0]!.content!.map((one) => one.content?.[0]?.text)).toEqual([
      "یک",
      "درون",
    ]);
  });

  it("loses nothing of a table inside a cell, whatever is in it", () => {
    const made = pasted(`<table><tr><td>پیش<table>
<tr><td><h2>سرخط</h2><p>متن</p><ul><li>نکته</li></ul></td><td>آزاد <b>درشت</b><p>پس</p></td></tr>
<tr><td><p>بیرونی</p><table><tr><td>درونی‌ترین</td></tr></table></td></tr>
</table></td></tr></table>`);
    const said = JSON.stringify(made);
    const order = ["پیش", "سرخط", "متن", "نکته", "آزاد", "درشت", "پس", "بیرونی", "درونی‌ترین"];
    const places = order.map((one) => said.indexOf(one));
    expect(places).not.toContain(-1);
    expect([...places].sort((one, other) => one - other)).toEqual(places);
    expect(said.match(/"table"/g)).toHaveLength(1);
  });

  it("writes a highlight the way the server takes it", () => {
    const made = pasted(`${WORD}<p><span style='background:yellow;mso-highlight:yellow'>نشان</span>
<span style='background:rgb(213,240,220)'>سبز</span> <mark>ساده</mark></p></body>`);
    const colours = made[0]!.content!.flatMap((one) =>
      (one.marks ?? []).map((mark) => mark.attrs?.color),
    );
    expect(colours).toEqual(["#ffff00", "#d5f0dc", "#fff2a8"]);
  });

  it("turns Word's title into ours, and drops colours of a heading", () => {
    const made = pasted(
      `${WORD}<p class=MsoTitle><span style='color:#2F5496'>عنوان</span></p><h2 style='color:#2F5496'>بخش</h2></body>`,
    );
    expect(made.slice(0, 2)).toEqual([
      { type: "heading", attrs: { level: 1 }, content: [{ type: "text", text: "عنوان" }] },
      { type: "heading", attrs: { level: 2 }, content: [{ type: "text", text: "بخش" }] },
    ]);
  });
});

describe("a paste from anywhere", () => {
  it("runs nothing and fetches nothing", () => {
    const clean = cleanPasted(
      `<p onclick="x()">متن<script>x()</script><img src="https://example.org/a.png" onerror="x()"><a href="javascript:x()">پیوند</a></p><iframe src="https://example.org"></iframe>`,
    );
    expect(clean).not.toMatch(/script>|<img|iframe|example\.org\/a/);
    const made = pasted(
      `<p onclick="x()">متن<script>x()</script><img src="https://example.org/a.png"><a href="javascript:x()">پیوند</a></p>`,
    );
    expect(made[0]).toEqual({ type: "paragraph", content: [{ type: "text", text: "متنپیوند" }] });
  });

  it("keeps our own attributes in our own copy", () => {
    const box = {
      type: "doc",
      content: [
        {
          type: "table",
          attrs: { box: true },
          content: [
            {
              type: "tableRow",
              content: [
                {
                  type: "tableCell",
                  attrs: { background: "#f1f6fa", colwidth: [600] },
                  content: [{ type: "paragraph", content: [{ type: "text", text: "پاسخ" }] }],
                },
              ],
            },
          ],
        },
        { type: "paragraph", attrs: { align: "center" }, content: [{ type: "text", text: "پس" }] },
      ],
    };
    const from = createEditor({
      element: document.body.appendChild(document.createElement("div")),
      content: box,
      editable: true,
    });
    from.commands.selectAll();
    const { dom } = from.view.serializeForClipboard(from.state.selection.content());
    from.destroy();
    const made = pasted(dom.innerHTML);
    expect(made.slice(0, 2)).toEqual(box.content);
  });
});
