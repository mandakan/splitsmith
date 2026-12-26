import { describe, expect, it } from "vitest";

import type { CoachIntervalClass, CoachMatchDistributions, CoachShot, StageEvent } from "@/lib/api";
import { LANE_TICK } from "@/components/coach/laneDrag";
import { CHIP_TICK_BG } from "@/components/ui/chipTicks";
import { INTERVAL_TONE } from "@/lib/splits";
import { BUDGET_TICK, matchBudget, timeBudget } from "@/lib/timeBudget";

// Stage 03 B6 Rear as seeded by scripts/seed_demo_match.py (real times
// read off staging 2026-09-13, classes from the auto-classifier).
const T = [1.97, 3.28, 4.21, 5.24, 5.91, 6.62, 7.42, 8.83, 9.31, 9.87, 10.36, 10.61, 13.76, 14.37, 14.69, 15.85, 16.37, 17.62, 18.24, 19.59, 20.64, 21.72, 22.37, 23.21, 23.75, 24.95, 25.72, 26.55, 31.48, 32.09];
const C: CoachIntervalClass[] = ["first_shot", "movement", "transition", "movement", "transition", "transition", "transition", "movement", "split", "transition", "split", "split", "movement", "transition", "split", "movement", "transition", "movement", "transition", "movement", "movement", "movement", "transition", "transition", "transition", "movement", "transition", "transition", "movement", "transition"];

function shots(times: number[], classes: (CoachIntervalClass | null)[]): CoachShot[] {
  return times.map((t, i) => ({
    id: `cand-${i + 1}`,
    shot_number: i + 1,
    ms_after_beep: Math.round(t * 1000),
    time_from_beep: t,
    time_absolute: t + 5,
    split: Math.round((t - (i === 0 ? 0 : times[i - 1])) * 1000) / 1000,
    interval_class: classes[i],
    interval_class_source: classes[i] ? "auto" : null,
    improvement_flag: false,
    coaching_note: null,
    stale: false,
    reload_hint: false,
  }));
}

const DIST = {
  first_shot_seconds: [1.84, 1.97, 1.72, 1.69],
  distributions: [
    { interval_class: "movement", mean_s: 1.41, median_s: 1.4, count: 30 },
    { interval_class: "transition", mean_s: 0.73, median_s: 0.7, count: 40 },
    { interval_class: "split", mean_s: 0.405, median_s: 0.4, count: 20 },
  ],
} as unknown as CoachMatchDistributions;

describe("timeBudget", () => {
  const b = timeBudget(shots(T, C), DIST);

  it("sums to the stage time within 1 ms and orders the taxonomy", () => {
    expect(Math.abs(b.total - 32.09)).toBeLessThan(0.001);
    expect(b.segments.map((s) => s.cls)).toEqual(["first_shot", "movement", "transition", "split"]);
    expect(b.classified).toBe(true);
  });

  it("reads the spec's stage-03 figures", () => {
    const by = Object.fromEntries(b.segments.map((s) => [s.cls, s]));
    expect(by.movement.seconds).toBeCloseTo(18.92, 2);
    expect(Math.round(by.movement.share * 100)).toBe(59);
    expect(by.movement.count).toBe(11);
    expect(by.transition.seconds).toBeCloseTo(9.66, 2);
    expect(Math.round(by.transition.share * 100)).toBe(30);
    expect(by.first_shot.seconds).toBeCloseTo(1.97, 2);
    expect(by.split.seconds).toBeCloseTo(1.54, 2);
    expect(by.split.avg).toBeCloseTo(0.385, 3);
    expect(by.split.vsMatch).toBeCloseTo(-0.02, 3);
    // Draw baseline from first_shot_seconds: mean 1.805.
    expect(by.first_shot.vsMatch).toBeCloseTo(1.97 - 1.805, 3);
  });

  it("names shots 13 and 29 as movement outliers (over twice the match median)", () => {
    const mv = b.segments.find((s) => s.cls === "movement")!;
    expect(mv.outliers.map((o) => o.shotNumber)).toEqual([13, 29]);
    expect(mv.outliers[1].seconds).toBeCloseTo(4.93, 2);
    expect(b.outlierCount).toBe(2);
  });

  it("an unclassified stage is one segment with no baseline judgement", () => {
    const u = timeBudget(shots([1.8, 2.1, 3.5], [null, null, null]), DIST);
    expect(u.segments).toHaveLength(1);
    expect(u.segments[0]).toMatchObject({ cls: "unclassified", count: 3, share: 1, vsMatch: null, outliers: [] });
    expect(u.classified).toBe(false);
    expect(u.total).toBeCloseTo(3.5, 3);
  });

  it("is empty without shots", () => {
    expect(timeBudget([], null)).toEqual({ total: 0, segments: [], outlierCount: 0, classified: false });
  });
});

describe("matchBudget", () => {
  it("shares the axis, sums classified seconds by class, counts outliers and classified stages", () => {
    const m = matchBudget(
      [
        { stageNumber: 3, stageName: "B6 Rear", shots: shots(T, C) },
        { stageNumber: 5, stageName: "B5 Rear", shots: shots([1.8, 2.1, 3.5], [null, null, null]) },
      ],
      DIST,
    );
    expect(m.maxTotal).toBeCloseTo(32.09, 3);
    expect(m.classifiedCount).toBe(1);
    expect(m.outlierCount).toBe(2);
    expect(Math.round((m.shareByClass.movement ?? 0) * 100)).toBe(59);
    expect(m.shareByClass.unclassified).toBeUndefined();
  });
});

describe("the draw's hue", () => {
  it("is one hue for the draw interval and the draw region, and never the brand red", () => {
    expect(CHIP_TICK_BG[BUDGET_TICK.first_shot]).toBe(CHIP_TICK_BG[LANE_TICK.draw]);
    expect(CHIP_TICK_BG[BUDGET_TICK.first_shot]).not.toBe("bg-led");
  });
});

describe("the Reclassify tones", () => {
  it("use each class's chip hue", () => {
    for (const cls of Object.keys(INTERVAL_TONE) as (keyof typeof INTERVAL_TONE)[]) {
      const hue = CHIP_TICK_BG[BUDGET_TICK[cls]].replace(/^bg-/, "");
      expect(INTERVAL_TONE[cls].split(" ")[0]).toBe(`text-${hue}`);
    }
  });
});

describe("timeBudget on a broken-down stage (#1528)", () => {
  // Draw 1.5; a 2.5 s gap classed transition holding a 1.0 s reload and a
  // movement over 1.5 s of it, half of it overlapping the reload; then a split.
  const S = shots([1.5, 1.8, 4.3, 4.6], ["first_shot", "split", "transition", "split"]);
  const ev = (
    id: string,
    kind: StageEvent["kind"],
    start: number,
    end: number,
    source: StageEvent["source"] = "manual",
  ): StageEvent => ({ id, kind, start, end, source });
  const seconds = (b: ReturnType<typeof timeBudget>) =>
    Object.fromEntries(b.segments.map((s) => [s.cls, Number(s.seconds.toFixed(3))]));

  it("gives each gap's seconds to the regions in it first, reload before movement, the rest to the class", () => {
    const b = timeBudget(S, DIST, { events: [ev("r", "reload", 2.0, 3.0), ev("m", "movement", 2.5, 4.0)] });
    expect(seconds(b)).toEqual({ first_shot: 1.5, movement: 1.0, transition: 0.5, split: 0.6, reload: 1.0 });
    expect(b.segments.reduce((n, s) => n + s.seconds, 0)).toBeCloseTo(4.6, 9);
  });

  it("counts confirmed regions only", () => {
    const b = timeBudget(S, DIST, { events: [ev("r", "reload", 2.0, 3.0, "auto")] });
    expect(seconds(b)).toEqual({ first_shot: 1.5, transition: 2.5, split: 0.6 });
  });

  it("keeps the Draw the timer draw and splits it at a moved draw region", () => {
    const b = timeBudget(S, DIST, { events: [ev("d", "draw", 0.4, 1.5)] });
    const draw = b.segments.find((s) => s.cls === "first_shot")!;
    expect(draw.seconds).toBe(1.5);
    expect(draw.parts?.reaction).toBeCloseTo(0.4);
    expect(draw.parts?.presentation).toBeCloseTo(1.1);
  });

  it("does not compare a non-standard start's Draw with the match", () => {
    const slow = shots([4.0, 4.3], ["first_shot", "split"]);
    const standard = timeBudget(slow, DIST).segments[0];
    expect(standard.vsMatch).not.toBeNull();
    expect(standard.outliers).toHaveLength(1);
    const table = timeBudget(slow, DIST, { standardStart: false }).segments[0];
    expect(table.vsMatch).toBeNull();
    expect(table.outliers).toEqual([]);
  });

  it("gives a make-up its own part, and the sum stays the stage time", () => {
    const run = shots([1.5, 1.7, 2.3, 2.5], ["first_shot", "split", "split", "split"]);
    run[2].makeup = true;
    const b = timeBudget(run, DIST);
    const makeup = b.segments.find((s) => s.cls === "makeup")!;
    expect(makeup.seconds).toBeCloseTo(0.6);
    expect(makeup.vsMatch).toBeNull();
    expect(b.segments.find((s) => s.cls === "split")!.count).toBe(2);
    expect(b.segments.reduce((n, s) => n + s.seconds, 0)).toBeCloseTo(2.5);
  });
});
