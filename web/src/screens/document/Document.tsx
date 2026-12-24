/**
 * A document the linguist writes in, full screen, at an address of its own.
 *
 * **It stands outside the app's frame.** The other screens are looked things
 * up in; this one is a sheet of paper to write on, as in Word, so the menu is
 * gone and one slim bar has the way back. The address opens it directly, and
 * the site's password is still in front of it, as of everything here.
 *
 * This file only opens it: writing an earlier window could not save goes to
 * the server first, then the text is fetched, so what is on the screen is
 * always everything there is. The rest is `Writing.tsx`.
 */

import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { ApiError } from "../../api/client";
import { type Opened, open } from "../../api/documents";
import { Waiting } from "../../text/Waiting";
import styles from "./Document.module.css";
import { type Left, sendLeft } from "./saving/left";
import { Writing } from "./Writing";

interface Ready {
  opened: Opened;
  left: Left;
}

function said(error: ApiError): string {
  if (error.trouble === "missing") return "سندی با این نشانی نیست.";
  if (error.trouble === "unidentified") {
    return "برای دیدن سند، گذرواژهٔ سایت لازم است. صفحه را از نو باز کنید.";
  }
  return "سند باز نشد، چون سرور پاسخ نداد. اگر چیزی نوشته بودید که ذخیره نشده بود، در همین مرورگر مانده است.";
}

export function DocumentScreen() {
  const { slug = "" } = useParams();
  const [ready, setReady] = useState<Ready | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const stop = new AbortController();
    setReady(null);
    setError(null);
    sendLeft(slug)
      .then(async (left) => ({ left, opened: await open(slug, stop.signal) }))
      .then((both) => {
        if (stop.signal.aborted) return;
        document.title = `${both.opened.title_fa} — مورفولو`;
        setReady(both);
      })
      .catch((reason: unknown) => {
        if (stop.signal.aborted) return;
        setError(
          reason instanceof ApiError
            ? reason
            : new ApiError("unreachable", 0, String(reason)),
        );
      });
    return () => stop.abort();
  }, [slug, attempt]);

  if (ready) {
    return (
      <Writing
        key={slug}
        opened={ready.opened}
        left={ready.left}
        onUnreadable={(why) => {
          setReady(null);
          setError(new ApiError("unreachable", 0, why));
        }}
      />
    );
  }
  return (
    <main className={styles.before}>
      {error ? (
        <>
          <h1>سند</h1>
          <p className={styles.trouble}>{said(error)}</p>
          <p className={styles.ways}>
            {error.trouble === "missing" ? null : (
              <button
                type="button"
                className={styles.again}
                onClick={() => setAttempt(attempt + 1)}
              >
                تلاش دوباره
              </button>
            )}
            <Link to="/questions">بازگشت به پرسش‌ها</Link>
          </p>
        </>
      ) : (
        <Waiting />
      )}
    </main>
  );
}
