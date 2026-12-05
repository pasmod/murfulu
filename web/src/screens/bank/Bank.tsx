/**
 * The word bank (`/bank`): the whole lexicon, browsed by the linguist's groups.
 *
 * Asked for by the linguist with the word bank (2026-11-09): every word of
 * karbon 1.3.2 in his twelve groups and under his names, searchable, with both
 * stems shown for a verb. A word in several groups shows each; a loanword is
 * listed like any other and says that it builds nothing, because that is how
 * he wants them — out of word formation, visible here.
 *
 * The state lives in the address (`?group=…&q=…&page=…`), so a list can be
 * sent as a link and the back button walks back through it.
 */

import type React from "react";
import { type FormEvent, useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { ApiError } from "../../api/client";
import {
  type BankGroups,
  type BankPage,
  type BankWord,
  bankGroups,
  bankPage,
} from "../../api/bank";
import { SCREENS } from "../../shell/screens";
import { Suggest } from "../../suggest/Suggest";
import { wordSource } from "../../suggest/sources";
import { DefinitionText } from "../../text/Definition";
import { Latin } from "../../text/Latin";
import { Num } from "../../text/Num";
import styles from "./Bank.module.css";

const SCREEN = SCREENS.find((one) => one.path === "/bank")!;

/** What the box suggests: any word of the bank, in either script. */
const WORDS = wordSource();

/** Words per page: enough to scan, few enough to read on a phone. */
const PAGE_SIZE = 50;

function asError(reason: unknown): ApiError {
  return reason instanceof ApiError ? reason : new ApiError("unreachable", 0, String(reason));
}

function aborted(reason: unknown): boolean {
  return reason instanceof DOMException && reason.name === "AbortError";
}

function Stems({ word, labels }: { word: BankWord; labels: BankGroups["stem_labels"] }) {
  if (!word.past_stem_fa && !word.present_stem_fa) return null;
  return (
    <dl className={styles.stems}>
      <div>
        <dt>{labels.past || "پیشین‌کاربن"}</dt>
        <dd>
          {word.past_stem_fa ?? "—"}{" "}
          {word.past_stem_latin ? <Latin>{word.past_stem_latin}</Latin> : null}
        </dd>
      </div>
      <div>
        <dt>{labels.present || "کنون‌کاربن"}</dt>
        <dd>
          {word.present_stem_fa ?? "—"}{" "}
          {word.present_stem_latin ? <Latin>{word.present_stem_latin}</Latin> : null}
        </dd>
      </div>
    </dl>
  );
}

function Row({ word, labels }: { word: BankWord; labels: BankGroups["stem_labels"] }) {
  return (
    <li className={styles.word} data-out={!word.in_word_formation || undefined}>
      <p className={styles.head}>
        <span className={styles.spelling}>{word.spelling_fa_marked ?? word.spelling_fa}</span>
        <Latin className={styles.latin}>{word.latin}</Latin>
        {word.latin_variants.length > 0 ? (
          <span className={styles.variants}>
            یا{" "}
            {word.latin_variants.map((one, at) => (
              <span key={one}>
                {at > 0 ? "، " : null}
                <Latin>{one}</Latin>
              </span>
            ))}
          </span>
        ) : null}
      </p>
      <p className={styles.badges}>
        {word.groups.map((group) => (
          <span key={group.key} className={styles.group}>
            {group.label_fa}
          </span>
        ))}
        {!word.in_word_formation ? (
          <span className={styles.out}>در واژه‌سازی به کار نمی‌رود</span>
        ) : null}
        {word.needs_review ? <span className={styles.review}>بازبینی‌نشده</span> : null}
        {word.sense_count > 1 ? (
          <span className={styles.senses}>
            <Num value={word.sense_count} /> مدخل
          </span>
        ) : null}
      </p>
      <Stems word={word} labels={labels} />
      {word.definition_fa ? (
        <p className={styles.definition}>
          <DefinitionText
            text={word.definition_fa}
            truncated={word.definition_truncated}
          />
        </p>
      ) : null}
      {word.in_word_formation ? (
        <p className={styles.actions}>
          <Link to={`/build?word=${encodeURIComponent(word.spelling_fa)}`}>
            واژه‌سازی با این واژه
          </Link>
        </p>
      ) : null}
    </li>
  );
}

export function Bank(): React.ReactElement {
  const [params, setParams] = useSearchParams();
  const group = params.get("group") ?? "";
  const query = params.get("q") ?? "";
  // The word itself, as the reading screen links to it: «دل» and not the
  // three hundred words holding the letters. Dropped by a new search.
  const exact = params.get("exact") === "1" && query !== "";
  // Only a whole page number from 1 up; anything else in the address is page 1.
  const asked = Number(params.get("page") ?? "1");
  const pageNumber = Number.isInteger(asked) && asked >= 1 ? asked : 1;

  const [groups, setGroups] = useState<BankGroups | null>(null);
  const [found, setFound] = useState<BankPage | null>(null);
  // Two requests, two failures: a list that loads must not hide groups that did not.
  const [groupsError, setGroupsError] = useState<ApiError | null>(null);
  const [listError, setListError] = useState<ApiError | null>(null);
  const [busy, setBusy] = useState(false);
  const [typed, setTyped] = useState(query);
  const [groupsAsked, setGroupsAsked] = useState(0);

  useEffect(() => {
    document.title = `${SCREEN.title} — مورفولو`;
  }, []);

  useEffect(() => {
    const stop = new AbortController();
    setGroupsError(null);
    bankGroups(stop.signal)
      .then(setGroups)
      .catch((reason: unknown) => {
        if (!aborted(reason)) setGroupsError(asError(reason));
      });
    return () => stop.abort();
  }, [groupsAsked]);

  useEffect(() => {
    setTyped(query);
    const stop = new AbortController();
    // The last page stays on screen while the next one loads, so the page
    // buttons — and the focus on them — are not torn down under the reader.
    setBusy(true);
    bankPage(
      {
        group: group || undefined,
        q: query || undefined,
        exact,
        offset: (pageNumber - 1) * PAGE_SIZE,
        limit: PAGE_SIZE,
      },
      stop.signal,
    )
      .then((page) => {
        setFound(page);
        setListError(null);
        setBusy(false);
      })
      .catch((reason: unknown) => {
        if (aborted(reason)) return;
        setListError(asError(reason));
        setBusy(false);
      });
    return () => stop.abort();
  }, [group, query, exact, pageNumber]);

  function choose(
    next: { group?: string; q?: string; page?: number; exact?: string },
    replace = false,
  ) {
    const merged = {
      group,
      q: query,
      exact: exact ? "1" : undefined,
      page: String(pageNumber),
      ...next,
    } as Record<
      string,
      string | number | undefined
    >;
    const kept: Record<string, string> = {};
    for (const [name, value] of Object.entries(merged)) {
      if (value !== undefined && value !== "" && !(name === "page" && String(value) === "1")) {
        kept[name] = String(value);
      }
    }
    setParams(kept, { replace });
  }

  // A page past the end — an old link, a hand-typed address — goes to the
  // last one, replacing the address rather than adding to the history.
  const lastPage = found && found.total > 0 ? Math.ceil(found.total / PAGE_SIZE) : 0;
  useEffect(() => {
    if (lastPage > 0 && pageNumber > lastPage) {
      setParams(
        (current) => {
          const next = new URLSearchParams(current);
          next.set("page", String(lastPage));
          return next;
        },
        { replace: true },
      );
    }
  }, [lastPage, pageNumber, setParams]);

  function search(event: FormEvent) {
    event.preventDefault();
    choose({ q: typed.trim(), page: 1, exact: undefined });
  }

  const labels = groups?.stem_labels ?? { past: "", present: "" };
  const total = found?.total ?? 0;
  const first = total === 0 ? 0 : (pageNumber - 1) * PAGE_SIZE + 1;
  const last = Math.min(total, pageNumber * PAGE_SIZE);
  const chosen = groups?.groups.find((one) => one.key === group);

  return (
    <article className={styles.screen}>
      <h1>{SCREEN.title}</h1>
      <p className={styles.purpose}>{SCREEN.purpose}</p>

      {groupsError ? (
        <p className={styles.trouble} role="status">
          نتوانستیم گروه‌های بانک واژه را بیاوریم.{" "}
          <button type="button" onClick={() => setGroupsAsked((n) => n + 1)}>
            دوباره امتحان کنید
          </button>
        </p>
      ) : null}
      {listError ? (
        <p className={styles.trouble} role="status">
          نتوانستیم فهرست واژه‌ها را بیاوریم. کمی بعد دوباره امتحان کنید.
        </p>
      ) : null}

      {groups && !groups.has_bank ? (
        <p className={styles.note}>
          واژه‌نامه‌ای که برنامه الان به کار می‌برد هنوز گروه‌بندی بانک واژه را ندارد، پس
          واژه‌ها را بی‌گروه می‌بینید.
        </p>
      ) : null}

      <nav className={styles.groups} aria-label="گروه‌های بانک واژه">
        <button
          type="button"
          className={styles.pick}
          aria-pressed={group === ""}
          onClick={() => choose({ group: "", page: 1 })}
        >
          همه{" "}
          {groups ? (
            <span className={styles.pickCount}>
              <Num value={groups.total} />
            </span>
          ) : null}
        </button>
        {groups?.groups.map((one) => (
          <button
            key={one.key}
            type="button"
            className={styles.pick}
            aria-pressed={group === one.key}
            onClick={() => choose({ group: one.key, page: 1 })}
          >
            {one.label_fa}{" "}
            <span className={styles.pickCount}>
              <Num value={one.words} />
            </span>
          </button>
        ))}
      </nav>

      {chosen && !chosen.in_word_formation ? (
        <p className={styles.note}>
          زبان‌شناس خواسته است واژه‌های این گروه فعلاً در واژه‌سازی به کار نروند. ولی اینجا
          می‌توانید آن‌ها را ببینید و جست‌وجو کنید.
        </p>
      ) : null}

      <form className={styles.search} onSubmit={search} role="search">
        <label htmlFor="bank-query">جست‌وجو در بانک واژه</label>
        {/* A suggestion is a word of the bank, so taking it asks for that
            word itself — not every word holding its letters — and in the
            whole bank, because the suggestions come from all of it and a
            group could hide the very word that was picked. */}
        <Suggest
          id="bank-query"
          className={styles.query}
          type="search"
          value={typed}
          onChange={setTyped}
          source={WORDS}
          listLabel="واژه‌های بانک"
          onPick={(one) => {
            setTyped(one.word.value);
            choose({ q: one.word.value, page: 1, exact: "1", group: "" });
          }}
          placeholder={SCREEN.invitation}
          maxLength={60}
        />
        <button type="submit" className={styles.go}>
          جست‌وجو
        </button>
      </form>

      {exact ? (
        <p className={styles.note}>
          فقط خودِ «{query}» را می‌بینید.{" "}
          <button
            type="button"
            className={styles.widen}
            onClick={() => choose({ exact: undefined, page: 1 })}
          >
            همهٔ واژه‌هایی را نشان بده که این حرف‌ها را دارند
          </button>
        </p>
      ) : null}

      {found && !busy ? (
        <p className={styles.count} role="status">
          {total === 0 ? (
            exact ? (
              "این املا در بانک واژه مدخلی ندارد."
            ) : (
              "بانک واژه چیزی برای این جست‌وجو ندارد."
            )
          ) : (
            <>
              <Num value={first} />–<Num value={last} /> از <Num value={total} /> واژه
            </>
          )}
        </p>
      ) : (
        <p className={styles.count} role="status">
          در حال خواندن…
        </p>
      )}

      <ol className={styles.list} aria-busy={busy}>
        {found?.words.map((word) => (
          <Row key={`${word.spelling_fa}:${word.latin}`} word={word} labels={labels} />
        ))}
      </ol>

      {total > PAGE_SIZE ? (
        <nav className={styles.pages} aria-label="صفحه‌ها">
          <button
            type="button"
            className={styles.page}
            disabled={pageNumber <= 1}
            onClick={() => choose({ page: pageNumber - 1 })}
          >
            صفحهٔ قبل
          </button>
          <button
            type="button"
            className={styles.page}
            disabled={last >= total}
            onClick={() => choose({ page: pageNumber + 1 })}
          >
            صفحهٔ بعد
          </button>
        </nav>
      ) : null}
    </article>
  );
}
