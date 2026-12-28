import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { MixPlayer, piecesBetween, type Mix } from "./mixPlayer";

const MIX: Mix = {
  seconds: 100,
  song: {
    part: (start, seconds) => `song?${start}+${seconds}`,
    seconds: 45,
    start: 2,
    end: 100,
    songStart: 30,
    levels: [
      [2, 0],
      [3, 1],
      [100, 0],
    ],
  },
  stages: [
    { start: 5, end: 30, url: "one", zero: 4 },
    { start: 40, end: 60, url: "two", zero: 41 },
  ],
};

describe("piecesBetween", () => {
  it("covers the song without a gap or an overlap, round and round", () => {
    const song = piecesBetween(MIX, 0, 100).filter((p) => p.bus === "song");
    expect(song[0]).toEqual({ bus: "song", url: "song?20+20", start: 2, end: 12, offset: 10 });
    expect(song[1]).toEqual({ bus: "song", url: "song?40+5", start: 12, end: 17, offset: 0 });
    expect(song[2]).toEqual({ bus: "song", url: "song?0+20", start: 17, end: 37, offset: 0 });
    for (const [i, p] of song.entries()) if (i > 0) expect(p.start).toBeCloseTo(song[i - 1].end, 9);
    expect(song.at(-1)!.end).toBe(100);
  });
  it("puts a stage where its own audio begins", () => {
    const stages = piecesBetween(MIX, 0, 100).filter((p) => p.bus === "stage");
    expect(stages.map((p) => [p.url, p.start, p.offset])).toEqual([
      ["one", 5, 1],
      ["two", 41, 0],
    ]);
  });
  it("has the pieces under way and those before the end of the window", () => {
    expect(piecesBetween(MIX, 25, 26).map((p) => p.url)).toEqual(["one", "song?0+20"]);
    expect(piecesBetween({ ...MIX, song: null }, 32, 40)).toEqual([]);
  });
});

/** A context whose clock the test turns. */
function fake() {
  const started: { url: string; when: number; offset: number; stopped: boolean }[] = [];
  const param = () => ({ cancelScheduledValues: vi.fn(), setValueAtTime: vi.fn(), linearRampToValueAtTime: vi.fn() });
  const gains: ReturnType<typeof param>[] = [];
  const ctx = {
    currentTime: 100,
    destination: {},
    resume: () => Promise.resolve(),
    close: vi.fn(() => Promise.resolve()),
    createGain: () => {
      const gain = param();
      gains.push(gain);
      return { gain, connect: vi.fn() };
    },
    createBufferSource: () => {
      const row = { url: "", when: 0, offset: 0, stopped: false };
      return {
        set buffer(b: { url: string }) {
          row.url = b.url;
        },
        connect: vi.fn(),
        start: (when: number, offset: number) => started.push(Object.assign(row, { when, offset })),
        stop: () => {
          row.stopped = true;
        },
      };
    },
    decodeAudioData: (bytes: unknown) => Promise.resolve({ url: bytes }),
  };
  const fetch = vi.fn((url: string) => Promise.resolve(url as unknown as ArrayBuffer));
  const player = new MixPlayer(() => undefined, { context: () => ctx as unknown as AudioContext, fetch });
  player.setMix(MIX);
  return { ctx, player, started, gains, fetch };
}

describe("MixPlayer", () => {
  beforeEach(() => void vi.useFakeTimers());
  afterEach(() => void vi.useRealTimers());

  it("starts the stage and the song on one clock, each at its own place", async () => {
    const { player, started, gains, ctx } = fake();
    player.seek(20);
    await player.play();
    await vi.advanceTimersByTimeAsync(0);
    const one = started.find((s) => s.url === "one")!;
    const song = started.find((s) => s.url === "song?0+20")!;
    // The stage is 16 s into its file and the song 3 s into its part.
    expect(one.offset - one.when).toBeCloseTo(16 - 100.03, 6);
    expect(song.offset - song.when).toBeCloseTo(3 - 100.03, 6);
    expect(gains[0].setValueAtTime.mock.calls[0][0]).toBeCloseTo(80 / 97, 6);
    ctx.currentTime = 105.03;
    expect(player.time).toBeCloseTo(25, 6);
  });

  it("stops what sounds on a pause and holds its place; a seek starts over", async () => {
    const { player, started, ctx } = fake();
    await player.play();
    ctx.currentTime = 106;
    await vi.advanceTimersByTimeAsync(60);
    player.pause();
    expect(started.length).toBeGreaterThan(0);
    expect(started.every((s) => s.stopped)).toBe(true);
    const at = player.time;
    ctx.currentTime = 200;
    expect(player.time).toBe(at);
    player.seek(50);
    expect(player.playing).toBe(false);
    expect(player.time).toBe(50);
  });

  it("keeps its place when the mix changes under it", async () => {
    const { player, ctx } = fake();
    await player.play();
    ctx.currentTime = 130.03;
    expect(player.time).toBeCloseTo(30, 6);
    player.setMix({ ...MIX });
    await vi.advanceTimersByTimeAsync(0);
    expect(player.time).toBeCloseTo(30, 6);
    ctx.currentTime = 135.06;
    expect(player.time).toBeCloseTo(35, 6);
  });

  it("stops at the end, and plays again from the front", async () => {
    const { player, ctx } = fake();
    player.seek(99);
    await player.play();
    ctx.currentTime = 110;
    await vi.advanceTimersByTimeAsync(60);
    expect(player.playing).toBe(false);
    expect(player.time).toBe(100);
    await player.play();
    expect(player.time).toBe(0);
  });

  it("says so when nothing can be loaded, and plays the rest when one can", async () => {
    const { player, fetch } = fake();
    fetch.mockImplementation(() => Promise.reject(new Error("gone")));
    player.seek(20);
    await player.play();
    expect([player.playing, player.failed]).toEqual([false, true]);
    fetch.mockImplementation((url: string) =>
      url === "one" ? Promise.reject(new Error("gone")) : Promise.resolve(url as unknown as ArrayBuffer),
    );
    player.seek(21);
    await player.play();
    expect([player.playing, player.failed]).toEqual([true, false]);
  });

  it("closes its context when the page leaves it", async () => {
    const { player, ctx } = fake();
    await player.play();
    player.dispose();
    expect(ctx.close).toHaveBeenCalled();
  });
});
