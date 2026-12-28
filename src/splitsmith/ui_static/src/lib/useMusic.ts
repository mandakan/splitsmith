/**
 * The Export page's music: the tracks kept on this computer and the match's
 * own choice, remembered per match and shooter (``lib/music``). ``enabled``
 * is false where there is no Music group (hosted), and nothing is fetched.
 */
import { useCallback, useEffect, useState } from "react";

import { api, type MusicTrack } from "./api";
import { loadMusicChoice, musicKey, saveMusicChoice, type MusicChoice } from "./music";

export interface MusicState {
  tracks: MusicTrack[];
  loaded: boolean;
  /** The list could not be read. */
  failed: boolean;
  choice: MusicChoice;
  choose: (next: MusicChoice) => void;
  /** Keep a file and choose it. Rejects with the server's reason. */
  add: (file: File) => Promise<void>;
  remove: (id: string) => Promise<void>;
}

export function useMusic(matchId: string | undefined, slug: string, enabled: boolean): MusicState {
  const [tracks, setTracks] = useState<MusicTrack[]>([]);
  const [status, setStatus] = useState<"loading" | "loaded" | "failed">("loading");

  const key = musicKey(matchId, slug);
  const [held, setHeld] = useState(() => ({ key, choice: loadMusicChoice(window.localStorage, key) }));
  // Another shooter's page is the same component: read that shooter's choice.
  const current = held.key === key ? held : { key, choice: loadMusicChoice(window.localStorage, key) };
  if (current !== held) setHeld(current);

  const choose = useCallback(
    (choice: MusicChoice) => {
      saveMusicChoice(window.localStorage, key, choice);
      setHeld({ key, choice });
    },
    [key],
  );

  useEffect(() => {
    if (!enabled) return;
    let cancelled = false;
    api
      .listMusic()
      .then((r) => {
        if (cancelled) return;
        setTracks(r.tracks);
        setStatus("loaded");
      })
      .catch(() => {
        if (!cancelled) setStatus("failed");
      });
    return () => {
      cancelled = true;
    };
  }, [enabled]);

  const add = useCallback(
    async (file: File) => {
      const added = await api.uploadMusic(file);
      // The same song twice is the same track.
      setTracks((list) => [...list.filter((t) => t.id !== added.id), added]);
      choose({ track: added.id, startAt: 0 });
    },
    [choose],
  );

  const remove = useCallback(
    async (id: string) => {
      await api.deleteMusic(id);
      setTracks((list) => list.filter((t) => t.id !== id));
      choose({ track: null, startAt: 0 });
    },
    [choose],
  );

  return {
    tracks,
    loaded: status === "loaded",
    failed: status === "failed",
    choice: current.choice,
    choose,
    add,
    remove,
  };
}
