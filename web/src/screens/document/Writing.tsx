/**
 * The open document: the bar, the tools, the sheet, and what happened to it.
 *
 * Three things meet here and none of them knows the others: the editor
 * (`editor.ts`) says that something was written, the saver (`saving/saver.ts`)
 * brings it to the server and what others wrote back, and the list of versions
 * shows an earlier text and restores it.
 */

import type { Editor } from "@tiptap/core";
import { useCallback, useEffect, useRef, useState } from "react";

import {
  type Content,
  head,
  open,
  type Opened,
  restore,
  save,
  type Version,
} from "../../api/documents";
import { Bar } from "./Bar";
import styles from "./Document.module.css";
import { createEditor, HELP, show } from "./editor";
import { Notices, useNotices } from "./Notices";
import { Preview } from "./Preview";
import { newWindow } from "./saving/copies";
import { type Left, sendLeft } from "./saving/left";
import { Saver, type SaveState } from "./saving/saver";
import sheet from "./Sheet.module.css";
import { Tools } from "./Tools";
import { Versions } from "./Versions";

export type Viewed = Version & { document: Content };

const REFUSED = "در این سند فقط نوشته و جدول جا می‌گیرد؛ تصویر و پرونده را نمی‌توان در آن گذاشت.";
const OTHER = "متن از پنجره‌ای دیگر هم نوشته شد و آن نوشته‌ها به اینجا آمد.";
const TWICE =
  "در پنجره‌ای دیگر هم همین بند نوشته شده بود. هیچ‌کدام پاک نشد: نوشتهٔ دیگر با نشانِ «نسخهٔ دیگرِ همین بند» زیر آن آمده است.";

const SENT = "نوشته‌ای که پیش‌تر ذخیره نشده بود و در این مرورگر مانده بود، اکنون ذخیره شد.";
const WAITING =
  "نوشته‌ای از پیش در این مرورگر مانده که هنوز به سرور نرسیده است. خودمان دوباره می‌فرستیم؛ تا آن زمان همین‌جا می‌ماند.";
const KEPT =
  "نوشته‌ای ذخیره‌نشده در این مرورگر مانده که سرور آن را نپذیرفت. آن را پاک نکرده‌ایم؛ لطفاً به ما خبر دهید.";

/** How often writing left behind by an earlier window is sent again. */
const SEND_AGAIN = 10_000;

/** Bring the first paragraph that is there twice onto the screen. */
function goToSecond(): void {
  document
    .querySelector(".doc-second")
    ?.scrollIntoView({ block: "center", behavior: "smooth" });
}

export function Writing({
  opened,
  left,
  onUnreadable,
}: {
  opened: Opened;
  left: Left;
  onUnreadable: (why: string) => void;
}) {
  const place = useRef<HTMLDivElement>(null);
  const saver = useRef<Saver | null>(null);
  const [editor, setEditor] = useState<Editor | null>(null);
  const [state, setState] = useState<SaveState | null>(null);
  const [listed, setListed] = useState(false);
  const [viewed, setViewed] = useState<Viewed | null>(null);
  const { notices, tell, dismiss } = useNotices();

  useEffect(() => {
    if (!place.current) return undefined;
    let made: Editor;
    try {
      made = createEditor({
        element: place.current,
        content: opened.document,
        editable: true,
        onWritten: () => saver.current?.changed(),
        onRefused: () => tell("refused", REFUSED),
      });
    } catch (reason) {
      // Better no page than an empty one that saves itself over the text.
      onUnreadable(String(reason));
      return undefined;
    }
    const { slug } = opened;
    const keeper = new Saver({
      slug,
      window: newWindow(),
      opened,
      server: {
        save: (body, leaving) => save(slug, body, leaving),
        head: () => head(slug),
        open: () => open(slug),
      },
      text: () => made.getJSON(),
      show: (document) => show(made, document),
      onState: setState,
      onOther: (twice) =>
        twice
          ? tell("twice", TWICE, {
              name: "نشانم بده",
              act: () => {
                // Over an old version, the text it points to is out of sight.
                setViewed(null);
                requestAnimationFrame(goToSecond);
              },
            })
          : tell("other", OTHER),
    });
    saver.current = keeper;
    setEditor(made);
    return () => {
      keeper.close();
      made.destroy();
      saver.current = null;
      setEditor(null);
    };
    // Opened once; everything after comes through the saver.
  }, [opened, onUnreadable, tell]);

  useEffect(() => {
    let again: ReturnType<typeof setTimeout> | undefined;
    let gone = false;
    const told = (now: Left) => {
      if (gone) return;
      if (now.refused.length) tell("kept", KEPT);
      if (now.waiting) {
        tell("left", WAITING);
        again = setTimeout(() => {
          void sendLeft(opened.slug, saver.current?.name).then((next) => {
            told(next);
            // It is on the server now, and not yet in this window.
            if (next.sent) saver.current?.retry();
          });
        }, SEND_AGAIN);
      } else if (now.sent) tell("left", SENT);
    };
    told(left);
    return () => {
      gone = true;
      clearTimeout(again);
    };
  }, [left, opened.slug, tell]);

  const bringBack = useCallback(
    async (version: Viewed): Promise<void> => {
      const keeper = saver.current;
      if (!keeper || !editor) return;
      if (!(await keeper.settle())) {
        tell("restore", "تا نوشته‌های تازه ذخیره نشود، نمی‌توان نسخهٔ پیشین را برگرداند.");
        return;
      }
      try {
        const now = await restore(opened.slug, version.revision);
        // Written meanwhile? Then the save that follows brings both together.
        if (!keeper.replaced(now, () => show(editor, now.document))) keeper.retry();
        setViewed(null);
        setListed(false);
        tell("restore", "نسخهٔ پیشین برگشت. متنی که پیش از آن بود هم در فهرست نسخه‌ها مانده است.");
      } catch {
        tell("restore", "نسخه برنگشت، چون سرور پاسخ نداد. متن کنونی دست‌نخورده است.");
      }
    },
    [editor, opened.slug, tell],
  );

  return (
    <div className={styles.screen}>
      <header className={styles.top}>
        <Bar
          title={opened.title_fa}
          slug={opened.slug}
          state={state}
          opened={opened}
          listed={listed}
          onRetry={() => saver.current?.retry()}
          onList={() => {
            // The list should hold what was just written, too.
            void saver.current?.settle();
            setListed(!listed);
            setViewed(null);
          }}
        />
        {editor && !viewed ? <Tools editor={editor} /> : null}
      </header>

      <Notices notices={notices} onDismiss={dismiss} />

      <div className={styles.desk} data-viewing={Boolean(viewed)}>
        <main className={styles.sheets}>
          {viewed && editor ? (
            <Preview
              version={viewed}
              current={editor.state.doc}
              onRestore={() => bringBack(viewed)}
              onLeave={() => setViewed(null)}
            />
          ) : null}
          <div className={sheet.sheet} hidden={Boolean(viewed)}>
            <p id={HELP} className="visually-hidden">
              برای بیرون رفتن از متن با صفحه‌کلید، کلید Esc را بزنید.
            </p>
            <div ref={place} className={sheet.text} />
          </div>
        </main>
        {listed ? (
          <Versions
            slug={opened.slug}
            viewed={viewed?.revision ?? null}
            newest={state?.kind === "saved" ? state.at : null}
            onView={setViewed}
            onClose={() => {
              setListed(false);
              setViewed(null);
            }}
          />
        ) : null}
      </div>
    </div>
  );
}
