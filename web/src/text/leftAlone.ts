/**
 * Why a word is out of word formation, said once for every screen.
 *
 * The API names the reason (`left_alone`, murfulu.lexicon.bank.exclusion):
 * a word the linguist files as «وام‌واژه», or one the data marks as Arabic.
 * The linguist's ruling of 2026-12-12: word formation leaves Arabic words alone, while
 * Behnevis keeps reading them. Without this the build screen said that no
 * rule works on the word because the dictionary does not give its kind,
 * which is not the reason.
 */

export type LeftAlone = "arabic" | "loanword";

export const LEFT_ALONE_FA: Record<LeftAlone, string> = {
  arabic:
    "این واژه عربی است، و واژه‌سازی به واژه‌های عربی کاری ندارد: نه از آن‌ها واژه می‌سازد، نه آن‌ها را می‌شکافد.",
  loanword:
    "این واژه در بانک واژه «وام‌واژه» است، و از وام‌واژه‌ها واژه ساخته نمی‌شود.",
};
