/**
 * An imported SSI results report on the create page: the order its
 * competitors are listed in, who is preselected, the search, and what is
 * sent to create-manual for the ones picked.
 */
import type { CreateMatchShooter, CreateMatchStageDraft, ReportCompetitor, ResultsReport } from "@/lib/api";

function same(a: string, b: string): boolean {
  return a.trim().toLowerCase() === b.trim().toLowerCase();
}

/** Competitor numbers carrying ``ownName`` (the saved scoreboard name). */
export function ownNumbers(report: ResultsReport, ownName: string | null): number[] {
  if (!ownName?.trim()) return [];
  return report.competitors.filter((c) => same(c.name, ownName)).map((c) => c.number);
}

/** The user's own rows first, then by division, then by name. */
export function orderCompetitors(report: ResultsReport, ownName: string | null): ReportCompetitor[] {
  const own = new Set(ownNumbers(report, ownName));
  return [...report.competitors].sort(
    (a, b) =>
      Number(own.has(b.number)) - Number(own.has(a.number)) ||
      a.division.localeCompare(b.division) ||
      a.name.localeCompare(b.name) ||
      a.number - b.number,
  );
}

export function filterCompetitors(list: readonly ReportCompetitor[], query: string): ReportCompetitor[] {
  const q = query.trim().toLowerCase();
  if (!q) return [...list];
  return list.filter((c) => c.name.toLowerCase().includes(q) || c.division.toLowerCase().includes(q));
}

export function stagesFromReport(report: ResultsReport): CreateMatchStageDraft[] {
  return report.stages.map((s) => ({
    stage_number: s.stage_number,
    stage_name: s.stage_name,
    expected_rounds: s.expected_rounds ?? null,
  }));
}

/** The picked competitors as create-manual takes them, in report order,
 *  with results only for stages the form still has. */
export function toShooters(
  report: ResultsReport,
  picked: ReadonlySet<number>,
  stageNumbers: readonly number[],
): CreateMatchShooter[] {
  const kept = new Set(stageNumbers);
  return report.competitors
    .filter((c) => picked.has(c.number))
    .map((c) => ({
      name: c.name,
      division: c.division,
      power_factor: c.power_factor,
      results: c.results
        // No time and no points is a stage not shot: nothing to enter.
        .filter((r) => kept.has(r.stage_number) && !(r.time_seconds == null && r.points === 0))
        .map((r) => ({
          stage_number: r.stage_number,
          time_seconds: r.time_seconds ?? null,
          stage_points: r.points,
          hit_factor: r.hit_factor,
          stage_pct: r.stage_pct,
        })),
    }));
}
