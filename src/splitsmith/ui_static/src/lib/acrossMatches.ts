/**
 * Time across matches: where one shooter's seconds go over every stage they
 * have checked. The server measures (``across_matches.py``); this gives the
 * page its words, order and links. Pure.
 */
import type { ShooterTime } from "@/lib/api";
import { matchHref } from "@/lib/matchHref";
import { stageLinkSearch } from "@/lib/stageLink";
import { BUDGET_LABEL, BUDGET_TICK } from "@/lib/timeBudget";

export type ClassTime = ShooterTime["classes"][number];
export type SlowInterval = ClassTime["slowest"][number];
export type MatchTime = ShooterTime["matches"][number];

export const classLabel = (c: Pick<ClassTime, "interval_class">) => BUDGET_LABEL[c.interval_class];
export const classTick = (c: Pick<ClassTime, "interval_class">) => BUDGET_TICK[c.interval_class];

const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;

/** "Anna · 23 checked stages in 5 matches", or null before there is any. */
export function timeSummary(time: ShooterTime): string | null {
  if (time.stage_count === 0) return time.name ?? null;
  const count = `${plural(time.stage_count, "checked stage", "checked stages")} in ${plural(time.matches.length, "match", "matches")}`;
  return time.name ? `${time.name} · ${count}` : count;
}

/** A split or a level: hundredths. */
export const level = (s: number | null) => (s == null ? "-" : s.toFixed(2));

/** A sum of seconds: tenths. */
export const total = (s: number) => s.toFixed(1);

/** Where a slow interval opens, or null for a match no link can name. */
export function slowHref(row: SlowInterval): string | null {
  if (!row.match_id) return null;
  return (
    matchHref(row.match_id, "breakdown", row.slug, String(row.stage_number)) +
    stageLinkSearch({ t: row.at_s, shot: row.shot_number })
  );
}

/** Newest first: the server sends the oldest first. */
export const newestFirst = (matches: readonly MatchTime[]) => [...matches].reverse();

/** Why there is nothing to show, or null when there is. */
export function emptyReason(time: ShooterTime): "who" | "stages" | "few" | null {
  if (time.shooter_id == null) return "who";
  if (time.stage_count === 0) return "stages";
  return time.classes.length === 0 ? "few" : null;
}
