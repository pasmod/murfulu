/**
 * On touch, the caret goes into the line that was touched.
 *
 * WebKit moves a tap to the end of the nearest word. After a full stop there
 * is no word left in the line, so it takes the first one of the *next*
 * paragraph: whoever taps behind «درست است.» in an answer box goes on writing
 * in the heading below it. Measured on the test text in WebKit at an iPad's
 * width: 35 of 83 lines. It does the same without this editor.
 *
 * Only the wrong paragraph is put right. Where in the line the caret lands is
 * left to the browser, and so is every selection of more than one place.
 */

import { Extension } from "@tiptap/core";
import { Plugin, Selection } from "@tiptap/pm/state";
import type { EditorView } from "@tiptap/pm/view";

/** A click this long after a touch is that touch's own. */
const SAME_TOUCH = 700;
/** Some versions place the caret only after the click has been told. */
const LATER = 90;

/** The caret as it should be, looked up while the page still stands still. */
function touchedAt(view: EditorView, x: number, y: number): () => void {
  const touched = view.posAtCoords({ left: x, top: y });
  const { doc } = view.state;
  if (!touched) return () => {};
  const wanted = Selection.near(doc.resolve(touched.pos), -1);
  return () => {
    if (view.isDestroyed || !view.hasFocus() || view.state.doc !== doc) return;
    const { selection, tr } = view.state;
    if (!wanted.empty || !selection.empty) return;
    if (!wanted.$head.sameParent(selection.$head)) view.dispatch(tr.setSelection(wanted));
  };
}

export const Touch = Extension.create({
  name: "touch",
  addProseMirrorPlugins: () => {
    let last = 0;
    return [
      new Plugin({
        props: {
          handleDOMEvents: {
            touchend: () => {
              last = Date.now();
              return false;
            },
            click: (view, event) => {
              if (Date.now() - last > SAME_TOUCH || event.detail > 1) return false;
              // The keyboard of a tablet comes up now and moves the page.
              const putRight = touchedAt(view, event.clientX, event.clientY);
              requestAnimationFrame(putRight);
              setTimeout(putRight, LATER);
              return false;
            },
          },
        },
      }),
    ];
  },
});
