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
import { kept, newWindow } from "../saving/copies";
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
