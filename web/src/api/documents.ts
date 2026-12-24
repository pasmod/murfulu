/**
 * The documents the linguist writes in: opening one, saving it, its versions.
 *
 * The text travels as the editor's own tree — see `src/murfulu/api/documents.py`
 * for what a save answers and `src/murfulu/documents/schema.py` for what a
 * document may hold.
 */

import type { JSONContent } from "@tiptap/core";

import { get, post } from "./client";

export type Content = JSONContent;

export interface Summary {
  slug: string;
  title_fa: string;
  line_fa: string | null;
  /** The newest version. */
  revision: number;
  saved_at: string;
  /** False until somebody has written in it since it was loaded. */
  written_in: boolean;
}

export interface Opened extends Summary {
  document: Content;
}

export interface Head {
  revision: number;
  saved_at: string;
}

export interface SaveAnswer extends Head {
  outcome: "saved" | "unchanged" | "merged";
  /** In how many places both versions had to be kept, one under the other. */
  kept_twice: number;
  /** The text as it now stands, when that is not what was sent. */
  document: Content | null;
}

export type Kind = "import" | "save" | "merge" | "aside" | "restore";

export interface Version extends Head {
  kind: Kind;
  kept_twice: number;
}

const at = (slug: string) => `/documents/${encodeURIComponent(slug)}`;

export function documents(signal?: AbortSignal): Promise<{ documents: Summary[] }> {
  return get("/documents", {}, signal);
}

export function open(slug: string, signal?: AbortSignal): Promise<Opened> {
  return get(at(slug), {}, signal);
}

export function head(slug: string): Promise<Head> {
  return get(`${at(slug)}/head`);
}

export function versions(slug: string): Promise<{ versions: Version[] }> {
  return get(`${at(slug)}/revisions`);
}

export function version(
  slug: string,
  revision: number,
): Promise<Version & { document: Content }> {
  return get(`${at(slug)}/revisions/${revision}`);
}

export function restore(
  slug: string,
  revision: number,
): Promise<Head & { document: Content }> {
  return post(`${at(slug)}/restore`, { revision });
}

/** One save. `leaving` lets the browser finish it after the page is gone. */
export function save(
  slug: string,
  body: { base: number; window: string; step: number; packed: string },
  leaving = false,
): Promise<SaveAnswer> {
  return post(`${at(slug)}/revisions`, body, {}, undefined, leaving);
}
