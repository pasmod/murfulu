/**
 * When something was saved, in Persian: the time alone for today, the day with
 * it otherwise. The calendar is the European one, as everywhere in the app
 * (`screens/corpus/Corpus.tsx`).
 */

const TIME = new Intl.DateTimeFormat("fa-IR-u-ca-gregory", {
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});
const DAY = new Intl.DateTimeFormat("fa-IR-u-ca-gregory", {
  day: "numeric",
  month: "long",
  year: "numeric",
});

function sameDay(one: Date, other: Date): boolean {
  return one.toDateString() === other.toDateString();
}

export function when(stamp: string, now: Date = new Date()): string {
  const then = new Date(stamp);
  if (Number.isNaN(then.getTime())) return "";
  const time = `ساعت ${TIME.format(then)}`;
  return sameDay(then, now) ? time : `${DAY.format(then)}، ${time}`;
}

/** The day a version belongs under in the list: «امروز», «دیروز» or its date. */
export function day(stamp: string, now: Date = new Date()): string {
  const then = new Date(stamp);
  const before = new Date(now);
  before.setDate(now.getDate() - 1);
  if (sameDay(then, now)) return "امروز";
  if (sameDay(then, before)) return "دیروز";
  return DAY.format(then);
}

export function time(stamp: string): string {
  return TIME.format(new Date(stamp));
}
