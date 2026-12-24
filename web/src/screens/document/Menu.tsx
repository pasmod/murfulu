/**
 * A button of the toolbar that opens a small panel of choices.
 *
 * The panel is placed against the window, not the bar: on a phone the bar
 * scrolls inside itself, and a panel inside it would be cut off at its edge.
 * The bar stays at the top while the page scrolls, so the panel stays, too.
 */

import { type ReactNode, useCallback, useEffect, useId, useRef, useState } from "react";

import styles from "./Tools.module.css";

export function Menu({
  name,
  icon,
  children,
}: {
  name: string;
  icon: ReactNode;
  children: (close: () => void) => ReactNode;
}) {
  const [open, setOpen] = useState(false);
  const id = useId();
  const button = useRef<HTMLButtonElement>(null);
  const panel = useRef<HTMLDivElement>(null);
  const close = useCallback(() => setOpen(false), []);

  useEffect(() => {
    if (!open || !button.current || !panel.current) return undefined;
    const [from, own] = [button.current.getBoundingClientRect(), panel.current];
    const room = document.documentElement.clientWidth - own.offsetWidth - 8;
    // Its right edge under the button's, moved in where the window ends.
    const left = Math.max(8, Math.min(from.right - own.offsetWidth, room));
    own.style.insetBlockStart = `${from.bottom + 4}px`;
    own.style.left = `${left}px`;

    const away = (event: Event) => {
      const target = event.target as Node;
      if (own.contains(target) || button.current?.contains(target)) return;
      close();
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      close();
      button.current?.focus();
    };
    document.addEventListener("pointerdown", away);
    document.addEventListener("keydown", escape);
    window.addEventListener("resize", close);
    return () => {
      document.removeEventListener("pointerdown", away);
      document.removeEventListener("keydown", escape);
      window.removeEventListener("resize", close);
    };
  }, [open, close]);

  return (
    <>
      <button
        ref={button}
        type="button"
        className={styles.tool}
        title={name}
        aria-label={name}
        aria-expanded={open}
        aria-controls={open ? id : undefined}
        onMouseDown={(event) => event.preventDefault()}
        onClick={(event) => {
          setOpen(!open);
          // Opened with the keyboard, the first choice is where to go on.
          if (!open && event.detail === 0) {
            requestAnimationFrame(() =>
              panel.current?.querySelector<HTMLElement>("button:not(:disabled)")?.focus(),
            );
          }
        }}
      >
        {icon}
      </button>
      {open ? (
        <div
          ref={panel}
          id={id}
          className={styles.panel}
          role="group"
          aria-label={name}
          data-panel="true"
          onMouseDown={(event) => event.preventDefault()}
        >
          {children(close)}
        </div>
      ) : null}
    </>
  );
}
