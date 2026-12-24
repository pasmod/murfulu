/**
 * The slim bar: the way back, what this is, whether it is saved, the link to
 * hand on, and the versions.
 */

import { useState } from "react";
import { Link } from "react-router-dom";

import type { Opened } from "../../api/documents";
import styles from "./Document.module.css";
import { ICONS } from "./icons";
import type { SaveState } from "./saving/saver";
import { when } from "./when";

const HERE = "نوشته در همین مرورگر نگه داشته شد.";
const STAY = "این صفحه را نبندید.";

/** What the state is called. Never «ذخیره شد» before the server has said so. */
export function saying(state: SaveState | null, opened: Opened): string {
  if (!state) {
    return opened.written_in
      ? `آخرین ذخیره: ${when(opened.saved_at)}`
      : "نوشته خودبه‌خود ذخیره می‌شود";
  }
  switch (state.kind) {
    case "saved":
      return `ذخیره شد، ${when(state.at)}`;
    case "saving":
      return "در حال ذخیره…";
    case "offline":
      return `ذخیره نشد: اتصال نیست. ${state.kept ? HERE : STAY}`;
    case "locked":
      return `ذخیره نشد: سایت دوباره گذرواژه می‌خواهد. ${state.kept ? `${HERE} صفحه را از نو باز کنید.` : STAY}`;
    case "refused":
      return `ذخیره نشد: سرور متن را نپذیرفت. ${state.kept ? HERE : STAY}`;
  }
}

function CopyLink({ slug }: { slug: string }) {
  const [done, setDone] = useState<"" | "copied" | "by-hand">("");
  const address = `${window.location.origin}/questions/document/${slug}`;

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(address);
      setDone("copied");
      setTimeout(() => setDone(""), 4_000);
    } catch {
      // The browser would not: then the address is shown, ready to be copied.
      setDone("by-hand");
    }
  };

  if (done === "by-hand") {
    return (
      <input
        className={styles.address}
        dir="ltr"
        readOnly
        value={address}
        aria-label="پیوند این سند"
        ref={(field) => field?.select()}
        onBlur={() => setDone("")}
      />
    );
  }
  return (
    <button type="button" className={styles.action} onClick={() => void copy()}>
      {ICONS.link}
      <span>رونوشت پیوند</span>
      <span className={styles.done} role="status">
        {done === "copied" ? "رونوشت شد" : ""}
      </span>
    </button>
  );
}

export function Bar({
  title,
  slug,
  state,
  opened,
  listed,
  onRetry,
  onList,
}: {
  title: string;
  slug: string;
  state: SaveState | null;
  opened: Opened;
  listed: boolean;
  onRetry: () => void;
  onList: () => void;
}) {
  const said = saying(state, opened);
  const failed = state !== null && state.kind !== "saved" && state.kind !== "saving";
  return (
    <div className={styles.bar}>
      <Link className={styles.back} to="/questions">
        {ICONS.back}
        <span>پرسش‌ها</span>
      </Link>
      <strong className={styles.title}>{title}</strong>
      <p className={styles.state} data-state={failed ? "failed" : (state?.kind ?? "saved")}>
        <span>{said}</span>
        {failed ? (
          <button type="button" onClick={onRetry}>
            تلاش دوباره
          </button>
        ) : null}
      </p>
      {/* A screen reader hears of trouble, and not of every save. */}
      <span className="visually-hidden" role="status">
        {failed ? said : ""}
      </span>
      <div className={styles.actions}>
        <CopyLink slug={slug} />
        <button
          type="button"
          className={styles.action}
          aria-expanded={listed}
          onClick={onList}
        >
          {ICONS.history}
          <span>نسخه‌ها</span>
        </button>
      </div>
    </div>
  );
}
