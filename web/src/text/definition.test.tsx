/**
 * A cut Dehkhoda definition says it was cut (the linguist's answer L10c); a
 * whole one says nothing extra.
 */

import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CUT_NOTE, DefinitionText, isCut } from "./Definition";

const WHOLE = "آدمی نرینه. مقابل زن.";
const CUT = "ب".repeat(200);

describe("a definition", () => {
  it("adds nothing to a whole one", () => {
    const { container } = render(<DefinitionText text={WHOLE} />);
    expect(container.textContent).toBe(WHOLE);
    expect(screen.queryByText(CUT_NOTE)).not.toBeInTheDocument();
  });

  it("marks a cut one with «…» and says the rest is in Dehkhoda", () => {
    const { container } = render(<DefinitionText text={CUT} />);
    expect(container.textContent?.startsWith(`${CUT}…`)).toBe(true);
    expect(screen.getByText(CUT_NOTE)).toBeInTheDocument();
    expect(CUT_NOTE).toContain("دهخدا");
    expect(CUT_NOTE).toContain("۲۰۰");
  });

  it("believes karbon's own flag over the length", () => {
    expect(isCut(WHOLE, true)).toBe(true);
    expect(isCut(CUT, false)).toBe(false);
    expect(isCut(CUT, null)).toBe(true);
    expect(isCut(WHOLE)).toBe(false);
  });
});
