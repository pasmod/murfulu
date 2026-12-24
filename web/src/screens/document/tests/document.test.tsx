/**
 * The document screen and the way into it, against a small stand-in server.
 *
 * What is asserted is what the linguist reads: that a text which could not be
 * opened is never shown as an empty page, that writing left behind in this
 * browser goes out first and is said, that the address can be copied, and that
 * an earlier version comes back without losing the present one. Invented text.
 */

import { act, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import type { Content, Version } from "../../../api/documents";
import { renderApp } from "../../../test/render";
import { keep, kept } from "../saving/copies";

const text = (...lines: string[]): Content => ({
  type: "doc",
  content: lines.map((said) => ({
    type: "paragraph",
    content: [{ type: "text", text: said }],
  })),
});

const FIRST = "2026-01-01T10:00:00Z";

/** What the stand-in holds, newest last. */
let revisions: (Version & { document: Content })[];
let asked: string[];
/** Answers for a path that differ from the usual: a status. */
let broken: Record<string, number>;

function answer(url: string, init?: RequestInit): Response {
  const path = new URL(url, "http://x").pathname.replace(/^\/api/, "");
  asked.push(`${init?.method ?? "GET"} ${path}`);
  const status = broken[path];
  if (status) return new Response(JSON.stringify({ detail: "no" }), { status });
  const json = (body: unknown) => new Response(JSON.stringify(body), { status: 200 });
  const last = revisions[revisions.length - 1]!;
  const add = (kind: Version["kind"], document: Content) => {
    const made = { ...last, revision: last.revision + 1, kind, document };
    revisions.push(made);
    return made;
  };
  const summary = {
    slug: "a",
    title_fa: "سند آزمایشی",
    line_fa: "یک سطر دربارهٔ آن",
    revision: last.revision,
    saved_at: FIRST,
    written_in: revisions.length > 1,
  };
  if (path === "/documents") return json({ documents: [summary] });
  if (path === "/documents/a") return json({ ...summary, document: last.document });
  if (path === "/documents/a/head") return json(last);
  if (path === "/documents/a/restore") {
    const { revision } = JSON.parse(String(init?.body)) as { revision: number };
    return json(add("restore", revisions.find((one) => one.revision === revision)!.document));
  }
  if (path === "/documents/a/revisions") {
    if (init?.method === "POST") {
      const made = add("save", last.document);
      return json({ ...made, outcome: "saved", document: null });
    }
    return json({ versions: [...revisions].reverse() });
  }
  const one = /^\/documents\/a\/revisions\/(\d+)$/.exec(path);
  if (one) return json(revisions.find(({ revision }) => revision === Number(one[1])));
  if (path === "/questions") return json({ count: 0, answering_as: "expert-1", questions: [] });
  return new Response("{}", { status: 404 });
}

beforeEach(() => {
  localStorage.clear();
  asked = [];
  broken = {};
  revisions = [
    { revision: 1, kind: "import", saved_at: FIRST, kept_twice: 0, document: text("نخستین متن") },
  ];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => answer(String(url), init)),
  );
  vi.stubGlobal("scrollTo", vi.fn());
});

afterEach(() => vi.unstubAllGlobals());

describe("the way in", () => {
  it("says what it is and when it was last written in", async () => {
    revisions.push({ ...revisions[0]!, revision: 2, kind: "save" });
    renderApp("/questions");
    const way = await screen.findByRole("link", { name: /سند آزمایشی/ });
    expect(way).toHaveAttribute("href", "/questions/document/a");
    expect(way).toHaveTextContent("یک سطر دربارهٔ آن");
    expect(way).toHaveTextContent(/آخرین ذخیره: .*۲۰۲۶/);
  });

  it("does not claim a save before anybody has written", async () => {
    renderApp("/questions");
    expect(await screen.findByRole("link", { name: /سند آزمایشی/ })).toHaveTextContent(
      "هنوز چیزی در آن نوشته نشده است",
    );
  });

  it("says when writing is still waiting in this browser", async () => {
    keep({ slug: "a", window: "w", base: 1, step: 1, document: text("مانده"), at: FIRST });
    renderApp("/questions");
    expect(await screen.findByText(/هنوز ذخیره نشده/)).toBeInTheDocument();
  });

  it("leaves the questions alone when documents cannot be had", async () => {
    broken["/documents"] = 500;
    renderApp("/questions");
    expect(await screen.findByText("می‌توانید به پرسش‌ها پاسخ دهید.")).toBeInTheDocument();
    expect(screen.queryByRole("list", { name: "سندها" })).toBeNull();
  });
});

describe("the document", () => {
  it("opens without the app's menu, with its text and a way back", async () => {
    renderApp("/questions/document/a");
    const paper = await screen.findByRole("textbox", { name: "متن سند" });
    expect(paper).toHaveTextContent("نخستین متن");
    expect(screen.queryByRole("navigation")).toBeNull();
    expect(screen.getByRole("link", { name: "پرسش‌ها" })).toHaveAttribute("href", "/questions");
    expect(document.title).toContain("سند آزمایشی");
  });

  it.each([
    [404, "سندی با این نشانی نیست."],
    [500, "سند باز نشد"],
  ])("shows no empty page on a %i", async (status, said) => {
    broken["/documents/a"] = status;
    renderApp("/questions/document/a");
    expect(await screen.findByText(new RegExp(said))).toBeInTheDocument();
    expect(screen.queryByRole("textbox")).toBeNull();
  });

  it("opens again on a second try", async () => {
    broken["/documents/a"] = 503;
    renderApp("/questions/document/a");
    const again = await screen.findByRole("button", { name: "تلاش دوباره" });
    broken = {};
    await userEvent.click(again);
    expect(await screen.findByRole("textbox", { name: "متن سند" })).toBeInTheDocument();
  });

  it("shows nothing to write in when it cannot read the text", async () => {
    revisions[0]!.document = { type: "doc", content: [{ type: "unheard-of" }] };
    renderApp("/questions/document/a");
    expect(await screen.findByText(/سند باز نشد/)).toBeInTheDocument();
    expect(asked.filter((one) => one.startsWith("POST"))).toEqual([]);
  });

  it("sends writing left in this browser before it opens, and says so", async () => {
    keep({ slug: "a", window: "w", base: 1, step: 3, document: text("مانده"), at: FIRST });
    renderApp("/questions/document/a");
    expect(await screen.findByText(/اکنون ذخیره شد/)).toBeInTheDocument();
    expect(asked.slice(0, 2)).toEqual(["POST /documents/a/revisions", "GET /documents/a"]);
    expect(kept("a")).toEqual([]);
  });

  it("keeps such writing when the server will not take it", async () => {
    keep({ slug: "a", window: "w", base: 1, step: 3, document: text("مانده"), at: FIRST });
    broken["/documents/a/revisions"] = 422;
    renderApp("/questions/document/a");
    expect(await screen.findByText(/سرور آن را نپذیرفت/)).toBeInTheDocument();
    expect(kept("a")).toHaveLength(1);
  });

  it("goes on sending what the server had no time for, and says when it is there", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      keep({ slug: "a", window: "w", base: 1, step: 3, document: text("مانده"), at: FIRST });
      broken["/documents/a/revisions"] = 503;
      renderApp("/questions/document/a");
      expect(await screen.findByText(/هنوز به سرور نرسیده/)).toBeInTheDocument();
      expect(kept("a")).toHaveLength(1);
      broken = {};
      await act(() => vi.advanceTimersByTimeAsync(11_000));
      expect(await screen.findByText(/اکنون ذخیره شد/)).toBeInTheDocument();
      expect(screen.queryByText(/هنوز به سرور نرسیده/)).toBeNull();
      expect(kept("a")).toEqual([]);
    } finally {
      vi.useRealTimers();
    }
  });

  it("copies its own address", async () => {
    const user = userEvent.setup();
    renderApp("/questions/document/a");
    await user.click(await screen.findByRole("button", { name: /رونوشت پیوند/ }));
    expect(await screen.findByText("رونوشت شد")).toBeInTheDocument();
    expect(await navigator.clipboard.readText()).toBe(
      `${window.location.origin}/questions/document/a`,
    );
  });

  it("shows an earlier version, restores it, and keeps the present one", async () => {
    revisions.push({ ...revisions[0]!, revision: 2, kind: "save", document: text("متن دوم") });
    renderApp("/questions/document/a");
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "نسخه‌ها" }));
    const list = await screen.findByRole("complementary", { name: "نسخه‌های سند" });
    await user.click(await within(list).findByRole("button", { name: /متن بارگذاری‌شده/ }));
    const earlier = await screen.findByRole("region", { name: "نسخهٔ پیشین" });
    expect(earlier).toHaveTextContent("نخستین متن");
    await user.click(within(earlier).getByRole("button", { name: "برگرداندن این نسخه" }));
    await waitFor(() =>
      expect(screen.getByRole("textbox", { name: "متن سند" })).toHaveTextContent("نخستین متن"),
    );
    expect(revisions.map((one) => one.kind)).toEqual(["import", "save", "restore"]);
  });

  it("shows the version chosen last, whichever answer comes first", async () => {
    revisions.push(
      { ...revisions[0]!, revision: 2, kind: "restore", document: text("متن دوم") },
      { ...revisions[0]!, revision: 3, kind: "save", document: text("متن سوم") },
    );
    let late = () => {};
    const usual = fetch;
    vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
      if (String(url).endsWith("/revisions/1")) {
        await new Promise<void>((done) => {
          late = done;
        });
      }
      return usual(url, init);
    });
    renderApp("/questions/document/a");
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "نسخه‌ها" }));
    const list = await screen.findByRole("complementary", { name: "نسخه‌های سند" });
    const rows = await within(list).findAllByRole("listitem");
    const buttons = rows.map((one) => within(one).getByRole("button"));
    await user.click(buttons[2]!);
    await user.click(buttons[1]!);
    const earlier = await screen.findByRole("region", { name: "نسخهٔ پیشین" });
    expect(earlier).toHaveTextContent("متن دوم");
    await act(async () => {
      late();
      await new Promise((done) => setTimeout(done, 20));
    });
    expect(screen.getByRole("region", { name: "نسخهٔ پیشین" })).toHaveTextContent("متن دوم");
  });
});
