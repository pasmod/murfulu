/** A rule is named by the linguist's number, never by our id, wherever one exists. */

import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { RuleNumber } from "./RuleNumber";
import { forgetRuleNumbers, ruleLabel } from "./ruleNumbers";

function answering(body: unknown, ok = true) {
  return vi.fn().mockResolvedValue({
    ok,
    status: ok ? 200 : 500,
    statusText: "",
    json: async () => body,
  } as Response);
}

afterEach(() => {
  vi.unstubAllGlobals();
  forgetRuleNumbers();
});

describe("a rule on screen", () => {
  it("shows his number in Persian digits and keeps our id for debugging", async () => {
    vi.stubGlobal(
      "fetch",
      answering({ rule_pack_version: "0.3.0", numbers: { "V-023": "143" } }),
    );
    render(<RuleNumber id="V-023" />);
    const shown = await screen.findByText("۱۴۳");
    expect(shown).toHaveAttribute("title", "V-023");
    expect(shown).toHaveAttribute("data-rule", "V-023");
  });

  it("shows the id of a rule his documents never numbered", async () => {
    const api = answering({ rule_pack_version: "0.3.0", numbers: { "V-023": "143" } });
    vi.stubGlobal("fetch", api);
    render(<RuleNumber id="G-10" />);
    expect(await screen.findByText("G-10")).toBeInTheDocument();
  });

  it("falls back to the id when the numbers cannot be loaded", async () => {
    vi.stubGlobal("fetch", answering({ detail: "down" }, false));
    render(<RuleNumber id="N-092" />);
    expect(await screen.findByText("N-092")).toBeInTheDocument();
  });

  it("asks the API once for every rule on the page", async () => {
    const api = answering({ rule_pack_version: "0.3.0", numbers: { "V-023": "143" } });
    vi.stubGlobal("fetch", api);
    render(
      <>
        <RuleNumber id="V-023" />
        <RuleNumber id="V-023" />
      </>,
    );
    expect(await screen.findAllByText("۱۴۳")).toHaveLength(2);
    expect(api).toHaveBeenCalledTimes(1);
  });
});

describe("the label", () => {
  it("writes the number, or the id when there is none", () => {
    expect(ruleLabel("V-072", { "V-072": "48" })).toBe("۴۸");
    expect(ruleLabel("V-006", { "V-072": "48" })).toBe("V-006");
    expect(ruleLabel("V-006", null)).toBe("V-006");
  });
});
