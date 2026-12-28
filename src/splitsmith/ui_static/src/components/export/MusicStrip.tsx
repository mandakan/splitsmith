/**
 * The song against the video, before anything is rendered (spec 2026-12-28,
 * B3 and B4): the cards and stages on one row, the song as loud as it will be
 * on the next, one marker holding a moment of the song to a moment of the
 * video. Dragging the song moves it; Play plays both. The fields under it do
 * the same by typing. Maths in ``lib/musicStrip``, sound in ``lib/mixPlayer``.
 */
import { Pause, Play } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";

import { SelectField } from "@/components/export/SelectField";
import { Timeline, type TimelineTrack } from "@/components/timeline/Timeline";
import { WaveformTrack } from "@/components/timeline/WaveformTrack";
import type { TimelineGeom } from "@/components/timeline/types";
import { Button } from "@/components/ui/button";
import { Field, inputClass } from "@/components/ui/Field";
import { api, type ExportPlan, type MatchExportRequestPayload, type MusicPeaks, type MusicTrack } from "@/lib/api";
import { formatDuration } from "@/lib/exportPlan";
import { parseSongTime, songTime, type MusicChoice } from "@/lib/music";
import { SNAP_PX, markHere, momentAt, moveMusic, plannedSongAt, songAt, songBars } from "@/lib/musicStrip";
import type { Zoom } from "@/lib/timelineView";
import { useExportPlan } from "@/lib/useExportPlan";
import { useMixPlayer } from "@/lib/useMixPlayer";
import { cn } from "@/lib/utils";

const VIDEO_H = 34;
const SONG_H = 60;
const BINS = 8192;

export interface MusicStripProps {
  slug: string;
  track: MusicTrack;
  choice: MusicChoice;
  onChoose: (next: MusicChoice) => void;
  /** The export's own body; null with no stage to export. */
  body: MatchExportRequestPayload | null;
  busy: boolean;
}

export function MusicStrip({ body, ...rest }: MusicStripProps) {
  if (!body) {
    return (
      <Field label="Line up">
        <p className="text-md text-muted sm:pt-1.5">Choose a stage to line up the music.</p>
      </Field>
    );
  }
  return <Strip body={body} {...rest} />;
}

function Strip({ slug, track, choice, onChoose, body, busy }: MusicStripProps & { body: MatchExportRequestPayload }) {
  const { plan, fresh, failed } = useExportPlan(slug, body);
  const [peaks, setPeaks] = useState<MusicPeaks | null>(null);
  const [zoom, setZoom] = useState<Zoom>(null);
  const [drag, setDrag] = useState<MusicChoice | null>(null);
  const player = useMixPlayer(slug, plan, track);
  const shown = drag ?? choice;

  useEffect(() => {
    let gone = false;
    api.musicPeaks(track.id, BINS).then(
      (r) => {
        if (!gone) setPeaks(r);
      },
      // The strip works without the picture of the song.
      () => undefined,
    );
    return () => {
      gone = true;
    };
  }, [track.id]);

  const settled = fresh && !drag;
  const bars = useMemo(() => {
    if (!plan?.music || !peaks) return null;
    const music = plan.music;
    const at = settled
      ? (t: number) => plannedSongAt(music, track.seconds, t)
      : (t: number) => songAt(plan, shown, track.seconds, t);
    return songBars(peaks.peaks, track.seconds, music, plan.seconds, at, BINS);
  }, [plan, peaks, settled, shown, track.seconds]);

  if (!plan) {
    return (
      <Field label="Line up" error={failed ? "The timeline could not be loaded. Reload the page." : null}>
        {failed ? null : <p className="text-md text-muted sm:pt-1.5">Loading the timeline...</p>}
      </Field>
    );
  }

  const moment = momentAt(plan, shown);
  const marked = markHere(plan, choice, player.time);
  const tracks: TimelineTrack[] = [
    {
      id: "video",
      rows: [{ label: "Video", height: VIDEO_H }],
      seekable: true,
      render: () => <VideoRow plan={plan} />,
    },
    {
      id: "song",
      rows: [{ label: "Song", height: SONG_H }],
      render: (geom) => (
        <SongRow
          plan={plan}
          choice={choice}
          shown={shown}
          songSeconds={track.seconds}
          moment={moment}
          bars={bars}
          geom={geom}
          busy={busy}
          onDrag={setDrag}
          onChoose={onChoose}
        />
      ),
    },
  ];

  return (
    <>
      <div className="border-b border-rule px-3.5 py-3">
        <Timeline
          title={null}
          dense
          duration={plan.seconds}
          currentTime={player.time}
          playing={player.playing}
          onSeek={player.seek}
          tickLabel={songTime}
          tracks={tracks}
          zoom={zoom}
          onZoomChange={setZoom}
          toolbar={
            <>
              <Button size="sm" aria-label={player.playing ? "Pause" : "Play"} onClick={player.toggle}>
                {player.playing ? <Pause className="size-3.5" aria-hidden /> : <Play className="size-3.5" aria-hidden />}
              </Button>
              <span className="numeral whitespace-nowrap text-sm text-ink-2">
                {`${clock(player.time)} / ${formatDuration(plan.seconds)}`}
              </span>
            </>
          }
        />
        <Notes plan={plan} settled={settled} failed={player.failed} silent={player.silent} />
      </div>
      <LineUpField
        plan={plan}
        choice={shown}
        moment={moment}
        track={track}
        marked={marked}
        busy={busy}
        onChoose={onChoose}
      />
    </>
  );
}

/** The playhead's time, always with a tenth so it does not jump about. */
function clock(t: number): string {
  const tenths = Math.floor(t * 10);
  return `${formatDuration(Math.floor(tenths / 10))}.${tenths % 10}`;
}

function Notes({
  plan,
  settled,
  failed,
  silent,
}: {
  plan: ExportPlan;
  settled: boolean;
  failed: boolean;
  silent: readonly number[];
}) {
  const lines = [
    settled ? plan.music?.note : null,
    plan.items.some((i) => i.estimated) ? "Dashed stages are not cut yet. Their length can change a little." : null,
    silent.length > 0 ? `No sound here for ${silent.map((n) => `Stage ${n}`).join(", ")}. The export has it.` : null,
  ].filter((l): l is string => !!l);
  return (
    <>
      {lines.map((line) => (
        <p key={line} className="mt-1.5 text-sm text-muted">
          {line}
        </p>
      ))}
      {failed ? (
        <p role="alert" className="mt-1.5 text-sm text-destructive">
          The sound could not be played here.
        </p>
      ) : null}
    </>
  );
}

const pct = (t: number, plan: ExportPlan) => `${(t / plan.seconds) * 100}%`;

function VideoRow({ plan }: { plan: ExportPlan }) {
  return (
    <div className="absolute inset-0">
      {plan.items
        .filter((i) => i.kind !== "transition")
        .map((i) => {
          const stage = i.stage_number != null;
          return (
            <div
              key={`${i.kind}-${i.start}`}
              title={stage ? `Stage ${i.stage_number}${i.label ? `, ${i.label}` : ""}` : undefined}
              className={cn(
                "absolute inset-y-1 overflow-hidden rounded-[4px] border",
                stage ? "border-rule-strong bg-surface-3" : "border-rule bg-surface",
                i.estimated && "border-dashed",
              )}
              style={{ left: pct(i.start, plan), width: pct(i.end - i.start, plan) }}
            >
              {i.beep != null ? (
                <div
                  data-testid="strip-action"
                  className="absolute inset-y-0 bg-beep/10"
                  style={{
                    left: `${((i.beep - i.start) / (i.end - i.start)) * 100}%`,
                    width: `${(((i.action_end ?? i.end) - i.beep) / (i.end - i.start)) * 100}%`,
                  }}
                />
              ) : null}
              {stage ? (
                <span className="relative block truncate px-1.5 py-1 text-xs text-ink-2">{`Stage ${i.stage_number}`}</span>
              ) : null}
            </div>
          );
        })}
      <Beeps plan={plan} />
    </div>
  );
}

function Beeps({ plan }: { plan: ExportPlan }) {
  return plan.items.map((i) =>
    i.beep != null ? (
      <div
        key={i.start}
        data-testid="strip-beep"
        className="pointer-events-none absolute inset-y-0 border-l border-dashed border-beep"
        style={{ left: pct(i.beep, plan) }}
      />
    ) : null,
  );
}

function SongRow({
  plan,
  choice,
  shown,
  songSeconds,
  moment,
  bars,
  geom,
  busy,
  onDrag,
  onChoose,
}: {
  plan: ExportPlan;
  choice: MusicChoice;
  /** The choice as drawn: the one being dragged to, or ``choice``. */
  shown: MusicChoice;
  songSeconds: number;
  moment: number;
  bars: number[] | null;
  geom: TimelineGeom;
  busy: boolean;
  onDrag: (next: MusicChoice | null) => void;
  onChoose: (next: MusicChoice) => void;
}) {
  const from = useRef<{ pointer: number; x: number; moment: number; next: MusicChoice | null } | null>(null);
  const where = `${songTime(shown.startAt % songSeconds)} of the song at ${momentName(plan, shown)}`;

  return (
    <div
      role="slider"
      tabIndex={busy ? -1 : 0}
      aria-label="Song"
      aria-disabled={busy}
      aria-valuemin={0}
      aria-valuemax={plan.seconds}
      aria-valuenow={moment}
      aria-valuetext={where}
      className={cn(
        "absolute inset-0 touch-none outline-none focus-visible:ring-1 focus-visible:ring-inset focus-visible:ring-led",
        busy ? "opacity-60" : "cursor-grab active:cursor-grabbing",
      )}
      onKeyDown={(e) => {
        const step = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 }[e.key];
        if (busy || step === undefined || e.metaKey || e.ctrlKey || e.altKey) return;
        e.preventDefault();
        onChoose(moveMusic(plan, choice, moment + step * (e.shiftKey ? 1 : 0.1)));
      }}
      onPointerDown={(e) => {
        if (busy || e.button !== 0 || from.current) return;
        e.currentTarget.setPointerCapture?.(e.pointerId);
        from.current = { pointer: e.pointerId, x: e.clientX, moment, next: null };
      }}
      onPointerMove={(e) => {
        const f = from.current;
        if (!f || f.pointer !== e.pointerId || geom.pxPerSec <= 0) return;
        const dx = e.clientX - f.x;
        // A press that hardly moves is no drag.
        if (!f.next && Math.abs(dx) < 3) return;
        f.next = moveMusic(plan, choice, f.moment + dx / geom.pxPerSec, SNAP_PX / geom.pxPerSec);
        onDrag(f.next);
      }}
      onPointerUp={(e) => {
        const f = from.current;
        if (!f || f.pointer !== e.pointerId) return;
        from.current = null;
        if (f.next) onChoose(f.next);
        onDrag(null);
      }}
      onPointerCancel={() => {
        from.current = null;
        onDrag(null);
      }}
    >
      {bars ? (
        <WaveformTrack peaks={bars} clipDuration={plan.seconds} from={0} to={plan.seconds} geom={geom} height={SONG_H} />
      ) : null}
      <Beeps plan={plan} />
      <div
        data-testid="strip-marker"
        className="pointer-events-none absolute inset-y-0 w-0.5 -translate-x-1/2 bg-ink"
        style={{ left: pct(Math.min(moment, plan.seconds), plan) }}
      >
        <span className="absolute left-1/2 top-0 size-2.5 -translate-x-1/2 rounded-b-full bg-ink" />
      </div>
    </div>
  );
}

function momentName(plan: ExportPlan, choice: MusicChoice): string {
  const at = choice.lineUp;
  if (!at) return "the start of the video";
  return at.to === "beep" ? `Stage ${at.stage}, the beep` : `${songTime(momentAt(plan, choice))} in the video`;
}

function LineUpField({
  plan,
  choice,
  moment,
  track,
  marked,
  busy,
  onChoose,
}: {
  plan: ExportPlan;
  choice: MusicChoice;
  moment: number;
  track: MusicTrack;
  /** The choice with its marker at the playhead; null where the song is silent. */
  marked: MusicChoice | null;
  busy: boolean;
  onChoose: (next: MusicChoice) => void;
}) {
  const held = songTime(choice.startAt % track.seconds);
  // What is typed stays while the field has the focus; else the choice's.
  const [text, setText] = useState<string | null>(null);
  const typed = parseSongTime(text ?? held);
  const valid = typed !== null && typed < track.seconds;
  const at = choice.lineUp;
  const beeps = plan.items.flatMap((i) => (i.stage_number != null && i.beep != null ? [i.stage_number] : []));
  const missing = at?.to === "beep" && !beeps.includes(at.stage) ? [at.stage] : [];

  return (
    <Field
      label="Line up"
      htmlFor="music-moment"
      help="Stop where the song should hit and press Move marker here. Then drag the song to a beep."
      error={valid ? null : `Enter a time before ${formatDuration(track.seconds)}, like 0:12.5.`}
    >
      <div className="flex flex-wrap items-center gap-2">
        <input
          id="music-moment"
          type="text"
          value={text ?? held}
          disabled={busy}
          aria-invalid={!valid}
          onChange={(e) => {
            setText(e.target.value);
            const next = parseSongTime(e.target.value);
            if (next !== null && next < track.seconds) onChoose({ ...choice, startAt: next });
          }}
          onBlur={() => setText(null)}
          className={cn(inputClass, "w-24 font-mono text-sm")}
        />
        <span className="text-md text-muted">with</span>
        <SelectField<string>
          label="Line up with"
          value={at ? (at.to === "beep" ? `beep:${at.stage}` : "time") : "start"}
          disabled={busy}
          onChange={(value) => {
            const { track: id, startAt } = choice;
            if (value === "start") onChoose({ track: id, startAt });
            else if (value === "time") onChoose({ track: id, startAt, lineUp: { to: "time", videoAt: moment } });
            else onChoose({ track: id, startAt, lineUp: { to: "beep", stage: Number(value.slice(5)) } });
          }}
          options={[
            { value: "start", label: "The start of the video" },
            ...beeps.map((n) => ({ value: `beep:${n}`, label: `Stage ${n}, the beep` })),
            ...missing.map((n) => ({ value: `beep:${n}`, label: `Stage ${n}, not in the video` })),
            { value: "time", label: at?.to === "time" ? `${songTime(moment)} in the video` : "A time in the video" },
          ]}
          className="min-w-0 max-w-full sm:max-w-72"
        />
        <Button
          size="sm"
          variant="ghost"
          disabled={busy || !marked}
          onClick={() => {
            if (marked) onChoose(marked);
          }}
        >
          Move marker here
        </Button>
      </div>
    </Field>
  );
}
