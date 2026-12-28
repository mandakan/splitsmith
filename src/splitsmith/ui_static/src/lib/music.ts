/**
 * Your own music on the rendered match video (spec 2026-12-28). Pure.
 *
 * The track and where it starts belong to the match and the shooter, and are
 * remembered here; how loud it is and what it does during the stages recur,
 * and live on ``ExportSettings`` with the presets.
 */
import type { MusicBedPayload, MusicTrack } from "./api";
import { formatDuration } from "./exportPlan";
import type { ExportSettings, KeyValueStorage } from "./exportPresets";

export interface MusicChoice {
  /** The track's id; null is no music. */
  track: string | null;
  /** Seconds into the song where the video starts. */
  startAt: number;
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
    return { track: raw.track, startAt: start };
  } catch {
    return NO_MUSIC;
  }
}

export function saveMusicChoice(storage: KeyValueStorage, key: string, choice: MusicChoice): void {
  try {
    storage.setItem(key, JSON.stringify(choice));
  } catch {
    // Private mode or blocked storage: the page works without it.
  }
}

/** "1:05" or a plain "65" as seconds; null for anything else. */
export function parseSongTime(text: string): number | null {
  const found = /^(?:(\d{1,3}):([0-5]?\d)|(\d{1,5}))$/.exec(text.trim());
  if (!found) return null;
  return found[3] !== undefined ? Number(found[3]) : Number(found[1]) * 60 + Number(found[2]);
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
  return {
    track: track.id,
    start_at: choice.startAt < track.seconds ? choice.startAt : 0,
    volume_db: settings.musicVolumeDb,
    during_stages: settings.musicDuringStages,
  };
}
