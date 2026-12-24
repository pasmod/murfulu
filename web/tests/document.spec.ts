/**
 * The document the linguist writes in, in a real browser.
 *
 * The server is a stand-in inside the test, so this runs with no stack and
 * writes nowhere. It holds what jsdom cannot see: that the sheet and its bar
 * never push the page sideways, that a wide table scrolls inside itself, that
 * the tools and menus are reachable by thumb and by keyboard and pass axe, and
 * that writing survives a lost connection and a reload. Invented text.
 */

import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";
import { gunzipSync } from "node:zlib";

const line = (text: string) => ({
  type: "paragraph",
  ...(text ? { content: [{ type: "text", text }] } : {}),
});
const heading = (level: number, text: string) => ({ ...line(text), type: "heading", attrs: { level } });
const table = (rows: string[][], attrs = {}) => ({
  type: "table",
  attrs,
  content: rows.map((cells, at) => ({
    type: "tableRow",
    content: cells.map((text) => ({
      type: at || rows.length === 1 ? "tableCell" : "tableHeader",
      content: [line(text)],
    })),
  })),
});

const TEXT = {
  type: "doc",
  content: [
    heading(1, "سند آزمایشی برای آزمون صفحه"),
    line("بندی ساختگی با واژهٔ Ketābé xubé man در میان و پایانی معمولی."),
    heading(2, "یک جدول پهن"),
    table([
      ["جمله", "پیش از این", "اکنون", "شماره"],
      ["جملهٔ ساختگی یکم", "Man Ketābé xubi dāram.", "Man ketābé Xubí dāram.", "۱"],
      ["جملهٔ ساختگی دوم", "U be Xāne raft.", "U be Xāne raft.", "۲"],
    ]),
    line("Yek jomleyé Lātin."),
    {
      ...table([["پاسخ شما:"]], { box: true }),
    },
    line(""),
  ],
};

/** A server with one document and a memory. */
async function serve(page: Page, elsewhere: { text?: string } = {}) {
  let held = { revision: 1, document: TEXT as unknown };
  const saved_at = "2026-01-01T10:00:00Z";
  await page.route("**/api/**", async (route) => {
    const [path, method] = [new URL(route.request().url()).pathname, route.request().method()];
    if (elsewhere.text) {
      const second = { ...line(elsewhere.text), attrs: { twin: true } };
      const document = { ...TEXT, content: [...TEXT.content.slice(0, -1), second] };
      held = { revision: held.revision + 1, document };
      delete elsewhere.text;
    }
    const about = { slug: "a", title_fa: "سند آزمایشی", line_fa: "یک سطر", written_in: true, saved_at };
    if (path === "/api/documents") {
      return route.fulfill({ json: { documents: [{ ...about, revision: held.revision }] } });
    }
    if (path === "/api/documents/a") return route.fulfill({ json: { ...about, ...held } });
    if (path === "/api/documents/a/head") {
      return route.fulfill({ json: { revision: held.revision, saved_at } });
    }
    if (path === "/api/documents/a/revisions" && method === "POST") {
      const { packed } = route.request().postDataJSON() as { packed: string };
      held = {
        revision: held.revision + 1,
        document: JSON.parse(gunzipSync(Buffer.from(packed, "base64")).toString()),
      };
      return route.fulfill({
        json: { outcome: "saved", revision: held.revision, saved_at, kept_twice: 0, document: null },
      });
    }
    if (path === "/api/documents/a/revisions") {
      const versions = Array.from({ length: held.revision }, (_, at) => ({
        revision: held.revision - at,
        saved_at,
        kept_twice: 0,
        kind: at === held.revision - 1 ? "import" : "save",
      }));
      return route.fulfill({ json: { versions } });
    }
    if (path.startsWith("/api/documents/a/revisions/")) {
      return route.fulfill({
        json: { revision: 1, saved_at, kept_twice: 0, kind: "import", document: TEXT },
      });
    }
    if (path === "/api/questions") {
      return route.fulfill({ json: { count: 0, answering_as: "expert-1", questions: [] } });
    }
    return route.fulfill({ status: 404, json: { detail: "not here" } });
  });
}

async function open(page: Page) {
  await serve(page);
  await page.goto("/questions/document/a");
  await expect(page.getByRole("textbox", { name: "متن سند" })).toBeVisible();
}

const sideways = (page: Page) =>
  page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);

/**
 * What axe finds, all of it named. One finding does not hold here: a wide
 * table in the text is reached by moving the caret into it, which scrolls it,
 * and axe does not count a caret as a way in. In an old version, which has no
 * caret, the rule counts.
 */
async function violations(page: Page) {
  const found = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .analyze();
  const said: string[] = [];
  for (const { id, nodes } of found.violations) {
    for (const { target } of nodes) {
      const written =
        id === "scrollable-region-focusable" &&
        (await page
          .locator(target.join(" "))
          .evaluate((one) => (one as HTMLElement).isContentEditable));
      if (!written) said.push(`${id}: ${target.join(" ")}`);
    }
  }
  return said;
}

const state = (page: Page) => page.locator("p[data-state]");
const answer = (page: Page) => page.locator('[data-table="box"] p').last();

for (const width of [375, 320, 820]) {
  test(`never scrolls sideways at ${width}px, with the lists open too`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await open(page);
    expect(await sideways(page)).toBeLessThanOrEqual(1);
    await page.getByRole("toolbar").getByRole("button", { name: "جدول", exact: true }).click();
    expect(await sideways(page)).toBeLessThanOrEqual(1);
    await page.keyboard.press("Escape");
    await page.getByRole("button", { name: "نسخه‌ها" }).click();
    await expect(page.getByRole("complementary", { name: "نسخه‌های سند" })).toBeVisible();
    expect(await sideways(page)).toBeLessThanOrEqual(1);
  });
}

test("a wide table scrolls inside itself on a phone", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await open(page);
  const inside = await page
    .locator('[data-table="grid"]')
    .evaluate((box) => [box.scrollWidth > box.clientWidth, getComputedStyle(box).overflowX]);
  expect(inside).toEqual([true, "auto"]);
});

test("everything in the bar is big enough for a thumb", async ({ page, hasTouch }) => {
  test.skip(!hasTouch, "phone only");
  await open(page);
  for (const button of await page.locator("header button, header a, header select").all()) {
    const box = await button.boundingBox();
    const name = await button.evaluate((one) => one.ariaLabel ?? one.textContent);
    expect(Math.round(box!.height), name ?? "").toBeGreaterThanOrEqual(44);
  }
});

test("has no accessibility violations, open, with a menu and with an old version", async ({
  page,
}) => {
  await open(page);
  expect(await violations(page)).toEqual([]);
  await page.getByRole("toolbar").getByRole("button", { name: "رنگ نوشته" }).click();
  expect(await violations(page)).toEqual([]);
  await page.keyboard.press("Escape");
  await answer(page).click();
  await page.keyboard.type("پاسخ ساختگی");
  await expect(state(page)).toContainText("ذخیره شد");
  await page.getByRole("button", { name: "نسخه‌ها" }).click();
  await page.getByRole("button", { name: /متن بارگذاری‌شده/ }).click();
  await expect(page.getByRole("button", { name: "برگرداندن این نسخه" })).toBeVisible();
  expect(await violations(page)).toEqual([]);
});

test("a message never lies on the buttons that bring a version back", async ({ page }) => {
  const elsewhere: { text?: string } = {};
  await serve(page, elsewhere);
  await page.goto("/questions/document/a");
  await expect(page.getByRole("textbox", { name: "متن سند" })).toBeVisible();
  elsewhere.text = "بندی از پنجره‌ای دیگر";
  const message = page.getByText("در پنجره‌ای دیگر هم همین بند نوشته شده بود", { exact: false });
  await expect(message).toBeVisible({ timeout: 25_000 });
  await page.getByRole("button", { name: "نسخه‌ها" }).click();
  await page.getByRole("button", { name: /متن بارگذاری‌شده/ }).click();
  await expect(message).toBeVisible();
  const seen = (name: string) =>
    page.getByRole("button", { name }).evaluate((one) => {
      const { x, y, width, height } = one.getBoundingClientRect();
      return one.contains(document.elementFromPoint(x + width / 2, y + height / 2));
    });
  for (const down of [0, 300]) {
    await page.evaluate((to) => window.scrollTo(0, to), down);
    // Wherever the reader is: nothing on the buttons, and both in sight.
    expect(await seen("برگرداندن این نسخه")).toBe(true);
    expect(await seen("بازگشت به متن کنونی")).toBe(true);
  }
  // And what it offers to show is shown, out of the old version.
  await page.getByRole("button", { name: "نشانم بده" }).click();
  await expect(page.getByRole("region", { name: "نسخهٔ پیشین" })).toBeHidden();
  await expect(page.getByText("بندی از پنجره‌ای دیگر")).toBeInViewport();
});

test("the way in passes too, and leads to the document", async ({ page }) => {
  await serve(page);
  await page.goto("/questions");
  const way = page.getByRole("link", { name: /سند آزمایشی/ });
  await expect(way).toBeVisible();
  expect(await violations(page)).toEqual([]);
  await way.click();
  await expect(page).toHaveURL(/\/questions\/document\/a$/);
  await expect(page.getByRole("textbox", { name: "متن سند" })).toBeVisible();
});

test("a keyboard reaches the tools and gets out of the text", async ({ page, hasTouch }) => {
  test.skip(hasTouch, "a phone has no keyboard");
  await open(page);
  await answer(page).click();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("toolbar")).toBeFocused();
  await page.keyboard.press("Tab");
  // Even with nothing to undo yet: it is the one stop, and the arrows go on.
  await expect(page.getByRole("button", { name: "واگرد" })).toBeFocused();
  for (const name of ["ازنو", "", "پررنگ"]) {
    await page.keyboard.press("ArrowLeft");
    if (name) await expect(page.getByRole("button", { name })).toBeFocused();
  }
  await expect(page.getByRole("combobox", { name: "سبک بند" })).toHaveValue("0");
});

test("writing survives a lost connection and a reload", async ({ page, context }) => {
  await open(page);
  await answer(page).click();
  await page.keyboard.type(" نوشتهٔ یکم.");
  await expect(state(page)).toContainText("ذخیره شد");

  // The stand-in answers inside the browser, so it is the one that goes.
  await page.unroute("**/api/**");
  await page.route("**/api/**", (route) => route.abort("internetdisconnected"));
  await page.keyboard.type(" بی اتصال.");
  await expect(state(page)).toContainText("ذخیره نشد: اتصال نیست");
  await expect(state(page)).toContainText("در همین مرورگر نگه داشته شد");

  await page.unroute("**/api/**");
  await serve(page);
  await page.reload();
  await expect(page.getByText(/اکنون ذخیره شد/)).toBeVisible();
  await expect(answer(page)).toContainText("نوشتهٔ یکم. بی اتصال.");
  await context.close();
});
