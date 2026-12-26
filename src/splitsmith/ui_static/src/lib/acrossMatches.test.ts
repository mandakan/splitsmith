import { describe, expect, it } from "vitest";

import type { ShooterTime } from "@/lib/api";
import { emptyReason, level, newestFirst, slowHref, timeSummary, type SlowInterval } from "@/lib/acrossMatches";

const time = (extra: Partial<ShooterTime>): ShooterTime => ({
  shooter_id: 7,
  name: "Anna",
  you: false,
  stage_count: 0,
  classes: [],
  matches: [],
  ...extra,
});
const match = (name: string) => ({
  match_id: name,
  match_name: name,
  match_date: null,
  slug: "me",
  stage_count: 1,
  draw_s: null,
  split_s: null,
  transition_s: null,
});
const slow: SlowInterval = {
  match_id: "M1",
  match_name: "Open",
  slug: "anna",
  stage_number: 4,
  stage_name: "B6",
  shot_number: 9,
  at_s: 11.2504,
  seconds: 1.9,
};

describe("acrossMatches", () => {
  it("counts checked stages and matches under the title", () => {
    expect(timeSummary(time({ stage_count: 1, matches: [match("a")] }))).toBe("Anna · 1 checked stage in 1 match");
    expect(timeSummary(time({ name: null, stage_count: 5, matches: [match("a"), match("b")] }))).toBe(
      "5 checked stages in 2 matches",
    );
  });

  it("opens a slow interval at its shot in Breakdown", () => {
    expect(slowHref(slow)).toBe("/match/M1/breakdown/anna/4?t=11.25&shot=9");
    expect(slowHref({ ...slow, match_id: null })).toBeNull();
  });

  it("says why there is nothing to show", () => {
    expect(emptyReason(time({ shooter_id: null }))).toBe("who");
    expect(emptyReason(time({}))).toBe("stages");
    expect(emptyReason(time({ stage_count: 2 }))).toBe("few");
  });

  it("shows a missing figure as a dash and the newest match first", () => {
    expect(level(null)).toBe("-");
    expect(newestFirst([match("old"), match("new")]).map((m) => m.match_name)).toEqual(["new", "old"]);
  });
});
