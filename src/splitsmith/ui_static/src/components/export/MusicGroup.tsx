/**
 * Music -- your own song under a rendered match video (spec 2026-12-28).
 * The song is a file on this computer, so the group is the desktop's;
 * ``lib/useMusic`` holds the tracks and the match's choice. One shooter's
 * video lines it up on ``MusicStrip``; the grid has a start point, and
 * Listen there plays the song from it, not the mix.
 */
import { useEffect, useRef, useState } from "react";

import { useConfirm } from "@/components/useConfirm";
import { MusicStrip } from "@/components/export/MusicStrip";
import { SelectField } from "@/components/export/SelectField";
import { Button } from "@/components/ui/button";
import { Field, inputClass } from "@/components/ui/Field";
import { Segmented } from "@/components/ui/Segmented";
import { ApiError, scopeRequestPath, type MatchExportRequestPayload, type MusicTrack } from "@/lib/api";
import { formatDuration } from "@/lib/exportPlan";
import type { ExportSettings } from "@/lib/exportPresets";
import {
  VOLUME_MAX_DB,
  VOLUME_MIN_DB,
  chosenTrack,
  parseSongTime,
  songTime,
  trackOption,
  volumeLabel,
} from "@/lib/music";
import type { MusicState } from "@/lib/useMusic";
import { cn } from "@/lib/utils";

const NONE = "";

export interface MusicGroupProps {
  settings: ExportSettings;
  patch: (p: Partial<ExportSettings>) => void;
  music: MusicState;
  /** What to line the song up with: one shooter's video, by the body its
   *  export would send (null with no stage chosen). Absent for the grid. */
  strip?: { slug: string; body: MatchExportRequestPayload | null };
  busy: boolean;
}

export function MusicGroup({ settings, patch, music, strip, busy }: MusicGroupProps) {
  const confirm = useConfirm();
  const input = useRef<HTMLInputElement>(null);
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const track = chosenTrack(music.tracks, music.choice);

  async function add(file: File) {
    setAdding(true);
    setError(null);
    try {
      await music.add(file);
    } catch (e) {
      // The server's own words (what is wrong with the file), never the status.
      setError(e instanceof ApiError ? e.detail : "The track could not be added. Try again.");
    } finally {
      setAdding(false);
    }
  }

  async function remove(chosen: MusicTrack) {
    const answer = await confirm({
      title: `Remove "${chosen.label}"?`,
      body: "It is removed for every match. Videos already exported keep it.",
      confirmLabel: "Remove",
    });
    if (!answer.confirmed) return;
    setError(null);
    try {
      await music.remove(chosen.id);
    } catch (e) {
      setError(e instanceof ApiError ? e.detail : "The track could not be removed. Try again.");
    }
  }

  return (
    <>
      <Field
        label="Track"
        help="Use music you have the rights to. YouTube can mute or block a video that has other music."
        error={error ?? (music.failed ? "Your tracks could not be read. Reload the page." : null)}
      >
        <div className="flex flex-wrap items-center gap-2">
          <SelectField
            label="Track"
            value={track?.id ?? NONE}
            onChange={(id) => {
              setError(null);
              music.choose({ track: id === NONE ? null : id, startAt: 0 });
            }}
            disabled={busy || adding}
            options={[
              { value: NONE, label: "None" },
              ...music.tracks.map((t) => ({ value: t.id, label: trackOption(t) })),
            ]}
            className="min-w-0 max-w-full sm:max-w-72"
          />
          <input
            ref={input}
            type="file"
            accept="audio/*,.mp3,.m4a,.aac,.wav,.flac,.ogg,.opus,.aif,.aiff"
            className="hidden"
            aria-label="Music file"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) void add(file);
            }}
          />
          <Button size="sm" disabled={busy || adding} onClick={() => input.current?.click()}>
            {adding ? "Adding..." : "Add track"}
          </Button>
          {track ? (
            <Button variant="ghost" size="sm" disabled={busy || adding} onClick={() => void remove(track)}>
              Remove
            </Button>
          ) : null}
        </div>
      </Field>
      {track ? (
        <>
          {strip ? (
            <MusicStrip
              // Another shooter's stages have other beeps.
              key={`${strip.slug} ${track.id}`}
              slug={strip.slug}
              body={strip.body}
              track={track}
              choice={music.choice}
              onChoose={music.choose}
              busy={busy}
            />
          ) : (
            <StartField
              key={track.id}
              track={track}
              startAt={music.choice.startAt}
              onChange={(startAt) => music.choose({ track: track.id, startAt })}
              busy={busy}
            />
          )}
          <Field label="Volume">
            <div className="flex items-center gap-3 sm:pt-1.5">
              <input
                type="range"
                aria-label="Music volume"
                aria-valuetext={volumeLabel(settings.musicVolumeDb)}
                min={VOLUME_MIN_DB}
                max={VOLUME_MAX_DB}
                step={1}
                value={settings.musicVolumeDb}
                disabled={busy}
                onChange={(e) => patch({ musicVolumeDb: Number(e.target.value) })}
                className="w-48 accent-[var(--color-ink)]"
              />
              <span className="numeral w-14 text-right text-md text-ink-2">{volumeLabel(settings.musicVolumeDb)}</span>
            </div>
          </Field>
          <Field label="During stages" help="Drops from the beep to the last shot, then comes back.">
            <Segmented<ExportSettings["musicDuringStages"]>
              label="During stages"
              value={settings.musicDuringStages}
              onChange={(musicDuringStages) => patch({ musicDuringStages })}
              disabled={busy}
              options={[
                { value: "low", label: "Low" },
                { value: "silent", label: "Silent" },
              ]}
            />
          </Field>
        </>
      ) : null}
    </>
  );
}

function StartField({
  track,
  startAt,
  onChange,
  busy,
}: {
  track: MusicTrack;
  startAt: number;
  onChange: (seconds: number) => void;
  busy: boolean;
}) {
  const [text, setText] = useState(() => songTime(startAt));
  const [playing, setPlaying] = useState(false);
  const [unplayable, setUnplayable] = useState(false);
  const audio = useRef<HTMLAudioElement>(null);
  const typed = parseSongTime(text);
  const valid = typed !== null && typed < track.seconds;

  useEffect(() => {
    const el = audio.current;
    return () => el?.pause();
  }, []);

  function listen() {
    const el = audio.current;
    if (!el) return;
    if (playing) {
      el.pause();
      return;
    }
    setUnplayable(false);
    // Set before the song has loaded, this is where it starts once it has.
    el.currentTime = startAt;
    el.play().catch((e: unknown) => {
      // Stopped before it began to play: no fault of the song.
      if (!(e instanceof DOMException && e.name === "AbortError")) setUnplayable(true);
    });
  }

  return (
    <Field
      label="Start in song"
      htmlFor="music-start"
      error={
        !valid
          ? `Enter a time before ${formatDuration(track.seconds)}, like 0:12.`
          : unplayable
            ? "The song could not be played here."
            : null
      }
    >
      <div className="flex items-center gap-2">
        <input
          id="music-start"
          type="text"
          value={text}
          disabled={busy}
          aria-invalid={!valid}
          onChange={(e) => {
            setText(e.target.value);
            const next = parseSongTime(e.target.value);
            if (next !== null && next < track.seconds) onChange(next);
          }}
          // What the export uses is what the field says.
          onBlur={() => setText(songTime(startAt))}
          className={cn(inputClass, "w-20 font-mono text-sm")}
        />
        <Button size="sm" onClick={listen}>
          {playing ? "Stop" : "Listen"}
        </Button>
        <audio
          ref={audio}
          src={scopeRequestPath(`/api/music/${encodeURIComponent(track.id)}/audio`)}
          preload="metadata"
          onPlay={() => setPlaying(true)}
          onPause={() => setPlaying(false)}
          onEnded={() => setPlaying(false)}
          // A song can also fail once it is under way, after play() said yes.
          onError={() => {
            setPlaying(false);
            setUnplayable(true);
          }}
        />
      </div>
    </Field>
  );
}
