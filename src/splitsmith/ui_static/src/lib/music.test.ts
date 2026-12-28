import { describe, expect, it } from "vitest";

import { NO_MUSIC, chosenTrack, loadMusicChoice, musicBed, musicKey, parseSongTime, saveMusicChoice, songTime } from "@/lib/music";

const TRACK = { id: "night-drive-0123456789ab", label: "Night drive", seconds: 192, lufs: -9 };
const LEVELS = { musicVolumeDb: -3, musicDuringStages: "silent" as const };

function storage(entries: Record<string, string> = {}) {
  const map = new Map(Object.entries(entries));
  return { getItem: (k: string) => map.get(k) ?? null, setItem: (k: string, v: string) => void map.set(k, v) };
}

describe("music", () => {
  it("reads m:ss and plain seconds, and nothing else", () => {
    expect(["0:12", "1:05", " 65 ", "12:5", "0"].map(parseSongTime)).toEqual([12, 65, 65, 725, 0]);
    expect(["", "1:", "1:60", "-3", "1.555", "abc", "1:00:00"].map(parseSongTime)).toEqual(Array(7).fill(null));
  });

  it("reads and writes parts of a second", () => {
    expect(["1:05.25", "0:48,5", "1.5"].map(parseSongTime)).toEqual([65.25, 48.5, 1.5]);
    expect([65, 65.25, 48.5, 59.999, 0].map(songTime)).toEqual(["1:05", "1:05.25", "0:48.5", "1:00", "0:00"]);
  });

  it("remembers what the song is lined up with, and drops what it cannot read", () => {
    const s = storage();
    for (const lineUp of [{ to: "beep", stage: 3 }, { to: "time", videoAt: 4.5 }] as const) {
      saveMusicChoice(s, "k", { track: TRACK.id, startAt: 48, lineUp });
      expect(loadMusicChoice(s, "k")).toEqual({ track: TRACK.id, startAt: 48, lineUp });
    }
    s.setItem("k", '{"track":"a","startAt":4,"lineUp":{"to":"beep"}}');
    expect(loadMusicChoice(s, "k")).toEqual({ track: "a", startAt: 4 });
  });

  it("asks for the moment by what it is lined up with", () => {
    const bed = (lineUp: { to: "beep"; stage: number } | { to: "time"; videoAt: number }) =>
      musicBed(TRACK, { track: TRACK.id, startAt: 48.5, lineUp }, LEVELS)?.anchor;
    expect(bed({ to: "beep", stage: 3 })).toEqual({ song_at: 48.5, to: "beep", stage_number: 3 });
    expect(bed({ to: "time", videoAt: 7 })).toEqual({ song_at: 48.5, to: "time", video_at: 7 });
  });

  it("keeps the place in the song after it has come round", () => {
    expect(musicBed(TRACK, { track: TRACK.id, startAt: 212 }, LEVELS)?.start_at).toBe(20);
  });

  it("remembers a choice for its own match and shooter, and survives a broken entry", () => {
    const s = storage();
    saveMusicChoice(s, musicKey("m1", "anna"), { track: TRACK.id, startAt: 12 });
    expect(loadMusicChoice(s, musicKey("m1", "anna"))).toEqual({ track: TRACK.id, startAt: 12 });
    expect(loadMusicChoice(s, musicKey("m1", "erik"))).toEqual(NO_MUSIC);
    expect(loadMusicChoice(s, musicKey("m2", "anna"))).toEqual(NO_MUSIC);
    expect(loadMusicChoice(storage({ k: "{" }), "k")).toEqual(NO_MUSIC);
    expect(loadMusicChoice(storage({ k: '{"track":"a","startAt":null}' }), "k")).toEqual({ track: "a", startAt: 0 });
  });

  it("asks for a track that is still here, and none for one deleted since", () => {
    const choice = { track: TRACK.id, startAt: 12 };
    expect(musicBed(chosenTrack([TRACK], choice), choice, LEVELS)).toEqual({
      track: TRACK.id,
      start_at: 12,
      volume_db: -3,
      during_stages: "silent",
    });
    expect(musicBed(chosenTrack([], choice), choice, LEVELS)).toBeUndefined();
  });
});
