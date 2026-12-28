import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { MusicStrip } from "@/components/export/MusicStrip";
import { api, type ExportPlan, type MatchExportRequestPayload } from "@/lib/api";
import type { MusicChoice } from "@/lib/music";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    api: { ...actual.api, planExport: vi.fn(), musicPeaks: vi.fn(), getStagePeaks: vi.fn() },
  };
});

const SONG = { id: "night-drive-0123456789ab", label: "Night drive", seconds: 192, lufs: -9 };
const stage = (n: number, start: number, estimated = false) => ({
  kind: "stage",
  label: "",
  stage_number: n,
  start,
  end: start + 30,
  beep: start + 5,
  action_end: start + 25,
  estimated,
});
const PLAN: ExportPlan = {
  seconds: 60,
  items: [stage(2, 0), stage(5, 30)],
  music: { start: 0, end: 60, song_start: 0, note: null, levels: [[0, 0], [1, 1], [60, 0]] },
};
const BODY = { stage_numbers: [2, 5] } as unknown as MatchExportRequestPayload;

const seen: MusicChoice[] = [];
function Host({ body = BODY, first }: { body?: MatchExportRequestPayload | null; first?: MusicChoice }) {
  const [choice, setChoice] = useState<MusicChoice>(first ?? { track: SONG.id, startAt: 12 });
  return (
    <MusicStrip
      slug="anna"
      track={SONG}
      choice={choice}
      onChoose={(c) => {
        seen.push(c);
        setChoice(c);
      }}
      body={body}
      busy={false}
    />
  );
}
const song = () => screen.findByRole("slider", { name: "Song" });

beforeEach(() => {
  vi.clearAllMocks();
  seen.length = 0;
  vi.mocked(api.planExport).mockResolvedValue(PLAN);
  vi.mocked(api.musicPeaks).mockResolvedValue({ duration: 192, peaks: [1] });
  vi.mocked(api.getStagePeaks).mockResolvedValue({ duration: 30, sample_rate: 48000, bins: 1, peaks: [1], beep_time: 5, trimmed: true });
});

describe("MusicStrip", () => {
  it("lines the song up with a beep by the fields", async () => {
    const user = userEvent.setup();
    render(<Host />);
    expect(await song()).toHaveAttribute("aria-valuetext", "0:12 of the song at the start of the video");
    await user.selectOptions(screen.getByRole("combobox", { name: "Line up with" }), "Stage 5, the beep");
    const field = screen.getByLabelText("Line up");
    await user.clear(field);
    await user.type(field, "0:48.5");
    expect(seen.at(-1)).toEqual({ track: SONG.id, startAt: 48.5, lineUp: { to: "beep", stage: 5 } });
    expect(await song()).toHaveAttribute("aria-valuenow", "35");
    await user.clear(field);
    await user.type(field, "9:00");
    expect(screen.getByRole("alert")).toHaveTextContent("Enter a time before 3:12, like 0:12.5.");
    await user.tab();
    expect(field).toHaveValue("0:09");
  });

  it("moves the song by the arrow keys, a tenth or a second", async () => {
    render(<Host first={{ track: SONG.id, startAt: 48, lineUp: { to: "beep", stage: 2 } }} />);
    fireEvent.keyDown(await song(), { key: "ArrowRight" });
    expect(seen.at(-1)?.lineUp).toEqual({ to: "time", videoAt: 5.1 });
    fireEvent.keyDown(await song(), { key: "ArrowLeft" });
    expect(seen.at(-1)?.lineUp).toEqual({ to: "beep", stage: 2 });
    fireEvent.keyDown(await song(), { key: "ArrowLeft", shiftKey: true });
    expect(seen.at(-1)?.lineUp).toEqual({ to: "time", videoAt: 4 });
  });

  it("marks the song at the playhead without moving the music", async () => {
    const user = userEvent.setup();
    render(<Host />);
    await song();
    await user.click(screen.getByRole("button", { name: "Move marker here" }));
    expect(seen).toEqual([{ track: SONG.id, startAt: 12, lineUp: { to: "time", videoAt: 0 } }]);
  });

  it("says what could not be lined up, and which stages are a guess or silent", async () => {
    vi.mocked(api.planExport).mockResolvedValue({
      ...PLAN,
      items: [stage(2, 0), stage(5, 30, true)],
      music: { ...PLAN.music!, note: "Stage 7 is not in the video, so the music is lined up with the start." },
    });
    vi.mocked(api.getStagePeaks).mockImplementation((_slug, n) =>
      n === 5 ? Promise.reject(new Error("no")) : new Promise(() => undefined),
    );
    render(<Host first={{ track: SONG.id, startAt: 1, lineUp: { to: "beep", stage: 7 } }} />);
    expect(await screen.findByText(/^Stage 7 is not in the video/)).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Stage 7, not in the video" })).toBeInTheDocument();
    expect(screen.getByText(/^Dashed stages are not cut yet/)).toBeInTheDocument();
    expect(await screen.findByText("No sound here for Stage 5. The export has it.")).toBeInTheDocument();
  });

  it("asks for a stage when there is none, and says when the timeline fails", async () => {
    const { unmount } = render(<Host body={null} />);
    expect(screen.getByText("Choose a stage to line up the music.")).toBeInTheDocument();
    expect(api.planExport).not.toHaveBeenCalled();
    unmount();
    vi.mocked(api.planExport).mockRejectedValue(new Error("down"));
    render(<Host />);
    await waitFor(() => expect(screen.getByRole("alert")).toHaveTextContent("The timeline could not be loaded."));
  });
});
