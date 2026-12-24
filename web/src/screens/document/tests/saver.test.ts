/**
 * Autosave, with a clock and a server that can be made to fail.
 *
 * What is asserted is what must hold whatever happens to the connection: it is
 * never said to be saved before the server said so, nothing written is gone
 * from this browser before that, and text in the window is not replaced under
 * the writer's hands.
 */

import { strFromU8, gunzipSync } from "fflate";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "../../../api/client";
import type { Content, SaveAnswer } from "../../../api/documents";
import { keep, kept, letGo, newWindow } from "../saving/copies";
import { LOOK_EVERY, PAUSE, Saver, type SaveState } from "../saving/saver";

const doc = (said: string): Content => ({
  type: "doc",
  content: [{ type: "paragraph", content: [{ type: "text", text: said }] }],
});

function unpacked(packed: string): Content {
  const bytes = Uint8Array.from(atob(packed), (one) => one.charCodeAt(0));
  return JSON.parse(strFromU8(gunzipSync(bytes))) as Content;
}

/** A window with a saver, and everything that happened to it. */
class Bench {
  text = doc("آغاز");
  states: SaveState[] = [];
  sent: { base: number; step: number; text: Content; leaving: boolean }[] = [];
  shown: Content[] = [];
  others: number[] = [];
  revision = 1;
  /** What the next saves meet: an error, or an answer of another kind. */
  fail: ApiError | null = null;
  answer: Partial<SaveAnswer> = {};
  /** Holds every save until it is called. */
  gate: Promise<void> = Promise.resolve();
  /** Answers to single saves, by step, held back until they are let go. */
  held = new Map<number, { let: (answer?: Partial<SaveAnswer>) => void }>();
  holding = false;
  mayShow = true;
  remote: Content | null = null;
  readonly window = newWindow();
  readonly saver: Saver;

  constructor() {
    this.saver = new Saver({
      slug: "a",
      window: this.window,
      opened: { revision: 1, saved_at: "2026-01-01T10:00:00Z" },
      server: {
        save: async ({ base, step, packed }, leaving) => {
          this.sent.push({ base, step, text: unpacked(packed), leaving });
          await this.gate;
          if (this.fail) throw this.fail;
          if (this.holding) {
            const own = await new Promise<Partial<SaveAnswer>>((done) => {
              this.held.set(step, { let: (answer = {}) => done(answer) });
            });
            return {
              outcome: "saved",
              revision: 0,
              saved_at: "2026-01-01T10:05:00Z",
              kept_twice: 0,
              document: null,
              ...own,
            };
          }
          this.revision += 1;
          return {
            outcome: "saved",
            revision: this.revision,
            saved_at: "2026-01-01T10:05:00Z",
            kept_twice: 0,
            document: null,
            ...this.answer,
          };
        },
        head: async () => ({ revision: this.revision, saved_at: "" }),
        open: async () => ({
          slug: "a",
          title_fa: "",
          line_fa: null,
          written_in: true,
          revision: this.revision,
          saved_at: "2026-01-01T10:09:00Z",
          document: this.remote ?? this.text,
        }),
      },
      text: () => this.text,
      show: (document) => {
        if (!this.mayShow) return false;
        this.shown.push(document);
        this.text = document;
        return true;
      },
      onState: (state) => this.states.push(state),
      onOther: (twice) => this.others.push(twice),
    });
  }

  write(said: string): void {
    this.text = doc(said);
    this.saver.changed();
  }

  get said(): string {
    return this.states[this.states.length - 1]?.kind ?? "";
  }
}

const offline = () => new ApiError("unreachable", 0, "no connection");
const pass = (ms: number) => vi.advanceTimersByTimeAsync(ms);

let bench: Bench;

beforeEach(() => {
  vi.useFakeTimers();
  localStorage.clear();
  bench = new Bench();
});

afterEach(async () => {
  bench.fail = null;
  bench.saver.close();
  await pass(60_000);
  vi.useRealTimers();
});

describe("while the connection holds", () => {
  it("saves once after a pause, and says so only then", async () => {
    bench.write("یک");
    bench.write("یک دو");
    expect(bench.said).toBe("saving");
    await pass(PAUSE - 1);
    expect(bench.sent).toHaveLength(0);
    let open = () => {};
    bench.gate = new Promise((done) => {
      open = done;
    });
    await pass(1);
    expect(bench.sent).toHaveLength(1);
    expect(bench.sent[0]).toMatchObject({ base: 1, step: 2, text: doc("یک دو") });
    expect(bench.said).toBe("saving");
    expect(kept("a")).toHaveLength(1);
    open();
    await pass(0);
    expect(bench.said).toBe("saved");
    expect(kept("a")).toHaveLength(0);
  });

  it("does not wait for ever for a pause", async () => {
    for (let at = 0; at < 20; at += 1) {
      bench.write(`حرف ${at}`);
      await pass(500);
    }
    expect(bench.sent.length).toBeGreaterThan(0);
  });

  it("rests the next save on the one before", async () => {
    bench.write("یک");
    await pass(PAUSE);
    bench.write("دو");
    await pass(PAUSE);
    expect(bench.sent.map((one) => one.base)).toEqual([1, 2]);
  });
});

describe("without a connection", () => {
  it("says so, keeps the text here, and sends it when it is back", async () => {
    bench.fail = offline();
    bench.write("یک");
    await pass(PAUSE);
    expect(bench.states[bench.states.length - 1]).toEqual({ kind: "offline", kept: true });
    expect(kept("a")[0]).toMatchObject({ step: 1, base: 1, document: doc("یک") });
    bench.write("یک دو");
    await pass(400);
    expect(bench.said).toBe("offline");
    expect(kept("a")[0]!.document).toEqual(doc("یک دو"));
    bench.fail = null;
    dispatchEvent(new Event("online"));
    await pass(0);
    expect(bench.said).toBe("saved");
    expect(bench.sent[bench.sent.length - 1]!.text).toEqual(doc("یک دو"));
    expect(kept("a")).toHaveLength(0);
  });

  it("tries again by itself, less and less often", async () => {
    bench.fail = offline();
    bench.write("یک");
    await pass(PAUSE + 60_000);
    expect(bench.sent.length).toBeGreaterThan(3);
    expect(bench.sent.length).toBeLessThan(9);
  });

  it("says when this browser keeps nothing, and then holds the page back", async () => {
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new DOMException("full", "QuotaExceededError");
    });
    bench.fail = offline();
    bench.write("یک");
    await pass(PAUSE);
    expect(bench.states[bench.states.length - 1]).toEqual({ kind: "offline", kept: false });
    const leaving = new Event("beforeunload", { cancelable: true });
    dispatchEvent(leaving);
    expect(leaving.defaultPrevented).toBe(true);
    vi.restoreAllMocks();
  });

  it.each([
    [401, "locked"],
    [422, "refused"],
    [503, "offline"],
  ])("tells a %i apart", async (status, kind) => {
    bench.fail = new ApiError("unreachable", status, "x");
    bench.write("یک");
    await pass(PAUSE);
    expect(bench.said).toBe(kind);
  });
});

describe("on leaving", () => {
  it("sends what is there at once, in a way that outlives the page", async () => {
    bench.write("یک");
    dispatchEvent(new Event("pagehide"));
    expect(bench.sent).toHaveLength(1);
    expect(bench.sent[0]).toMatchObject({ leaving: true, text: doc("یک") });
  });

  it("goes on trying after the screen is gone, with the text as it was", async () => {
    bench.fail = offline();
    bench.write("یک");
    bench.saver.close();
    bench.text = doc("");
    await pass(3_000);
    bench.fail = null;
    await pass(30_000);
    expect(bench.sent[bench.sent.length - 1]!.text).toEqual(doc("یک"));
    expect(kept("a")).toHaveLength(0);
  });

  it("keeps the last letters before the page may close", () => {
    // Typed a moment ago, and the browser's store is full: nothing holds them.
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new DOMException("full", "QuotaExceededError");
    });
    bench.write("یک");
    const leaving = new Event("beforeunload", { cancelable: true });
    dispatchEvent(leaving);
    expect(leaving.defaultPrevented).toBe(true);
    vi.restoreAllMocks();
    dispatchEvent(new Event("beforeunload", { cancelable: true }));
    expect(kept("a")[0]!.document).toEqual(doc("یک"));
  });

  it("does not ask about a text that is saved", () => {
    const leaving = new Event("beforeunload", { cancelable: true });
    dispatchEvent(leaving);
    expect(leaving.defaultPrevented).toBe(false);
  });
});

describe("with somebody else writing", () => {
  it("shows the merged text, and says so", async () => {
    bench.answer = { outcome: "merged", kept_twice: 1, document: doc("هر دو") };
    bench.write("یک");
    await pass(PAUSE);
    expect(bench.shown).toEqual([doc("هر دو")]);
    expect(bench.others).toEqual([1]);
    bench.answer = {};
    bench.write("هر دو و بیشتر");
    await pass(PAUSE);
    expect(bench.sent[1]!.base).toBe(2);
  });

  it("does not touch the window while more is being typed", async () => {
    let open = () => {};
    bench.gate = new Promise((done) => {
      open = done;
    });
    bench.answer = { outcome: "merged", document: doc("هر دو") };
    bench.write("یک");
    await pass(PAUSE);
    bench.write("یک و باز");
    open();
    await pass(0);
    expect(bench.shown).toEqual([]);
    expect(bench.said).toBe("saving");
    await pass(PAUSE);
    // Still on the old base: the server knows what this window last sent.
    expect(bench.sent[1]).toMatchObject({ base: 1, step: 2, text: doc("یک و باز") });
  });

  it("brings in what was written elsewhere, when nothing here is unsaved", async () => {
    bench.revision = 7;
    bench.remote = doc("از پنجرهٔ دیگر");
    await pass(LOOK_EVERY);
    expect(bench.shown).toEqual([doc("از پنجرهٔ دیگر")]);
    bench.write("پس از آن");
    await pass(PAUSE);
    expect(bench.sent[0]!.base).toBe(7);
  });

  it("says when the other window's save had to keep a sentence twice", async () => {
    const second = { ...doc("دیگری").content![0]!, attrs: { twin: true } };
    bench.revision = 7;
    bench.remote = { type: "doc", content: [...doc("یکی").content!, second] };
    await pass(LOOK_EVERY);
    expect(bench.others).toEqual([1]);
    bench.revision = 8;
    bench.remote = { type: "doc", content: [...bench.remote.content!, ...doc("تازه").content!] };
    await pass(LOOK_EVERY);
    expect(bench.others).toEqual([1, 0]);
  });

  it("waits while a word is being composed, and brings it in later", async () => {
    bench.revision = 7;
    bench.remote = doc("دیگر");
    bench.mayShow = false;
    await pass(LOOK_EVERY);
    expect(bench.shown).toEqual([]);
    bench.mayShow = true;
    await pass(LOOK_EVERY);
    expect(bench.shown).toEqual([doc("دیگر")]);
  });
});

describe("answers in another order than the saves", () => {
  it("does not let an older one put its text over a newer", async () => {
    bench.holding = true;
    bench.write("یک");
    await pass(PAUSE);
    bench.write("یک دو");
    dispatchEvent(new Event("pagehide"));
    await pass(0);
    expect(bench.sent.map((one) => one.step)).toEqual([1, 2]);
    bench.held.get(2)!.let({ revision: 9 });
    await pass(0);
    expect(bench.said).toBe("saved");
    bench.held.get(1)!.let({ outcome: "merged", revision: 4, document: doc("کهنه") });
    await pass(0);
    expect(bench.text).toEqual(doc("یک دو"));
    expect(bench.others).toEqual([]);
    bench.holding = false;
    bench.write("یک دو سه");
    await pass(PAUSE);
    expect(bench.sent[2]!.base).toBe(9);
  });

  it("does not report a trouble that is over", async () => {
    bench.holding = true;
    bench.write("یک");
    await pass(PAUSE);
    bench.write("یک دو");
    dispatchEvent(new Event("pagehide"));
    await pass(0);
    bench.held.get(2)!.let({ revision: 9 });
    await pass(0);
    bench.held.get(1)!.let(Promise.reject(offline()) as Partial<SaveAnswer>);
    await pass(0);
    expect(bench.said).toBe("saved");
  });
});

describe("a restored version", () => {
  const back = { revision: 5, saved_at: "2026-01-01T11:00:00Z" };

  it("is what the next save rests on", async () => {
    expect(bench.saver.replaced(back, () => true)).toBe(true);
    bench.write("پس از آن");
    await pass(PAUSE);
    expect(bench.sent[0]!.base).toBe(5);
  });

  it("does not come over what was written while it was on its way", async () => {
    const show = vi.fn(() => true);
    bench.write("تازه");
    expect(bench.saver.replaced(back, show)).toBe(false);
    expect(show).not.toHaveBeenCalled();
    await pass(PAUSE);
    expect(bench.sent[0]).toMatchObject({ base: 1, text: doc("تازه") });
  });
});

describe("the copies in this browser", () => {
  const copy = (step: number, said: string) => ({
    slug: "a", window: "w", base: 1, step, at: "2026-01-01T10:00:00Z", document: doc(said),
  });

  it("are one for each window, its last", () => {
    keep(copy(1, "یک"));
    keep(copy(2, "دو"));
    keep({ ...copy(1, "دیگری"), window: "v" });
    expect(localStorage).toHaveLength(2);
    expect(kept("a").map((one) => one.document)).toEqual([doc("دو"), doc("دیگری")]);
  });

  it("are not taken away with an older one another window has sent", () => {
    keep(copy(1, "یک"));
    const setItem = localStorage.setItem.bind(localStorage);
    // The other window has seen step 1 here; step 2 comes while it lets go.
    const seen = Object.keys(localStorage);
    setItem(seen[0]!.replace(/1$/, "2"), JSON.stringify(copy(2, "دو")));
    letGo("a", "w", 1);
    expect(kept("a").map((one) => one.step)).toEqual([2]);
  });
});
