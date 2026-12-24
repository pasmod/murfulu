/** The same lines, read the same way as `tests/test_document_schema.py` reads them. */

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { directionOf, latinStretches, withoutControls } from "../schema/latin";

interface Line {
  text: string;
  latin: string[];
  direction: string;
}

const { lines } = JSON.parse(
  readFileSync(join(process.cwd(), "../tests/document_lines.json"), "utf8"),
) as { lines: Line[] };

describe("a line with Latin in it", () => {
  it.each(lines)("$text", ({ text, latin, direction }) => {
    expect(latinStretches(text).map(({ from, to }) => text.slice(from, to))).toEqual(latin);
    expect(directionOf(text)).toBe(direction);
  });

  it("loses the marks nobody sees and nothing else", () => {
    expect(withoutControls("\u200eabi\u200e \u200fو\u200c می‌شود")).toBe("abi و\u200c می‌شود");
  });
});
