/**
 * Autosave: when to send, what to say about it, and what to do when it fails.
 *
 * Knows nothing of React or of the editor. It is told that something changed,
 * asks for the text when it is time, and reports one state the bar can show.
 *
 * **«ذخیره شد» is only ever said of text the server has confirmed.** Between
 * the first letter and that answer the state is «در حال ذخیره», and the text
 * is in this browser's own store (`copies.ts`).
 *
 * **When a save comes back merged**, somebody else wrote in between. The
 * merged text is handed to the editor only if nothing was typed since; if
 * something was, the next save goes out on the old base, and the server —
 * which remembers what this window last sent — merges that too. Text in the
 * window is never replaced under the writer's hands.
 *
 * **Answers may come out of order.** On leaving the page a save goes out beside
 * one already on its way. What an older save is told is of no more interest
 * once a newer one has been confirmed.
 */

import { ApiError } from "../../../api/client";
import type { Content, Head, Opened, SaveAnswer } from "../../../api/documents";
import { keep, letGo } from "./copies";
import { lean, pack } from "./pack";

export type SaveState =
  | { kind: "saved"; at: string }
  | { kind: "saving" }
  /** The server was not reached. `kept`: the text is safe in this browser. */
  | { kind: "offline"; kept: boolean }
  /** The server wants the site password again. */
  | { kind: "locked"; kept: boolean }
  /** The server answered, and did not take it. */
  | { kind: "refused"; kept: boolean; said: string };

export interface Server {
  save(
    body: { base: number; window: string; step: number; packed: string },
    leaving: boolean,
  ): Promise<SaveAnswer>;
  head(): Promise<Head>;
  open(): Promise<Opened>;
}

export interface Options {
  slug: string;
  window: string;
  opened: Head;
  server: Server;
  /** The text as it stands in the window. */
  text: () => Content;
  /** Put this text in the window. False when it cannot be done just now. */
  show: (document: Content) => boolean;
  onState: (state: SaveState) => void;
  /** Another window's writing has come in; `twice` places were kept double. */
  onOther: (twice: number) => void;
}

/** After the last key, and at the latest after the first unsaved one. */
export const PAUSE = 1_000;
const LONGEST = 8_000;
const KEEP_AFTER = 250;
const RETRY = [2_000, 4_000, 8_000, 15_000, 30_000];
/** How often an open window asks whether somebody else has written. */
export const LOOK_EVERY = 12_000;
/** What a browser still sends for a page that is closing, all told. */
const LEAVING_BYTES = 60_000;

/** How many sentences of a text stand beside another version of themselves. */
const twins = (text: Content) => JSON.stringify(text).split('"twin":true').length - 1;

type Timer = ReturnType<typeof setTimeout>;

export class Saver {
  /** Counts this window's changes; what the server orders its saves by. */
  private step = 0;
  /** The last change the server has confirmed. */
  private confirmed = 0;
  /** The version the window's text rests on. */
  private base: number;
  private sending = false;
  private failures = 0;
  private stored = true;
  private closed = false;
  private pause: Timer | undefined;
  private longest: Timer | undefined;
  private keeping: Timer | undefined;
  private again: Timer | undefined;
  private looking: Timer | undefined;
  private state: SaveState;
  private last: Content | null = null;
  private readonly options: Options;

  constructor(options: Options) {
    this.options = options;
    this.base = options.opened.revision;
    this.state = { kind: "saved", at: options.opened.saved_at };
    addEventListener("online", this.retry);
    addEventListener("pagehide", this.leave);
    addEventListener("beforeunload", this.warn);
    document.addEventListener("visibilitychange", this.seen);
    this.lookLater();
  }

  /** This window's name on the server and in the browser's store. */
  get name(): string {
    return this.options.window;
  }

  get unsaved(): boolean {
    return this.step > this.confirmed;
  }

  /** Something was written. */
  changed(): void {
    this.step += 1;
    if (this.state.kind === "saved") this.say({ kind: "saving" });
    this.keeping ??= setTimeout(this.keepNow, KEEP_AFTER);
    clearTimeout(this.pause);
    this.pause = setTimeout(this.send, PAUSE);
    this.longest ??= setTimeout(this.send, LONGEST);
  }

  /** Save now, and answer when the server has everything, or has failed. */
  async settle(): Promise<boolean> {
    while (this.sending) await new Promise((done) => setTimeout(done, 50));
    if (this.unsaved) await this.send();
    return !this.unsaved;
  }

  /**
   * The server has put another text in place: a version was restored. *show*
   * puts it in the window, and is not asked when something was written since:
   * then the next save, on the old base, brings the two together.
   */
  replaced(now: Head, show: () => boolean): boolean {
    if (this.unsaved || this.sending || now.revision < this.base || !show()) return false;
    this.base = now.revision;
    this.say({ kind: "saved", at: now.saved_at });
    return true;
  }

  /** Try again at once: the button, or the connection coming back. */
  retry = (): void => {
    clearTimeout(this.again);
    if (this.unsaved) void this.send();
    else void this.look();
  };

  /** The screen is going. What is unsaved goes on being sent until it is. */
  close(): void {
    // The editor is about to be taken down, so its text is taken out first.
    if (this.unsaved) this.text();
    this.closed = true;
    clearTimeout(this.looking);
    this.leave();
    this.finish();
  }

  /** Take the listeners off once nothing is left to save. */
  private finish(): void {
    if (!this.closed || this.unsaved) return;
    removeEventListener("online", this.retry);
    removeEventListener("pagehide", this.leave);
    removeEventListener("beforeunload", this.warn);
    document.removeEventListener("visibilitychange", this.seen);
    clearTimeout(this.again);
  }

  private say(state: SaveState): void {
    this.state = state;
    if (!this.closed) this.options.onState(state);
  }

  /** The text now — or, once the screen is gone, as it was when it went. */
  private text(): Content {
    if (this.closed && this.last) return this.last;
    this.last = lean(this.options.text());
    return this.last;
  }

  private keepNow = (): void => {
    clearTimeout(this.keeping);
    this.keeping = undefined;
    if (!this.unsaved) return;
    const { slug, window } = this.options;
    this.stored = keep({
      slug,
      window,
      step: this.step,
      base: this.base,
      at: new Date().toISOString(),
      document: this.text(),
    });
  };

  private stopWaiting(): void {
    clearTimeout(this.pause);
    clearTimeout(this.longest);
    clearTimeout(this.again);
    this.longest = undefined;
  }

  private send = async (): Promise<void> => {
    if (this.sending || !this.unsaved) return;
    this.stopWaiting();
    this.keepNow();
    this.sending = true;
    const { step, base } = this;
    if (this.state.kind === "saved") this.say({ kind: "saving" });
    try {
      const answer = await this.options.server.save(
        { base, window: this.options.window, step, packed: pack(this.text()) },
        false,
      );
      this.sending = false;
      this.failures = 0;
      this.arrived(step, answer);
    } catch (reason) {
      this.sending = false;
      this.failed(step, reason);
    }
    this.finish();
  };

  private arrived(step: number, answer: SaveAnswer): void {
    letGo(this.options.slug, this.options.window, step);
    if (step <= this.confirmed) return;
    this.confirmed = step;
    if (answer.outcome === "merged") this.options.onOther(answer.kept_twice);
    if (this.unsaved) {
      // More was typed meanwhile. Only a text that *is* what was sent moves the
      // base; after a merge the next save still rests on the old one.
      if (!answer.document) this.base = answer.revision;
      this.say({ kind: "saving" });
      this.pause = setTimeout(this.send, PAUSE);
      return;
    }
    if (answer.document && !this.closed && !this.options.show(answer.document)) {
      // The writer is in the middle of a word; `look` brings it a little later.
      this.say({ kind: "saved", at: answer.saved_at });
      return;
    }
    this.base = answer.revision;
    this.say({ kind: "saved", at: answer.saved_at });
  }

  private failed(step: number, reason: unknown): void {
    // A newer save has brought this one's text along.
    if (step <= this.confirmed) return;
    const kept = this.stored;
    const status = reason instanceof ApiError ? reason.status : 0;
    if (status === 401) this.say({ kind: "locked", kept });
    else if (status >= 400 && status < 500) {
      this.say({ kind: "refused", kept, said: (reason as ApiError).message });
    } else this.say({ kind: "offline", kept });
    const wait = RETRY[Math.min(this.failures, RETRY.length - 1)];
    this.failures += 1;
    clearTimeout(this.again);
    this.again = setTimeout(this.send, wait);
  }

  /** The page is closing or going to the background: send what is there. */
  private leave = (): void => {
    if (!this.unsaved) return;
    this.keepNow();
    const packed = pack(this.text());
    if (packed.length > LEAVING_BYTES) {
      void this.send();
      return;
    }
    const { step, base } = this;
    // Beside a save already on its way: the server takes them by their steps.
    this.options.server
      .save({ base, window: this.options.window, step, packed }, true)
      .then((answer) => {
        this.failures = 0;
        this.arrived(step, answer);
        this.finish();
      })
      .catch((reason: unknown) => this.failed(step, reason));
  };

  private warn = (event: BeforeUnloadEvent): void => {
    if (!this.unsaved) return;
    // Now, not after the usual moment: the answer decides whether it may close.
    this.keepNow();
    if (this.failures > 0 || !this.stored) event.preventDefault();
  };

  private seen = (): void => {
    if (document.visibilityState === "hidden") this.leave();
    else if (!this.closed) this.retry();
  };

  private lookLater(): void {
    clearTimeout(this.looking);
    if (!this.closed) this.looking = setTimeout(() => void this.look(), LOOK_EVERY);
  }

  /** Whether somebody else has written, and if so bring it into the window. */
  private look = async (): Promise<void> => {
    clearTimeout(this.looking);
    try {
      if (document.visibilityState === "hidden" || this.unsaved || this.sending) return;
      const { step } = this;
      if ((await this.options.server.head()).revision <= this.base) return;
      const now = await this.options.server.open();
      // Typed while asking: the save that follows brings both together.
      if (this.step !== step || this.closed || now.revision <= this.base) return;
      const had = twins(this.options.text());
      if (!this.options.show(now.document)) return;
      this.base = now.revision;
      this.say({ kind: "saved", at: now.saved_at });
      // The other window's save may be the one that had to keep both.
      this.options.onOther(Math.max(0, twins(now.document) - had));
    } catch {
      // No connection, or the server is being restarted: the next look.
    } finally {
      this.lookLater();
    }
  };
}
