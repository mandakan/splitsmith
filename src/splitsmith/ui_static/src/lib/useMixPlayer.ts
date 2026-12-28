/** ``MixPlayer`` for a component: its state, and stopped when it leaves. */
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";

import { api, scopeRequestPath, type ExportPlan, type MusicTrack } from "./api";
import { MixPlayer, type Mix } from "./mixPlayer";

/** Where each stage's beep is in its own audio; null when it has none. */
function useStageBeeps(slug: string, stages: readonly number[]): ReadonlyMap<number, number | null> {
  const [beeps, setBeeps] = useState<ReadonlyMap<number, number | null>>(new Map());
  const asked = useRef(new Set<number>());
  const key = stages.join(",");
  useEffect(() => {
    for (const n of key ? key.split(",").map(Number) : []) {
      if (asked.current.has(n)) continue;
      asked.current.add(n);
      const keep = (beep: number | null) => setBeeps((m) => new Map(m).set(n, beep));
      api.getStagePeaks(slug, n).then(
        (r) => keep(r.beep_time),
        () => keep(null),
      );
    }
  }, [slug, key]);
  return beeps;
}

export interface MixState {
  playing: boolean;
  failed: boolean;
  time: number;
  toggle: () => void;
  seek: (t: number) => void;
  /** Stages whose own sound could not be loaded. */
  silent: number[];
}

export function useMixPlayer(slug: string, plan: ExportPlan | null, track: MusicTrack): MixState {
  const [, changed] = useReducer((n: number) => n + 1, 0);
  const held = useRef<MixPlayer | null>(null);
  const player = useCallback(() => (held.current ??= new MixPlayer(changed)), []);
  useEffect(
    () => () => {
      held.current?.dispose();
      held.current = null;
    },
    [],
  );

  const numbers = plan?.items.flatMap((i) => (i.stage_number != null ? [i.stage_number] : [])) ?? [];
  const beeps = useStageBeeps(slug, numbers);
  const mix = useMemo<Mix | null>(() => {
    if (!plan) return null;
    const m = plan.music;
    return {
      seconds: plan.seconds,
      song: m
        ? {
            part: (start, seconds) =>
              scopeRequestPath(`/api/music/${encodeURIComponent(track.id)}/part?start=${start}&seconds=${seconds}`),
            seconds: track.seconds,
            start: m.start,
            end: m.end,
            songStart: m.song_start,
            levels: m.levels as [number, number][],
          }
        : null,
      stages: plan.items.flatMap((i) => {
        const beep = i.stage_number != null ? beeps.get(i.stage_number) : null;
        if (i.stage_number == null || i.beep == null || beep == null) return [];
        return [{ start: i.start, end: i.end, url: api.stageAudioUrl(slug, i.stage_number), zero: i.beep - beep }];
      }),
    };
  }, [plan, beeps, slug, track]);
  useEffect(() => {
    if (mix) player().setMix(mix);
    // No timeline to show, and with it no Pause.
    else held.current?.pause();
  }, [mix, player]);

  return {
    playing: held.current?.playing ?? false,
    failed: held.current?.failed ?? false,
    time: held.current?.time ?? 0,
    toggle: () => {
      const p = player();
      if (p.playing) p.pause();
      else void p.play();
    },
    seek: (t) => player().seek(t),
    silent: numbers.filter((n) => beeps.get(n) === null),
  };
}
