/**
 * Plays an export's sound in the page before it is rendered (spec 2026-12-28,
 * B4): the stages' own audio and the song, the song at the plan's levels, so
 * what is heard is the export's mix. Cards are silent; Look sounds and the
 * limiter are not played.
 *
 * Both are decoded and scheduled on one ``AudioContext`` clock. Two media
 * elements were tried first: in WebKit an element fed to the context reports
 * a time up to half a second from what it plays, so nothing can hold two
 * together (measured 2026-12-28).
 */
import { gainAt } from "./musicStrip";

export interface MixStage {
  start: number;
  end: number;
  url: string;
  /** The video time at the file's second 0. */
  zero: number;
}

export interface MixSong {
  /** The song's audio from ``start`` for ``seconds``. */
  part: (start: number, seconds: number) => string;
  seconds: number;
  start: number;
  end: number;
  songStart: number;
  levels: readonly (readonly [number, number])[];
}

export interface Mix {
  seconds: number;
  song: MixSong | null;
  stages: readonly MixStage[];
}

/** One stretch of one file at its place in the video. */
export interface Piece {
  bus: "song" | "stage";
  url: string;
  start: number;
  end: number;
  /** Seconds into the file at ``start``. */
  offset: number;
}

/** The song comes in parts this long: whole it is 100 MB decoded. */
export const PART_S = 20;
/** Every part is 48 kHz (``music.add_track``); at the same rate two of them
 *  join without a seam. */
const RATE = 48_000;
const AHEAD_S = 10;
const TICK_MS = 50;
const LEAD_S = 0.03;

/** Everything that sounds between ``from`` and ``to``, in order of start.
 *  A piece that began before ``from`` is there whole. */
export function piecesBetween(mix: Mix, from: number, to: number): Piece[] {
  const pieces: Piece[] = [];
  for (const s of mix.stages) {
    const start = Math.max(s.start, s.zero);
    if (start < Math.min(to, s.end) && s.end > from) {
      pieces.push({ bus: "stage", url: s.url, start, end: s.end, offset: start - s.zero });
    }
  }
  const { song } = mix;
  if (song && song.seconds > 0) {
    // By whole times through the song, then its parts, never by adding up:
    // a long video must not drift.
    const zero = song.start - song.songStart;
    const parts = Math.ceil(song.seconds / PART_S);
    for (let turn = Math.floor((Math.max(from, song.start) - zero) / song.seconds); ; turn += 1) {
      const begins = zero + turn * song.seconds;
      if (begins >= Math.min(to, song.end)) break;
      for (let i = 0; i < parts; i += 1) {
        const at = i * PART_S;
        const length = Math.min(PART_S, song.seconds - at);
        const start = Math.max(begins + at, song.start);
        const end = Math.min(begins + at + length, song.end);
        if (end <= start || end <= from || start >= to) continue;
        pieces.push({ bus: "song", url: song.part(at, length), start, end, offset: start - begins - at });
      }
    }
  }
  return pieces.sort((a, b) => a.start - b.start);
}

export interface MixDeps {
  context: () => AudioContext;
  fetch: (url: string) => Promise<ArrayBuffer>;
}

const browserDeps: MixDeps = {
  context: () => new AudioContext({ sampleRate: RATE }),
  fetch: async (url) => {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${r.status}`);
    return r.arrayBuffer();
  },
};

export class MixPlayer {
  playing = false;
  /** The last start could not play. */
  failed = false;
  private mix: Mix = { seconds: 0, song: null, stages: [] };
  private ctx: AudioContext | null = null;
  private buses: Record<Piece["bus"], GainNode> | null = null;
  private readonly files = new Map<string, Promise<AudioBuffer | null>>();
  /** Files that failed: asked for again at the next Play. */
  private readonly failures = new Set<string>();
  private sounding = new Map<string, AudioBufferSourceNode | null>();
  private at = 0;
  /** The context's time when the clock was at ``at``; null while it waits
   *  for the first sound. */
  private since: number | null = null;
  private timer: ReturnType<typeof setInterval> | null = null;
  /** Counted up by whatever makes a pending start out of date. */
  private run = 0;

  constructor(
    private readonly changed: () => void,
    private readonly deps: MixDeps = browserDeps,
  ) {}

  get time(): number {
    if (this.since === null || !this.ctx) return this.at;
    return Math.min(this.mix.seconds, this.at + Math.max(0, this.ctx.currentTime - this.since));
  }

  setMix(mix: Mix): void {
    // Settles the clock first: read again later, the time played counts twice.
    this.silence();
    this.at = Math.min(this.at, mix.seconds);
    this.mix = mix;
    if (this.playing) void this.start();
  }

  /** From a click: a browser lets a page sound only in answer to one. */
  async play(): Promise<void> {
    if (this.playing) return;
    if (this.time >= this.mix.seconds - 0.05) this.at = 0;
    this.playing = true;
    this.failed = false;
    for (const url of this.failures) this.files.delete(url);
    this.failures.clear();
    if (!this.ctx) {
      const ctx = this.deps.context();
      const bus = () => {
        const gain = ctx.createGain();
        gain.connect(ctx.destination);
        return gain;
      };
      this.ctx = ctx;
      this.buses = { song: bus(), stage: bus() };
    }
    // Before anything is waited for, while the click still counts.
    const running = this.ctx.resume();
    this.changed();
    await this.start(running);
  }

  pause(): void {
    if (!this.playing) return;
    this.silence();
    this.playing = false;
    this.changed();
  }

  seek(t: number): void {
    this.silence();
    this.at = Math.min(Math.max(0, t), this.mix.seconds);
    if (this.playing) void this.start();
    this.changed();
  }

  dispose(): void {
    this.silence();
    this.playing = false;
    void this.ctx?.close();
    this.ctx = null;
    this.buses = null;
    this.files.clear();
  }

  /** Stop what sounds and hold the clock where it is. */
  private silence(): void {
    this.at = this.time;
    this.since = null;
    this.run += 1;
    if (this.timer !== null) clearInterval(this.timer);
    this.timer = null;
    for (const source of this.sounding.values()) source?.stop();
    this.sounding = new Map();
  }

  private async start(running?: Promise<void>): Promise<void> {
    this.silence();
    const run = this.run;
    try {
      await running;
      const first = piecesBetween(this.mix, this.at, this.at + 0.5);
      const files = await Promise.all(first.map((p) => this.file(p.url)));
      if (files.length > 0 && files.every((f) => f === null)) throw new Error("no sound");
    } catch {
      if (run !== this.run) return;
      this.pause();
      this.failed = true;
      this.changed();
      return;
    }
    if (run !== this.run || !this.ctx || !this.buses) return;
    this.since = this.ctx.currentTime + LEAD_S;
    const { gain } = this.buses.song;
    const levels = this.mix.song?.levels ?? [];
    gain.cancelScheduledValues(0);
    gain.setValueAtTime(gainAt(levels, this.at), this.since);
    for (const [t, level] of levels) {
      if (t > this.at) gain.linearRampToValueAtTime(level, this.since + t - this.at);
    }
    this.schedule();
    this.timer = setInterval(() => this.tick(), TICK_MS);
  }

  private tick(): void {
    if (this.time >= this.mix.seconds) {
      this.pause();
      return;
    }
    this.schedule();
    this.changed();
  }

  /** Put every piece of the next seconds on the context's clock. */
  private schedule(): void {
    const t = this.time;
    const run = this.run;
    const pieces = piecesBetween(this.mix, t, t + AHEAD_S);
    const wanted = new Set(pieces.map((p) => p.url));
    for (const url of this.files.keys()) if (!wanted.has(url)) this.files.delete(url);
    for (const piece of pieces) {
      const key = `${piece.start} ${piece.url}`;
      if (this.sounding.has(key)) continue;
      this.sounding.set(key, null);
      void this.file(piece.url).then((buffer) => {
        if (!buffer || run !== this.run || !this.ctx || !this.buses || this.since === null) return;
        const now = this.ctx.currentTime;
        const due = this.since + piece.start - this.at;
        // Late (a seek into it, or a slow file): from where it should be.
        const late = Math.max(0, now - due);
        const left = piece.end - piece.start - late;
        if (left <= 0) return;
        const source = this.ctx.createBufferSource();
        source.buffer = buffer;
        source.connect(this.buses[piece.bus]);
        source.start(due + late, piece.offset + late, left);
        this.sounding.set(key, source);
      });
    }
  }

  /** A file decoded, once; null when it cannot be. */
  private file(url: string): Promise<AudioBuffer | null> {
    let held = this.files.get(url);
    if (!held) {
      held = this.deps
        .fetch(url)
        .then((bytes) => this.ctx?.decodeAudioData(bytes) ?? null)
        .catch(() => {
          this.failures.add(url);
          return null;
        });
      this.files.set(url, held);
    }
    return held;
  }
}
