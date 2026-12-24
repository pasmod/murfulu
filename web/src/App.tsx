/**
 * The routes.
 *
 * One route per screen in `shell/screens.ts`, so a screen cannot appear in the
 * menu without a page behind it. A screen with no component yet gets the
 * placeholder, which says what it is for and which task builds it.
 */

import { lazy, type ReactElement, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import { Placeholder } from "./screens/Placeholder";
import { Affixes } from "./screens/affixes/Affixes";
import { Bank } from "./screens/bank/Bank";
import { Build } from "./screens/build/Build";
import { Compare } from "./screens/compare/Compare";
import { Compound } from "./screens/compound/Compound";
import { Corpus } from "./screens/corpus/Corpus";
import { Explain } from "./screens/explain/Explain";
import { Meanings } from "./screens/meanings/Meanings";
import { Questions } from "./screens/questions/Questions";
import { Rules } from "./screens/rules/Rules";
import { Search } from "./screens/search/Search";
import { Texts } from "./screens/texts/Texts";
import { Word } from "./screens/word/Word";
import { SCREENS } from "./shell/screens";
import { Shell } from "./shell/Shell";

/**
 * The document screen, fetched when it is opened: it brings an editor with it
 * that no other screen needs. It has no place in the menu and none in the
 * frame — the entry on the questions screen leads to it.
 */
const DocumentScreen = lazy(async () => ({
  default: (await import("./screens/document/Document")).DocumentScreen,
}));

/** Screens that are built. Everything else is still a placeholder. */
const BUILT: Record<string, () => ReactElement> = {
  "/": Search,
  "/word/:wordId": Word,
  "/build": Build,
  "/compound": Compound,
  "/affixes": Affixes,
  "/explain": Explain,
  "/rules": Rules,
  "/bank": Bank,
  "/texts": Texts,
  "/texts/compare": Compare,
  "/corpus": Corpus,
  "/questions": Questions,
  "/meanings": Meanings,
};

export function App() {
  return (
    <Routes>
      <Route
        path="/questions/document/:slug"
        element={
          <Suspense fallback={null}>
            <DocumentScreen />
          </Suspense>
        }
      />
      <Route element={<Shell />}>
        {SCREENS.map((screen) => {
          const Built = BUILT[screen.path];
          return (
            <Route
              key={screen.path}
              path={screen.path}
              element={Built ? <Built /> : <Placeholder screen={screen} />}
            />
          );
        })}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
