/**
 * An earlier version on the sheet, to be read and not written in, with the
 * lines that the text of today does not have in colour.
 */

import type { Node } from "@tiptap/pm/model";
import { Plugin } from "@tiptap/pm/state";
import { Decoration, DecorationSet } from "@tiptap/pm/view";
import { useEffect, useRef, useState } from "react";

import styles from "./Document.module.css";
import { createEditor } from "./editor";
import sheet from "./Sheet.module.css";
import { when } from "./when";
import type { Viewed } from "./Writing";

/** Every line of a document, as it is written. */
function lines(document: Node): Set<string> {
  const found = new Set<string>();
  document.descendants((node) => {
    if (!node.isTextblock) return true;
    found.add(node.textContent);
    return false;
  });
  return found;
}

export function Preview({
  version,
  current,
  onRestore,
  onLeave,
}: {
  version: Viewed;
  current: Node;
  onRestore: () => Promise<void>;
  onLeave: () => void;
}) {
  const place = useRef<HTMLDivElement>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!place.current) return undefined;
    const shown = createEditor({
      element: place.current,
      content: version.document,
      editable: false,
    });
    const today = lines(current);
    const other: Decoration[] = [];
    shown.state.doc.descendants((node, at) => {
      if (!node.isTextblock) return true;
      if (node.content.size && !today.has(node.textContent)) {
        other.push(Decoration.node(at, at + node.nodeSize, { class: "doc-other" }));
      }
      return false;
    });
    const drawn = DecorationSet.create(shown.state.doc, other);
    shown.registerPlugin(new Plugin({ props: { decorations: () => drawn } }));
    return () => shown.destroy();
  }, [version, current]);

  return (
    <section aria-label="نسخهٔ پیشین">
      <div className={styles.viewing}>
        <p>
          <strong>{when(version.saved_at)}</strong>. این نسخه را فقط می‌توانید بخوانید. آنچه در
          متن کنونی نیست یا جور دیگری است، رنگی است.
        </p>
        <button
          type="button"
          className={styles.restore}
          disabled={busy}
          onClick={() => {
            setBusy(true);
            void onRestore().finally(() => setBusy(false));
          }}
        >
          برگرداندن این نسخه
        </button>
        <button type="button" className={styles.leave} disabled={busy} onClick={onLeave}>
          بازگشت به متن کنونی
        </button>
      </div>
      <div className={sheet.sheet}>
        <div ref={place} className={sheet.text} />
      </div>
    </section>
  );
}
