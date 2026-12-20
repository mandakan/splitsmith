import { describe, expect, it } from "vitest";

import type { ResultsReport } from "@/lib/api";
import { filterCompetitors, orderCompetitors, ownNumbers, stagesFromReport, toShooters } from "@/lib/resultsImport";

const result = (n: number, time: number | null) => ({
  stage_number: n,
  time_seconds: time,
  points: 50,
  hit_factor: 5,
  stage_pct: 90,
});

export const REPORT: ResultsReport = {
  match_name: "Winter Cup 2026",
  match_date: "2026-03-01",
  stages: [
    { stage_number: 1, stage_name: "The Long One", max_points: 60, expected_rounds: 12 },
    { stage_number: 2, stage_name: "Odd One", max_points: 32, expected_rounds: null },
  ],
  competitors: [
    { number: 12, name: "Alex Lind", division: "Open Major", power_factor: "major", category: "S", results: [result(1, 14.42)] },
    { number: 7, name: "Kim Berg", division: "Open Minor", power_factor: "minor", category: null, results: [result(1, 10.7), result(2, null)] },
    { number: 22, name: "Kim Berg", division: "Optics", power_factor: "minor", category: null, results: [result(2, 8.5)] },
    { number: 3, name: "Robin Ek", division: "Classic Minor", power_factor: "minor", category: null, results: [] },
  ],
};

describe("results import", () => {
  it("lists the user's own rows first, then division and name", () => {
    expect(orderCompetitors(REPORT, "robin ek").map((c) => c.number)).toEqual([3, 12, 7, 22]);
    expect(orderCompetitors(REPORT, null).map((c) => c.number)).toEqual([3, 12, 7, 22]);
    expect(orderCompetitors(REPORT, "Alex Lind").map((c) => c.number)).toEqual([12, 3, 7, 22]);
  });

  it("finds every row with the user's name", () => {
    expect(ownNumbers(REPORT, " kim berg ")).toEqual([7, 22]);
    expect(ownNumbers(REPORT, "")).toEqual([]);
  });

  it("searches name and division", () => {
    expect(filterCompetitors(REPORT.competitors, "optics").map((c) => c.number)).toEqual([22]);
    expect(filterCompetitors(REPORT.competitors, "kim").map((c) => c.number)).toEqual([7, 22]);
  });

  it("turns the report's stages into form rows", () => {
    expect(stagesFromReport(REPORT)).toEqual([
      { stage_number: 1, stage_name: "The Long One", expected_rounds: 12 },
      { stage_number: 2, stage_name: "Odd One", expected_rounds: null },
    ]);
  });

  it("sends both competitors of the same name, with results and power factor", () => {
    const out = toShooters(REPORT, new Set([7, 22]), [1, 2]);
    expect(out.map((s) => [s.name, s.division, s.power_factor])).toEqual([
      ["Kim Berg", "Open Minor", "minor"],
      ["Kim Berg", "Optics", "minor"],
    ]);
    expect(out[0].results).toEqual([
      { stage_number: 1, time_seconds: 10.7, stage_points: 50, hit_factor: 5, stage_pct: 90 },
      { stage_number: 2, time_seconds: null, stage_points: 50, hit_factor: 5, stage_pct: 90 },
    ]);
  });

  it("sends nothing for a stage not shot (no time, no points)", () => {
    const report: ResultsReport = {
      ...REPORT,
      competitors: [
        {
          ...REPORT.competitors[1],
          results: [result(1, 10.7), { stage_number: 2, time_seconds: null, points: 0, hit_factor: 0, stage_pct: 0 }],
        },
      ],
    };
    expect(toShooters(report, new Set([7]), [1, 2])[0].results?.map((r) => r.stage_number)).toEqual([1]);
  });

  it("drops results for a stage the form no longer has", () => {
    expect(toShooters(REPORT, new Set([7]), [1])[0].results?.map((r) => r.stage_number)).toEqual([1]);
  });
});
