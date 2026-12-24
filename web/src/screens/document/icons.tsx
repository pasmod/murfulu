/** The toolbar's drawings. Each stands beside a Persian name, never alone. */

import type { ReactElement, ReactNode } from "react";

function drawn(inside: ReactNode): ReactElement {
  return (
    <svg
      viewBox="0 0 20 20"
      width="20"
      height="20"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {inside}
    </svg>
  );
}

export const ICONS = {
  undo: drawn(<path d="M7 4 3.5 7.5 7 11M4 7.5h8a4.5 4.5 0 0 1 0 9H8" />),
  redo: drawn(<path d="m13 4 3.5 3.5L13 11M16 7.5H8a4.5 4.5 0 0 0 0 9h4" />),
  /* The list runs from the right, as the text does. */
  bullets: drawn(
    <path d="M3 5h9M3 10h9M3 15h9M16.5 5h.01M16.5 10h.01M16.5 15h.01" strokeWidth="1.8" />,
  ),
  numbers: drawn(
    <>
      <path d="M3 5h8M3 10h8M3 15h8" />
      <path d="M16.5 3.2v3.6M15 9.2c1.2-1 2.8.2 1.8 1.4L15 12h2.6M15 14.4c2.6-.8 2.8 1.4 1.2 1.4 1.8 0 1.4 2.4-1.2 1.6" strokeWidth="1.2" />
    </>,
  ),
  leftToRight: drawn(<path d="M9 3.5v9M12.5 3.5v9M14.5 3.5H8a2.6 2.6 0 0 0 0 5.2h1M3 16h13M13.5 13.8 16 16l-2.5 2.2" />),
  table: drawn(<path d="M3 4h14v12H3zM3 8h14M3 12h14M8 4v12M12.5 4v12" />),
  ink: drawn(
    <>
      <path d="m5.5 13 4.5-10 4.5 10M7 10h6" />
      <path d="M4 17h12" strokeWidth="2.6" />
    </>,
  ),
  marker: drawn(
    <>
      <path d="m7 10.5 6.5-7 3 3-7 6.5H7z" />
      <path d="M4 17h12" strokeWidth="2.6" />
    </>,
  ),
  link: drawn(
    <path d="M8.5 11.5a3 3 0 0 0 4.3 0l2.7-2.7a3 3 0 0 0-4.3-4.3l-.9.9M11.5 8.5a3 3 0 0 0-4.3 0l-2.7 2.7a3 3 0 0 0 4.3 4.3l.9-.9" />,
  ),
  history: drawn(<path d="M4 4v3.5h3.5M4.3 7.3a6.5 6.5 0 1 1-.7 4M10.5 7v3.5l2.5 1.5" />),
  /* Back is to the right in a page that runs from there. */
  back: drawn(<path d="M4 10h12M11.5 5 16 10l-4.5 5" />),
  close: drawn(<path d="m5 5 10 10M15 5 5 15" />),
};
