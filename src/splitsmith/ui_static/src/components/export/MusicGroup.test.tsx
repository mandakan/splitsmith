import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { MusicGroup } from "@/components/export/MusicGroup";
import { ConfirmProvider } from "@/components/useConfirm";
import { ApiError, api, type MatchExportRequestPayload } from "@/lib/api";
import { DEFAULT_EXPORT_SETTINGS } from "@/lib/exportPresets";
import { useMusic } from "@/lib/useMusic";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return { ...actual, api: { ...actual.api, listMusic: vi.fn(), uploadMusic: vi.fn(), deleteMusic: vi.fn(), musicPeaks: vi.fn(), planExport: vi.fn(), getStagePeaks: vi.fn() } };
});

const SONG = { id: "night-drive-0123456789ab", label: "Night drive", seconds: 192, lufs: -9 };
const KEY = "splitsmith.export.music.m1.anna";
const FILE = new File(["x"], "Night drive.mp3", { type: "audio/mpeg" });

const play = vi.fn().mockResolvedValue(undefined);
const pause = vi.fn();

function Host({ patch }: { patch: (p: object) => void }) {
  const music = useMusic("m1", "anna", true);
  return <MusicGroup settings={DEFAULT_EXPORT_SETTINGS} patch={patch} music={music} busy={false} />;
}

function show() {
  const patch = vi.fn();
  render(
    <ConfirmProvider>
      <Host patch={patch} />
    </ConfirmProvider>,
  );
  return { patch, user: userEvent.setup() };
}

const stored = () => JSON.parse(window.localStorage.getItem(KEY) ?? "null");

beforeEach(() => {
  vi.clearAllMocks();
  window.localStorage.clear();
  vi.mocked(api.listMusic).mockResolvedValue({ tracks: [] });
  vi.spyOn(HTMLMediaElement.prototype, "play").mockImplementation(play);
  vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(pause);
});
afterEach(() => vi.restoreAllMocks());

describe("MusicGroup", () => {
  it("adds a song, chooses it and remembers it", async () => {
    vi.mocked(api.uploadMusic).mockResolvedValue(SONG);
    const { user, patch } = show();
    expect(screen.queryByRole("slider")).toBeNull();
    await user.upload(screen.getByLabelText("Music file"), FILE);
    await waitFor(() => expect(screen.getByRole("combobox", { name: "Track" })).toHaveValue(SONG.id));
    expect(screen.getByRole("option", { name: "Night drive (3:12)" })).toBeInTheDocument();
    expect(stored()).toEqual({ track: SONG.id, startAt: 0 });
    await user.click(screen.getByRole("button", { name: "Silent" }));
    expect(patch).toHaveBeenCalledWith({ musicDuringStages: "silent" });
  });

  it("says what is wrong with a file, in the server's words", async () => {
    vi.mocked(api.uploadMusic).mockRejectedValue(new ApiError(422, "That file is silent."));
    const { user } = show();
    await user.upload(screen.getByLabelText("Music file"), FILE);
    expect(await screen.findByRole("alert")).toHaveTextContent("That file is silent.");
  });

  it("keeps the last good start, and Listen plays from it", async () => {
    vi.mocked(api.listMusic).mockResolvedValue({ tracks: [SONG] });
    window.localStorage.setItem(KEY, JSON.stringify({ track: SONG.id, startAt: 0 }));
    const { user } = show();
    const start = await screen.findByLabelText("Start in song");
    await user.clear(start);
    await user.type(start, "1:05");
    expect(stored().startAt).toBe(65);
    await user.click(screen.getByRole("button", { name: "Listen" }));
    expect(play).toHaveBeenCalledTimes(1);
    expect(document.querySelector("audio")!.currentTime).toBe(65);
    await user.clear(start);
    await user.type(start, "9:00");
    expect(screen.getByRole("alert")).toHaveTextContent("Enter a time before 3:12, like 0:12.");
    await user.tab();
    expect(start).toHaveValue("0:09");
  });

  it("asks for the next shooter's own beeps", async () => {
    vi.mocked(api.musicPeaks).mockResolvedValue({ duration: 192, peaks: [1] });
    vi.mocked(api.getStagePeaks).mockRejectedValue(new Error("none"));
    vi.mocked(api.planExport).mockResolvedValue({
      seconds: 30,
      items: [
        { kind: "stage", label: "", stage_number: 2, start: 0, end: 30, beep: 5, action_end: 25, estimated: false },
      ],
      music: { start: 0, end: 30, song_start: 0, note: null, levels: [[0, 0], [1, 1], [30, 0]] },
    });
    const music = {
      tracks: [SONG],
      loaded: true,
      failed: false,
      choice: { track: SONG.id, startAt: 0 },
      choose: vi.fn(),
      add: vi.fn(),
      remove: vi.fn(),
    };
    const body = { stage_numbers: [2] } as unknown as MatchExportRequestPayload;
    const page = (slug: string) => (
      <ConfirmProvider>
        <MusicGroup settings={DEFAULT_EXPORT_SETTINGS} patch={vi.fn()} music={music} strip={{ slug, body }} busy={false} />
      </ConfirmProvider>
    );
    const { rerender } = render(page("anna"));
    await waitFor(() => expect(api.getStagePeaks).toHaveBeenCalledWith("anna", 2));
    rerender(page("erik"));
    await waitFor(() => expect(api.getStagePeaks).toHaveBeenCalledWith("erik", 2));
  });

  it("removes a song only after asking", async () => {
    vi.mocked(api.listMusic).mockResolvedValue({ tracks: [SONG] });
    vi.mocked(api.deleteMusic).mockResolvedValue(undefined);
    window.localStorage.setItem(KEY, JSON.stringify({ track: SONG.id, startAt: 3 }));
    const { user } = show();
    await user.click(await screen.findByRole("button", { name: "Remove" }));
    expect(api.deleteMusic).not.toHaveBeenCalled();
    await user.click(screen.getAllByRole("button", { name: "Remove" }).at(-1)!);
    await waitFor(() => expect(screen.getByRole("combobox", { name: "Track" })).toHaveValue(""));
    expect(stored().track).toBeNull();
  });
});
