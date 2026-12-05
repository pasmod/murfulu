/**
 * The meaning-sentence screen.
 *
 * What matters: only the waiting drafts are asked for, shown and counted, a
 * placeholder reads as a marked word rather than raw braces, each decision is
 * sent as what he chose, and a sentence decided on this visit stays on screen
 * with what he decided.
 */

import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import type { Sentence, Sentences } from "../../api/meanings";
import { renderApp } from "../../test/render";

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
    placeholders: { base: "{پایه}", base_meaning: "{معنای پایه}" },
    deciding_as: "site",
    sentences: rows,
  };
}

describe("the meaning-sentence screen", () => {
  let sent: { url: string; body: unknown }[];
  let asked: string[];

  beforeEach(() => {
    vi.restoreAllMocks();
    sent = [];
    asked = [];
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
          asked.push(url);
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
            created_at: null,
          },
        ],
      }),
    );
    renderApp("/meanings");
    const accept = await screen.findByRole("button", { name: "پذیرفتن" });
    const waiting = () =>
      screen.getByText("در انتظار تصمیم").closest("p")!.textContent;
    expect(waiting()).toMatch(/۱/);
    await userEvent.click(accept);
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]?.url).toContain("/meanings/1/decision");
    expect(sent[0]?.body).toMatchObject({
      action: "accept",
      text_fa: null,
      draft_fa: sentence().draft_fa,
    });
    expect(await screen.findByText("پذیرفتید.")).toBeInTheDocument();
    // Still on screen to be read back, but no longer counted as waiting.
    expect(waiting()).toMatch(/۰/);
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

  it("asks for the waiting drafts alone, shows only them, and searches them", async () => {
    // The project lead, 2026-12-05: what he has decided is hidden. The API is
    // asked for drafts only; were a decided one ever in the answer, the
    // screen would still not list or count it.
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
    expect(asked.length).toBeGreaterThan(0);
    for (const url of asked) expect(url).toContain("state=draft");
    expect(screen.queryByText("-gāh")).not.toBeInTheDocument();
    expect(screen.getByText("در انتظار تصمیم").closest("p")!.textContent).toMatch(/۱/);
    for (const gone of [/پذیرفته/, /کنار گذاشته/, /در انتظار تصمیم/]) {
      expect(screen.queryByRole("button", { name: gone })).toBeNull();
    }
    expect(document.body.textContent).not.toMatch(/تصمیم گرفته‌اید/);
    await userEvent.type(screen.getByRole("searchbox"), "zzz");
    expect(
      await screen.findByText("جمله‌ای با این نوشته پیدا نشد."),
    ).toBeInTheDocument();
  });
});
