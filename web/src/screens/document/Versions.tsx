/**
 * The earlier versions, newest first, by day. Pressing one shows it on the
 * sheet; restoring is done there, with the text in front of the reader.
 */

import { useEffect, useRef, useState } from "react";

import { type Kind, type Version, version, versions } from "../../api/documents";
import styles from "./Document.module.css";
import { ICONS } from "./icons";
import { day, time } from "./when";
import type { Viewed } from "./Writing";

const KINDS: Record<Kind, string> = {
  import: "متن بارگذاری‌شده",
  save: "ذخیرهٔ خودکار",
  merge: "دو نوشتهٔ هم‌زمان، کنار هم",
  aside: "یکی از دو نوشتهٔ هم‌زمان، پیش از کنار هم آمدن",
  restore: "نسخه‌ای که برگردانده شد",
};

/** The list cut into days, in its order. */
function byDay(all: Version[]): [string, Version[]][] {
  const days: [string, Version[]][] = [];
  for (const one of all) {
    const name = day(one.saved_at);
    const last = days[days.length - 1];
    if (last?.[0] === name) last[1].push(one);
    else days.push([name, [one]]);
  }
  return days;
}

export function Versions({
  slug,
  viewed,
  newest,
  onView,
  onClose,
}: {
  slug: string;
  viewed: number | null;
  /** When the last save was, so the list is asked for again after one. */
  newest: string | null;
  onView: (version: Viewed | null) => void;
  onClose: () => void;
}) {
  const [all, setAll] = useState<Version[] | null>(null);
  const [failed, setFailed] = useState(false);
  const heading = useRef<HTMLHeadingElement>(null);
  /** The last choice; an answer to an earlier one comes too late. */
  const chosen = useRef(0);

  useEffect(() => {
    heading.current?.focus();
    return () => {
      chosen.current = -1;
    };
  }, []);

  useEffect(() => {
    let gone = false;
    versions(slug)
      .then((found) => {
        if (gone) return;
        setAll(found.versions);
        setFailed(false);
      })
      .catch(() => {
        if (!gone) setFailed(true);
      });
    return () => {
      gone = true;
    };
  }, [slug, newest]);

  const see = (one: Version) => {
    const { revision } = one;
    chosen.current = revision;
    version(slug, revision)
      .then((found) => {
        if (chosen.current !== revision) return;
        onView({ ...one, document: found.document });
        window.scrollTo({ top: 0 });
      })
      .catch(() => setFailed(true));
  };

  const current = all?.find((one) => one.kind !== "aside")?.revision;
  return (
    <aside className={styles.versions} aria-label="نسخه‌های سند">
      <div className={styles.versionsHead}>
        <h2 ref={heading} tabIndex={-1}>
          نسخه‌ها
        </h2>
        <button
          type="button"
          className={styles.dismiss}
          aria-label="بستن نسخه‌ها"
          onClick={onClose}
        >
          {ICONS.close}
        </button>
      </div>
      <p className={styles.versionsSaid}>
        هر نسخه را می‌توانید ببینید و برگردانید. با برگرداندن، چیزی پاک نمی‌شود.
      </p>
      {failed ? <p className={styles.versionsSaid}>نسخه‌ها خوانده نشد؛ اتصال را ببینید.</p> : null}
      {byDay(all ?? []).map(([name, those]) => (
        <section key={name}>
          <h3>{name}</h3>
          <ul>
            {those.map((one) => (
              <li key={one.revision}>
                <button
                  type="button"
                  aria-current={one.revision === viewed ? "true" : undefined}
                  onClick={() => {
                    if (one.revision !== current) return see(one);
                    chosen.current = 0;
                    onView(null);
                  }}
                >
                  <span className={styles.versionTime}>{time(one.saved_at)}</span>
                  <span>{one.revision === current ? "متن کنونی" : KINDS[one.kind]}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </aside>
  );
}
