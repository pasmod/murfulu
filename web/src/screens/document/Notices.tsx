/** What happened to the text while it was open, said until it is dismissed. */

import { useCallback, useState } from "react";

import styles from "./Document.module.css";
import { ICONS } from "./icons";

export interface Notice {
  /** One of a kind at a time: a second merge replaces the first's sentence. */
  id: string;
  said: string;
  action?: { name: string; act: () => void };
}

export function useNotices() {
  const [notices, setNotices] = useState<Notice[]>([]);
  const dismiss = useCallback((id: string) => {
    setNotices((all) => all.filter((one) => one.id !== id));
  }, []);
  const tell = useCallback((id: string, said: string, action?: Notice["action"]) => {
    setNotices((all) => [...all.filter((one) => one.id !== id), { id, said, action }]);
  }, []);
  return { notices, tell, dismiss };
}

export function Notices({
  notices,
  onDismiss,
}: {
  notices: Notice[];
  onDismiss: (id: string) => void;
}) {
  return (
    <div className={styles.notices} role="status">
      {notices.map((one) => (
        <div key={one.id} className={styles.notice}>
          <p>{one.said}</p>
          {one.action ? (
            <button type="button" className={styles.noticeAction} onClick={one.action.act}>
              {one.action.name}
            </button>
          ) : null}
          <button
            type="button"
            className={styles.dismiss}
            aria-label="بستن این پیام"
            onClick={() => onDismiss(one.id)}
          >
            {ICONS.close}
          </button>
        </div>
      ))}
    </div>
  );
}
