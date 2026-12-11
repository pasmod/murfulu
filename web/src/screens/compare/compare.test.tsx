/** The Daneshnameh sample beside a machine's Latin: what the reader is told. */

import { screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { SecondReading } from "../../api/secondReading";
import { renderApp } from "../../test/render";

const BODY: SecondReading = {
  source: {
    file: "Daneshnameh_Behnevis_Sample_10p.docx",
    sha256: "f65c18c1",
    received: "2026-12-10",
    latin: "made with an AI model",
  },
  totals: { words: 4, same: 2, reading: 1, stressed_i: 1 },
  kinds: [
    {
      key: "reading",
      rule: null,
      side: "none",
      label_fa: "خوانش",
      what_fa: "دو نسخه واژه را دوگونه خوانده‌اند.",
      question: null,
    },
    {
      key: "stressed_i",
      rule: "19",
      side: "open",
      label_fa: "‎-í تکیه‌دار",
      what_fa: "ی ناآشنایی تکیه دارد.",
      question: null,
    },
  ],
  pages: [
    {
      page: 1,
      paragraphs: [
        {
          fa: "هر علمى را چیزى هست.",
          ai: "Har Elmírā Čizí hast.",
          ours: "Har alamirā Čizi hast.",
          ai_tokens: [
            ["Har", null],
            ["Elmírā", "reading"],
            ["Čizí", "stressed_i"],
            ["hast.", null],
          ],
          ours_tokens: [
            ["Har", null],
            ["alamirā", "reading"],
            ["Čizi", "stressed_i"],
            ["hast.", null],
          ],
          differences: [
            { ai: "Elmírā", ours: "alamirā", kind: "reading" },
            { ai: "Čizí", ours: "Čizi", kind: "stressed_i" },
          ],
        },
      ],
    },
  ],
};

describe("the comparison with the machine's Latin", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("says the Latin is no reference before any number, and counts agreement", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify(BODY), { status: 200 })),
    );
    renderApp("/texts/compare");
    const caveat = await screen.findByText("نسخهٔ هوش مصنوعی مرجع نیست.");
    const headline = screen.getByText(/همداستان‌اند/);
    expect(
      caveat.compareDocumentPosition(headline) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
    expect(headline).toHaveTextContent("۵۰٫۰٪");
  });

  it("names the rule that decides a difference, by the book's own number", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify(BODY), { status: 200 })),
    );
    renderApp("/texts/compare");
    expect(await screen.findByText(/دستور ۱۹ · دستور روشن است/)).toBeInTheDocument();
    expect(screen.getAllByText(/دستور نوشتن در آن داوری نمی‌کند/).length).toBeGreaterThan(0);
    expect(screen.getByText("هر علمى را چیزى هست.")).toBeInTheDocument();
    expect(screen.getAllByTitle("خوانش")).toHaveLength(2);
  });

  it("says when the model is not there", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response("{}", { status: 503 })),
    );
    renderApp("/texts/compare");
    expect(await screen.findByText(/مدل بهنویس در دسترس نیست/)).toBeInTheDocument();
  });
});
