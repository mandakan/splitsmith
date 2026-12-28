/**
 * Lining the song up with the video (spec 2026-12-28, B3). Pure.
 *
 * A choice puts one moment of the song (``startAt``) on one moment of the
 * video (``momentAt``). Where the song is at any other time follows from the
 * two; how loud it is there is the plan's, from the server.
 */
import type { ExportPlan, PlanMusic } from "./api";
import type { MusicChoice } from "./music";

export const SNAP_PX = 8;

const hundredth = (seconds: number) => Math.round(seconds * 100) / 100;

/** Where the music's part of the video begins: after an intro clip. */
export function musicStart(plan: ExportPlan): number {
  return plan.items.reduce((at, i) => (i.kind === "intro" ? Math.max(at, i.end) : at), 0);
}

/** Where in the video the choice's moment is. A beep that is not in the
 *  video is the start, as it is for the export. */
export function momentAt(plan: ExportPlan, choice: MusicChoice): number {
  const at = choice.lineUp;
  if (at?.to === "time") return at.videoAt;
  const beep = at ? plan.items.find((i) => i.stage_number === at.stage)?.beep : null;
  return beep ?? musicStart(plan);
}

/** The choice with its moment moved to ``to`` in the video, and the music
 *  with it. Within ``snap`` seconds of a beep or the start it lands there.
 *  Pulled off the front, the video starts further into the song instead. */
export function moveMusic(plan: ExportPlan, choice: MusicChoice, to: number, snap = 0): MusicChoice {
  const { track, startAt } = choice;
  const start = musicStart(plan);
  const spots: { t: number; choice: MusicChoice }[] = [
    { t: start, choice: { track, startAt } },
    ...plan.items.flatMap((i) =>
      i.beep != null && i.stage_number != null
        ? [{ t: i.beep, choice: { track, startAt, lineUp: { to: "beep" as const, stage: i.stage_number } } }]
        : [],
    ),
  ];
  const near = spots.reduce((a, b) => (Math.abs(b.t - to) < Math.abs(a.t - to) ? b : a));
  if (Math.abs(near.t - to) <= Math.max(snap, 0.005)) return near.choice;
  if (to < start) return { track, startAt: hundredth(startAt + start - to) };
  return { track, startAt, lineUp: { to: "time", videoAt: hundredth(Math.min(to, plan.seconds)) } };
}

/** Seconds into the song at ``t`` of the video, or null where it is silent.
 *  From the choice, so it follows a drag before the server has answered. */
export function songAt(plan: ExportPlan, choice: MusicChoice, songSeconds: number, t: number): number | null {
  const raw = choice.startAt + t - momentAt(plan, choice);
  if (raw < 0 || t < musicStart(plan) || (plan.music && t >= plan.music.end)) return null;
  return raw % songSeconds;
}

/** The same as the plan has it, which is what is exported and played. */
export function plannedSongAt(music: PlanMusic, songSeconds: number, t: number): number | null {
  if (t < music.start || t >= music.end) return null;
  return (music.song_start + t - music.start) % songSeconds;
}

/** The choice whose moment is what is heard at ``t``; the music stays where
 *  it is. Null where the song is silent. */
export function markHere(plan: ExportPlan, choice: MusicChoice, t: number): MusicChoice | null {
  const raw = choice.startAt + t - momentAt(plan, choice);
  if (raw < 0 || t < musicStart(plan)) return null;
  const startAt = hundredth(raw);
  return { track: choice.track, startAt, lineUp: { to: "time", videoAt: t + startAt - raw } };
}

/** The gain at ``t`` on the plan's points; nothing plays outside them. */
export function gainAt(points: readonly (readonly [number, number])[], t: number): number {
  if (points.length === 0 || t < points[0][0] || t > points[points.length - 1][0]) return 0;
  let lo = 0;
  let hi = points.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (points[mid][0] <= t) lo = mid;
    else hi = mid;
  }
  const [t0, g0] = points[lo];
  const [t1, g1] = points[hi];
  return t1 <= t0 ? g1 : g0 + ((g1 - g0) * (t - t0)) / (t1 - t0);
}

/** The song's waveform over the video, at the level it plays: ``at`` says
 *  where in the song each moment is. The loudest stretch fills the row. */
export function songBars(
  peaks: readonly number[],
  songSeconds: number,
  music: PlanMusic,
  seconds: number,
  at: (t: number) => number | null,
  bins: number,
): number[] {
  const loudest = Math.max(...music.levels.map(([, g]) => g), 1e-9);
  return Array.from({ length: bins }, (_, i) => {
    const t = ((i + 0.5) / bins) * seconds;
    const s = at(t);
    if (s === null) return 0;
    const peak = peaks[Math.min(peaks.length - 1, Math.floor((s / songSeconds) * peaks.length))] ?? 0;
    return (peak * gainAt(music.levels, t)) / loudest;
  });
}
