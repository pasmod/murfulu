/**
 * The meaning-sentence screen.
 *
 * What matters: the waiting drafts come first, a placeholder reads as a marked
 * word rather than raw braces, each decision is sent as what he chose, and a
 * decided sentence stays on screen with what he decided.
 */

import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import type { Example, Sentence, Sentences } from "../../api/meanings";
import { renderApp } from "../../test/render";

const NAMAKDAN: Example = {
  fa: "نمکدان",
  latin: "Namakdān",
  gloss_fa: "ظرفی که نمک را در آن نگه می‌دارند.",
  table: true,
  corpus: { count: 311, texts: 304, authors: 65 },
  dehkhoda: true,
  fits: true,
};

const BIGANE: Example = {
  fa: "بیگانه",
  latin: "bigāne",
  gloss_fa: "کسی که از ما نیست.",
  table: true,
  corpus: { count: 3389, texts: 2976, authors: 198 },
  dehkhoda: true,
  fits: false,
};

const XASHMIDAN: Example = {
  fa: "خشمیدن",
  latin: "xašmidan",
  gloss_fa: "به خشم دچار شدن.",
  table: true,
  corpus: null,
  dehkhoda: false,
  fits: true,
  also: [{ fa: "خشم‌یدن", corpus: { count: 2, texts: 2, authors: 1 } }],
};

function sentence(over: Partial<Sentence> = {}): Sentence {
  return {
    id: 1,
    rule_id: "N-048",
    sense: "vessel",
    position: 0,
    draft_fa: "ظرف یا جایی که {پایه} را در آن نگه می‌دارند",
    text_fa: null,
    state: "draft",
    note_en: null,
    examples: [NAMAKDAN, BIGANE, XASHMIDAN],
    examples_note_fa: "نمونهٔ دیگری نیافتیم.",
    accepted_examples: null,
    rule: {
      id: "N-048",
      number: "170",
      kind: "suffix",
      affix: "-dān",
      label_fa: "نام + -dān",
      explanation_fa: null,
      examples: ["Namakdān"],
      input_types: ["nam"],
      output_types: ["nam"],
      active: true,
    },
    decisions: [],
    ...over,
  };
}

function list(rows: Sentence[]): Sentences {
  const counts = { draft: 0, accepted: 0, rejected: 0, withdrawn: 0 };
  for (const one of rows) counts[one.state] += 1;
  return {
    count: rows.length,
    counts,
    placeholders: {
      base: "{پایه}",
      base_meaning: "{معنای پایه}",
      verb: "{کارواژه}",
      does: "{می\u200cکند}",
    },
    deciding_as: "site",
    sentences: rows,
  };
}

describe("the meaning-sentence screen", () => {
  let sent: { url: string; body: unknown }[];

  beforeEach(() => {
    vi.restoreAllMocks();
    sent = [];
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  function serve(
    body: Sentences,
    after: (given: { action: string; text_fa?: string | null }) => Sentence,
  ) {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (init?.method === "POST") {
          const given = JSON.parse(String(init.body));
          sent.push({ url, body: given });
          return new Response(JSON.stringify(after(given)), { status: 201 });
        }
        if (url.includes("/meanings")) {
          return new Response(JSON.stringify(body), { status: 200 });
        }
        return new Response(JSON.stringify({ numbers: {} }), { status: 200 });
      }),
    );
  }

  it("shows the waiting drafts with the base as a marked word", async () => {
    serve(list([sentence()]), () => sentence());
    renderApp("/meanings");
    expect(
      await screen.findByText("ظرف یا جایی که", { exact: false }),
    ).toBeInTheDocument();
    const slot = document.querySelector('[data-slot="{پایه}"]');
    expect(slot?.textContent).toBe("پایه");
    expect(document.body.textContent).not.toContain("{پایه} را");
    expect(screen.getAllByText("-dān").length).toBeGreaterThan(0);
  });

  it("sends an acceptance and keeps the card on screen, decided", async () => {
    serve(list([sentence()]), () =>
      sentence({
        state: "accepted",
        text_fa: sentence().draft_fa,
        decisions: [
          {
            action: "accept",
            text_fa: null,
            note_fa: null,
            draft_fa: sentence().draft_fa,
            draft_examples: sentence().examples,
            examples: null,
            created_at: null,
          },
        ],
      }),
    );
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: "پذیرفتن" }),
    );
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.url).toContain("/meanings/1/decision");
    expect(sent[0]?.body).toMatchObject({
      action: "accept",
      text_fa: null,
      draft_fa: sentence().draft_fa,
      draft_examples: sentence().examples,
      draft_examples_note_fa: "نمونهٔ دیگری نیافتیم.",
      examples: null,
    });
    expect(await screen.findByText("پذیرفتید.")).toBeInTheDocument();
  });

  it("keeps the draft's examples under the draft once he has corrected them", async () => {
    // His version shows with his wording; «پذیرفتن پیش‌نویس» takes the draft
    // and the examples under it, which are what it sends.
    const his = { ...NAMAKDAN, gloss_fa: "ظرف نمک." };
    const corrected = sentence({
      state: "accepted",
      text_fa: "ظرفی برای {پایه}",
      accepted_examples: [his],
      decisions: [
        {
          action: "correct",
          text_fa: "ظرفی برای {پایه}",
          note_fa: null,
          draft_fa: sentence().draft_fa,
          draft_examples: sentence().examples,
          examples: [his],
          created_at: null,
        },
      ],
    });
    serve(list([corrected]), () => corrected);
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: /پذیرفته/ }),
    );
    expect(await screen.findByText("ظرف نمک.")).toBeInTheDocument();
    expect(
      screen.getByText("ظرفی که نمک را در آن نگه می‌دارند."),
    ).toBeInTheDocument();
    expect(screen.getByText("کسی که از ما نیست.")).toBeInTheDocument();
    await userEvent.click(
      screen.getByRole("button", { name: "پذیرفتن پیش‌نویس" }),
    );
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.body).toMatchObject({
      action: "accept",
      draft_examples: sentence().examples,
      examples: null,
    });
  });

  it("offers the draft again when he corrected only the examples", async () => {
    const his = { ...NAMAKDAN, gloss_fa: "ظرف نمک." };
    const examplesOnly = sentence({
      state: "accepted",
      text_fa: sentence().draft_fa,
      accepted_examples: [his],
      decisions: [
        {
          action: "correct",
          text_fa: sentence().draft_fa,
          note_fa: null,
          draft_fa: sentence().draft_fa,
          draft_examples: sentence().examples,
          examples: [his],
          created_at: null,
        },
      ],
    });
    serve(list([examplesOnly]), () => examplesOnly);
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: /پذیرفته/ }),
    );
    expect(
      await screen.findByRole("button", { name: "پذیرفتن پیش‌نویس" }),
    ).toBeInTheDocument();
  });

  it("sends his own wording as a correction", async () => {
    serve(list([sentence()]), (given) =>
      sentence({
        state: "accepted",
        text_fa: given.text_fa ?? null,
        decisions: [
          {
            action: "correct",
            text_fa: given.text_fa ?? null,
            note_fa: null,
            draft_fa: sentence().draft_fa,
            draft_examples: sentence().examples,
            examples: null,
            created_at: null,
          },
        ],
      }),
    );
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: "درست کردن" }),
    );
    const area = screen.getByRole("textbox", { name: /نوشتهٔ درست/ });
    await userEvent.clear(area);
    await userEvent.type(area, "ظرفِ {{پایه}");
    await userEvent.click(
      screen.getByRole("button", { name: "ثبت نوشتهٔ درست" }),
    );
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.body).toMatchObject({
      action: "correct",
      text_fa: "ظرفِ {پایه}",
    });
    expect(
      await screen.findByText("با این نوشته پذیرفتید:"),
    ).toBeInTheDocument();
  });

  it("sends a setting-aside", async () => {
    serve(list([sentence()]), () =>
      sentence({
        state: "rejected",
        decisions: [
          {
            action: "reject",
            text_fa: null,
            note_fa: "نه",
            draft_fa: sentence().draft_fa,
            draft_examples: sentence().examples,
            examples: null,
            created_at: null,
          },
        ],
      }),
    );
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: "افزودن یادداشت" }),
    );
    await userEvent.type(
      screen.getByRole("textbox", { name: /یادداشت/ }),
      "نه",
    );
    await userEvent.click(screen.getByRole("button", { name: "کنار گذاشتن" }));
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.body).toMatchObject({ action: "reject", note_fa: "نه" });
    expect(await screen.findByText("کنار گذاشتید.")).toBeInTheDocument();
  });

  it("shows each example with its explanation and its source", async () => {
    serve(list([sentence()]), () => sentence());
    renderApp("/meanings");
    expect(await screen.findByText("نمکدان")).toBeInTheDocument();
    expect(
      screen.getByText("ظرفی که نمک را در آن نگه می‌دارند."),
    ).toBeInTheDocument();
    const text = document.body.textContent ?? "";
    expect(text).toContain(
      "جدول ۲ دسامبر · پیکره: ۳۱۱ بار در ۳۰۴ متن از ۶۵ پدیدآورنده · دهخدا دارد",
    );
    expect(text).toContain("در پیکره به این املا دیده نشد");
    expect(text).toContain("(و «خشم‌یدن» ۲ بار)");
    expect(text).toContain("دهخدا این املا را ندارد");
    expect(text).toContain("نمونهٔ دیگری نیافتیم.");
    // The word the sentence does not fit is marked, not hidden.
    const misfit = screen.getByText("بیگانه").closest("li");
    expect(misfit?.getAttribute("data-fits")).toBe("no");
    expect(misfit?.textContent).toContain("جمله بر این نمونه نمی‌نشیند");
    expect(
      screen.getByText("نمکدان").closest("li")?.getAttribute("data-fits"),
    ).toBeNull();
  });

  it("says which bases a sentence is for, where the rule's senses differ by them", async () => {
    serve(
      list([
        sentence({
          id: 7,
          rule_id: "N-106",
          sense: "verb",
          draft_fa: "کسی یا چیزی که کم {می‌کند}",
          base_kinds: ["karbon_do"],
          base_kinds_fa: ["کنون‌کاربن"],
        }),
        sentence(),
      ]),
      () => sentence(),
    );
    renderApp("/meanings");
    expect(
      await screen.findByText(/این جمله تنها برای پایه‌ای است که کنون‌کاربن/),
    ).toBeInTheDocument();
    // A sentence for every base says nothing about bases.
    expect(screen.getAllByText(/این جمله تنها برای پایه‌ای است/)).toHaveLength(1);
  });

  it("sends the bases it showed with a decision, so a changed scope is refused", async () => {
    const kam = sentence({
      id: 7,
      rule_id: "N-106",
      sense: "verb",
      draft_fa: "کسی یا چیزی که کم {می‌کند}",
      base_kinds: ["karbon_do"],
      base_kinds_fa: ["کنون‌کاربن"],
    });
    serve(list([kam]), () => ({ ...kam, state: "accepted" }));
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: "پذیرفتن" }),
    );
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.body).toMatchObject({ draft_base_kinds: ["karbon_do"] });
  });

  it("marks the verb placeholders as words", async () => {
    serve(
      list([
        sentence({
          draft_fa: "کسی یا چیزی که {می\u200cکند}، یا {کارواژه} پیشهٔ اوست",
        }),
      ]),
      () => sentence(),
    );
    renderApp("/meanings");
    await screen.findByText("کسی یا چیزی که", { exact: false });
    expect(document.querySelector('[data-slot="{کارواژه}"]')?.textContent).toBe(
      "کارواژه",
    );
    expect(
      document.querySelector('[data-slot="{می\u200cکند}"]')?.textContent,
    ).toBe("می\u200cکند");
    expect(document.body.textContent).not.toContain("{کارواژه}");
  });

  it("sends his explanations and leaves out an example he drops", async () => {
    serve(list([sentence()]), (given) =>
      sentence({ state: "accepted", text_fa: given.text_fa ?? null }),
    );
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: "درست کردن" }),
    );
    const gloss = screen.getByRole("textbox", { name: "توضیح نمکدان" });
    await userEvent.clear(gloss);
    await userEvent.type(gloss, "ظرف نمک.");
    const drops = screen.getAllByRole("button", { name: "برداشتن این نمونه" });
    await userEvent.click(drops[1]!);
    expect(
      screen.queryByRole("textbox", { name: "توضیح بیگانه" }),
    ).not.toBeInTheDocument();
    await userEvent.click(
      screen.getByRole("button", { name: "ثبت نوشتهٔ درست" }),
    );
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.body).toMatchObject({
      action: "correct",
      draft_examples: sentence().examples,
      examples: [
        { fa: "نمکدان", latin: "Namakdān", gloss_fa: "ظرف نمک." },
        { fa: "خشمیدن", latin: "xašmidan", gloss_fa: "به خشم دچار شدن." },
      ],
    });
  });

  it("refuses to send an example whose explanation was emptied", async () => {
    serve(list([sentence()]), () => sentence());
    renderApp("/meanings");
    await userEvent.click(
      await screen.findByRole("button", { name: "درست کردن" }),
    );
    await userEvent.clear(
      screen.getByRole("textbox", { name: "توضیح نمکدان" }),
    );
    await userEvent.click(
      screen.getByRole("button", { name: "ثبت نوشتهٔ درست" }),
    );
    expect(
      await screen.findByText(
        "توضیح یکی از نمونه‌ها خالی است. آن را بنویسید یا نمونه را بردارید.",
      ),
    ).toBeInTheDocument();
    expect(sent).toHaveLength(0);
  });

  it("filters by state and by what is typed", async () => {
    serve(
      list([
        sentence(),
        sentence({
          id: 2,
          rule_id: "N-068",
          draft_fa: "جای {پایه}",
          state: "accepted",
          text_fa: "جای {پایه}",
          rule: {
            ...sentence().rule!,
            id: "N-068",
            number: "179",
            affix: "-gāh",
          },
        }),
      ]),
      () => sentence(),
    );
    renderApp("/meanings");
    await screen.findByText("ظرف یا جایی که", { exact: false });
    expect(screen.queryByText("-gāh")).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /پذیرفته/ }));
    expect(await screen.findByText("-gāh")).toBeInTheDocument();
    await userEvent.type(screen.getByRole("searchbox"), "zzz");
    expect(
      await screen.findByText("جمله‌ای با این نوشته پیدا نشد."),
    ).toBeInTheDocument();
  });
});
