/**
 * The editor of one document: Tiptap's, set up for this page and for nothing
 * more. Tiptap's React package is not used — it draws nothing this page needs,
 * and the toolbar only has to know when something changed.
 */

import { Editor } from "@tiptap/core";
import { useEffect, useReducer } from "react";

import type { Content } from "../../api/documents";
import { Looks } from "./schema/looks";
import { documentExtensions } from "./schema/nodes";
import { cleanPasted, cleanPastedText } from "./schema/paste";
import { towards } from "./schema/remote";
import { Touch } from "./schema/touch";

export interface Setup {
  element: HTMLElement;
  content: Content;
  editable: boolean;
  /** The writer changed the text — not the server, and not only the caret. */
  onWritten?: () => void;
  /** Something was pasted that a document cannot hold. */
  onRefused?: () => void;
}

const LABEL = "متن سند";
const HELP = "document-help";

export function createEditor(setup: Setup): Editor {
  const { element, content, editable, onWritten, onRefused } = setup;
  const made = new Editor({
    element,
    content,
    editable,
    extensions: [...documentExtensions(), Looks, Touch],
    // The page's own stylesheet has these rules, and no style tag is needed.
    injectCSS: false,
    enableInputRules: false,
    enablePasteRules: false,
    editorProps: {
      attributes: {
        role: editable ? "textbox" : "document",
        "aria-label": LABEL,
        ...(editable ? { "aria-multiline": "true", "aria-describedby": HELP } : {}),
        // Persian and Behnevis are in no browser's word list: every word would
        // be underlined in red.
        spellcheck: "false",
        autocorrect: "off",
        autocapitalize: "off",
      },
      // The bar covers the top of the window; the caret must not go under it.
      scrollThreshold: { top: 150, bottom: 40, left: 0, right: 0 },
      scrollMargin: { top: 170, bottom: 60, left: 0, right: 0 },
      transformPastedHTML: cleanPasted,
      transformPastedText: cleanPastedText,
      handlePaste: (_, event) => {
        const held = event.clipboardData;
        const onlyFiles = Boolean(
          held?.files.length && !held.getData("text/html") && !held.getData("text/plain"),
        );
        if (onlyFiles) onRefused?.();
        return onlyFiles;
      },
      handleDrop: (_, event) => {
        const files = Boolean(event.dataTransfer?.files.length);
        if (files) {
          // The browser would leave the page and open the file instead.
          event.preventDefault();
          onRefused?.();
        }
        return files;
      },
      handleKeyDown: (view, event) => {
        // The way out for a keyboard: Tab belongs to the tables in here.
        if (event.key !== "Escape") return false;
        view.dom.blur();
        document.getElementById("document-tools")?.focus();
        return true;
      },
    },
    onUpdate: ({ transaction }) => {
      if (transaction.docChanged && !transaction.getMeta("remote")) onWritten?.();
    },
  });
  try {
    // Tiptap opens an empty page when it cannot read a text, and an empty page
    // would then be saved. Whatever is shown must be what was given.
    const wanted = made.schema.nodeFromJSON(content);
    wanted.check();
    if (!made.state.doc.eq(wanted)) throw new Error("the text was not taken whole");
  } catch (reason) {
    made.destroy();
    throw reason;
  }
  return made;
}

/** Put the server's text in the window; false while a word is being composed. */
export function show(editor: Editor, content: Content): boolean {
  if (editor.isDestroyed) return true;
  if (editor.view.composing) return false;
  const next = editor.schema.nodeFromJSON(content);
  const change = towards(editor.state, next);
  if (change) editor.view.dispatch(change);
  return true;
}

/** Draw again whenever the text or the caret has moved. */
export function useEditorState(editor: Editor | null): void {
  const [, draw] = useReducer((count: number) => count + 1, 0);
  useEffect(() => {
    if (!editor) return undefined;
    editor.on("transaction", draw);
    return () => {
      editor.off("transaction", draw);
    };
  }, [editor]);
}

export { HELP };
