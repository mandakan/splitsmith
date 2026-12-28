import { describe, expect, it } from "vitest";

import type { ExportPlan } from "./api";
import { gainAt, markHere, momentAt, moveMusic, plannedSongAt, songAt, songBars } from "./musicStrip";

const item = (kind: string, start: number, end: number, more: object = {}) => ({
  kind,
  label: "",
  stage_number: null,
  start,
  end,
  beep: null,
  action_end: null,
  estimated: false,
  ...more,
});
const PLAN: ExportPlan = {
  seconds: 60,
  items: [
    item("intro", 0, 4),
    item("stage", 4, 30, { stage_number: 2, beep: 10, action_end: 25 }),
    item("stage", 30, 60, { stage_number: 5, beep: 36, action_end: 55 }),
  ],
  music: {
    start: 4,
    end: 60,
    song_start: 12,
    note: null,
    levels: [
      [4, 0],
      [5, 1],
      [9, 1],
      [10, 0.2],
      [59, 0.2],
      [60, 0],
    ],
  },
};
const START = { track: "s", startAt: 12 };
const BEEP = { track: "s", startAt: 48, lineUp: { to: "beep" as const, stage: 5 } };

describe("momentAt", () => {
  it("is after the intro, on the beep, or where it was put", () => {
    expect(momentAt(PLAN, START)).toBe(4);
    expect(momentAt(PLAN, BEEP)).toBe(36);
    expect(momentAt(PLAN, { ...START, lineUp: { to: "time", videoAt: 7 } })).toBe(7);
  });
  it("is the start for a beep that is not in the video", () => {
    expect(momentAt(PLAN, { ...START, lineUp: { to: "beep", stage: 9 } })).toBe(4);
  });
});

describe("moveMusic", () => {
  it("lands on a beep or the start within reach, and beside it out of reach", () => {
    expect(moveMusic(PLAN, START, 36.4, 0.5)).toEqual({ track: "s", startAt: 12, lineUp: { to: "beep", stage: 5 } });
    expect(moveMusic(PLAN, BEEP, 4.3, 0.5)).toEqual({ track: "s", startAt: 48 });
    expect(moveMusic(PLAN, BEEP, 36.4, 0.2)).toEqual({
      track: "s",
      startAt: 48,
      lineUp: { to: "time", videoAt: 36.4 },
    });
  });
  it("starts further into the song when pulled off the front, and stops at the end", () => {
    expect(moveMusic(PLAN, START, 1.5)).toEqual({ track: "s", startAt: 14.5 });
    expect(moveMusic(PLAN, START, 80).lineUp).toEqual({ to: "time", videoAt: 60 });
  });
});

describe("where the song is", () => {
  it("follows the choice, comes round, and is silent before it starts", () => {
    expect(songAt(PLAN, BEEP, 200, 36)).toBe(48);
    expect(songAt(PLAN, { ...BEEP, startAt: 2 }, 200, 30)).toBeNull();
    expect(songAt(PLAN, BEEP, 50, 40)).toBe(2);
    expect(songAt(PLAN, START, 200, 2)).toBeNull();
  });
  it("is the server's once it has answered", () => {
    expect(plannedSongAt(PLAN.music!, 200, 4)).toBe(12);
    expect(plannedSongAt(PLAN.music!, 20, 14)).toBe(2);
    expect(plannedSongAt(PLAN.music!, 200, 3.9)).toBeNull();
  });
});

describe("markHere", () => {
  it("moves the marker and leaves the music where it is", () => {
    const marked = markHere(PLAN, BEEP, 20.1234)!;
    expect(marked.startAt).toBe(32.12);
    expect(songAt(PLAN, marked, 200, 36)).toBeCloseTo(48, 9);
  });
  it("leaves it there after the song has come round, and has nothing to mark in silence", () => {
    const marked = markHere(PLAN, START, 54)!;
    expect(marked.startAt).toBe(62);
    expect(songAt(PLAN, marked, 40, 4)).toBeCloseTo(12, 9);
    expect(markHere(PLAN, { ...BEEP, startAt: 2 }, 20)).toBeNull();
  });
});

describe("levels", () => {
  it("runs straight between the points and is silent outside them", () => {
    const at = (t: number) => gainAt(PLAN.music!.levels, t);
    expect([at(3), at(4.5), at(7), at(9.5), at(40), at(61)].map((g) => +g.toFixed(3))).toEqual([0, 0.5, 1, 0.6, 0.2, 0]);
  });
  it("draws the song at the level it plays", () => {
    const bars = songBars([0.5, 1], 200, PLAN.music!, 60, (t) => (t < 30 ? 10 : 150), 60);
    expect(bars[2]).toBe(0);
    expect(bars[7]).toBeCloseTo(0.5);
    expect(bars[20]).toBeCloseTo(0.1);
    expect(bars[40]).toBeCloseTo(0.2);
  });
});
