/**
 * Your own music on the rendered match video (spec 2026-12-28). Pure.
 *
 * The track and how it is lined up belong to the match and the shooter, and are
 * remembered here; how loud it is and what it does during the stages recur,
 * and live on ``ExportSettings`` with the presets.
 */
import type { MusicBedPayload, MusicTrack } from "./api";
import { formatDuration } from "./exportPlan";
import type { ExportSettings, KeyValueStorage } from "./exportPresets";

/** What of the video the song's moment is on: a stage's beep, or a time. */
export type LineUp = { to: "beep"; stage: number } | { to: "time"; videoAt: number };

export interface MusicChoice {
  /** The track's id; null is no music. */
  track: string | null;
  /** The moment in the song, in seconds. Past the song's end is a later time
   *  through it (``song_at`` in ``music.MusicAnchor``). */
  startAt: number;
  /** Absent: the moment is on the start of the video. */
  lineUp?: LineUp;
}

export const NO_MUSIC: MusicChoice = { track: null, startAt: 0 };
export const VOLUME_MIN_DB = -12;
export const VOLUME_MAX_DB = 6;

/** The grid is the match's own video, not one shooter's: no slug has a star. */
export const GRID_MUSIC = "*grid";

export function musicKey(matchId: string | undefined, slug: string): string {
  return `splitsmith.export.music.${matchId ?? "match"}.${slug}`;
}

export function loadMusicChoice(storage: KeyValueStorage, key: string): MusicChoice {
  try {
    const raw = JSON.parse(storage.getItem(key) ?? "null") as Partial<MusicChoice> | null;
    if (!raw || typeof raw.track !== "string") return NO_MUSIC;
    const start = typeof raw.startAt === "number" && Number.isFinite(raw.startAt) ? Math.max(0, raw.startAt) : 0;
    const lineUp = readLineUp(raw.lineUp);
    return { track: raw.track, startAt: start, ...(lineUp ? { lineUp } : {}) };
  } catch {
    return NO_MUSIC;
  }
}

function readLineUp(raw: Partial<{ to: string; stage: unknown; videoAt: unknown }> | undefined): LineUp | null {
  if (raw?.to === "beep" && Number.isInteger(raw.stage)) return { to: "beep", stage: raw.stage as number };
  if (raw?.to === "time" && typeof raw.videoAt === "number" && raw.videoAt >= 0) {
    return { to: "time", videoAt: raw.videoAt };
  }
  return null;
}

export function saveMusicChoice(storage: KeyValueStorage, key: string, choice: MusicChoice): void {
  try {
    storage.setItem(key, JSON.stringify(choice));
  } catch {
    // Private mode or blocked storage: the page works without it.
  }
}

/** "1:05", "1:05.25" or a plain "65" as seconds; null for anything else. */
export function parseSongTime(text: string): number | null {
  const found = /^(?:(\d{1,3}):)?(\d{1,5}(?:[.,]\d{1,2})?)$/.exec(text.trim());
  if (!found) return null;
  const seconds = Number(found[2].replace(",", "."));
  if (found[1] === undefined) return seconds;
  return seconds < 60 ? Number(found[1]) * 60 + seconds : null;
}

/** "1:05", or "1:05.25" when it is not a whole second. */
export function songTime(seconds: number): string {
  const hundredths = Math.round(Math.max(0, seconds) * 100);
  const whole = Math.floor(hundredths / 100);
  const rest = String(hundredths % 100).padStart(2, "0").replace(/0+$/, "");
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}${rest ? `.${rest}` : ""}`;
}

export function trackOption(track: MusicTrack): string {
  return `${track.label} (${formatDuration(track.seconds)})`;
}

/** The chosen track, or null: none chosen, or one deleted since. */
export function chosenTrack(tracks: readonly MusicTrack[], choice: MusicChoice): MusicTrack | null {
  return tracks.find((t) => t.id === choice.track) ?? null;
}

export function volumeLabel(db: number): string {
  return `${db > 0 ? "+" : ""}${db} dB`;
}

/** The request's ``music`` for a chosen track; undefined without one. */
export function musicBed(
  track: MusicTrack | null,
  choice: MusicChoice,
  settings: Pick<ExportSettings, "musicVolumeDb" | "musicDuringStages">,
): MusicBedPayload | undefined {
  if (!track) return undefined;
  const at = choice.lineUp;
  return {
    track: track.id,
    ...(at
      ? {
          start_at: 0,
          anchor: {
            song_at: choice.startAt,
            ...(at.to === "beep" ? { to: at.to, stage_number: at.stage } : { to: at.to, video_at: at.videoAt }),
          },
        }
      : { start_at: choice.startAt < track.seconds ? choice.startAt : 0 }),
    volume_db: settings.musicVolumeDb,
    during_stages: settings.musicDuringStages,
  };
}
