/**
 * The create-match page opens on the scoreboard variant; manual setup is
 * the fallback the "scoreboard unavailable" notice hands the user to.
 */
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ConfirmProvider } from "@/components/useConfirm";
import { ApiError, api, type ResultsReport } from "@/lib/api";
import { CreateMatch } from "@/pages/CreateMatch";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    api: {
      ...actual.api,
      getServerFeatures: vi.fn().mockResolvedValue({ lab: false, mode: "local" }),
      createMatchManual: vi.fn(),
      importResultsPdf: vi.fn(),
      getScoreboardIdentity: vi.fn(),
      getRecentProjectsDetail: vi.fn(),
      getCreateMatchSettings: vi.fn(),
    },
  };
});

const result = (n: number, time: number | null) => ({
  stage_number: n,
  time_seconds: time,
  points: 50,
  hit_factor: 5,
  stage_pct: 90,
});

const REPORT: ResultsReport = {
  match_name: "Winter Cup 2026",
  match_date: "2026-03-01",
  stages: [
    { stage_number: 1, stage_name: "The Long One", max_points: 60, expected_rounds: 12 },
    { stage_number: 2, stage_name: "Odd One", max_points: 32, expected_rounds: null },
  ],
  competitors: [
    { number: 12, name: "Alex Lind", division: "Open Major", power_factor: "major", category: "S", results: [result(1, 14.42)] },
    { number: 7, name: "Kim Berg", division: "Open Minor", power_factor: "minor", category: null, results: [result(1, 10.7)] },
    { number: 22, name: "Kim Berg", division: "Optics", power_factor: "minor", category: null, results: [result(2, 8.5)] },
  ],
};

/** The folder block reports its value a render after it shows it. */
async function clickCreate() {
  const button = screen.getByRole("button", { name: /create match/i });
  await waitFor(() => expect(button).toBeEnabled());
  fireEvent.click(button);
}

function pickPdf() {
  const file = new File(["%PDF"], "report.pdf", { type: "application/pdf" });
  fireEvent.change(screen.getByLabelText("Results PDF"), { target: { files: [file] } });
}

function renderPage() {
  return render(
    <MemoryRouter initialEntries={["/pick/new"]}>
      <ConfirmProvider>
        <CreateMatch />
      </ConfirmProvider>
    </MemoryRouter>,
  );
}

describe("CreateMatch", () => {
  beforeEach(() => {
    vi.mocked(api.getScoreboardIdentity).mockResolvedValue(null);
    vi.mocked(api.getRecentProjectsDetail).mockResolvedValue([]);
    vi.mocked(api.getCreateMatchSettings).mockResolvedValue({
      parent_dir: "/data/matches",
      exists: true,
      remembered: true,
    });
    vi.mocked(api.createMatchManual).mockReset();
    vi.mocked(api.importResultsPdf).mockReset();
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ status: 401, ok: false, json: async () => ({}) }),
    );
  });
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("opens on the scoreboard variant", () => {
    renderPage();
    expect(screen.getByRole("tab", { name: /from scoreboard/i })).toHaveAttribute("aria-selected", "true");
    expect(screen.getByPlaceholderText(/search matches/i)).toBeInTheDocument();
  });

  it("falls back to manual setup from the unavailable notice when the search cannot run", async () => {
    renderPage();
    const input = screen.getByPlaceholderText(/search matches/i);
    fireEvent.change(input, { target: { value: "bromma" } });
    fireEvent.keyDown(input, { key: "Enter", code: "Enter" });
    await waitFor(() => expect(screen.getByText("Scoreboard unavailable")).toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: "manual setup" }));
    expect(screen.getByRole("tab", { name: /manual setup/i })).toHaveAttribute("aria-selected", "true");
    expect(screen.queryByPlaceholderText(/search matches/i)).toBeNull();
  });

  it("shows an access refusal from create as one line, not the raw detail", async () => {
    vi.mocked(api.createMatchManual).mockRejectedValue(
      new ApiError(403, JSON.stringify({ code: "feature_required", feature: "create_match" }), {
        code: "feature_required",
        feature: "create_match",
      }),
    );
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    fireEvent.change(screen.getByPlaceholderText(/draw drills/i), { target: { value: "Club night" } });
    fireEvent.change(screen.getByPlaceholderText("Full name"), { target: { value: "Anna" } });
    await screen.findByText("/data/matches/club-night/");
    await clickCreate();
    expect(
      await screen.findByText("Creating matches here is not included in this account's access."),
    ).toBeInTheDocument();
    expect(screen.queryByText(/feature_required/)).toBeNull();
  });

  it("picks the manual folder with the picker, starting from the remembered parent", async () => {
    vi.mocked(api.createMatchManual).mockResolvedValue({ match_id: "m1" } as never);
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    expect(await screen.findByText("/data/matches")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /change/i })).toBeInTheDocument();
    expect(screen.queryByPlaceholderText("~/Splitsmith/<slug>/")).toBeNull();
    fireEvent.change(screen.getByPlaceholderText(/draw drills/i), { target: { value: "Club night" } });
    fireEvent.change(screen.getByPlaceholderText("Full name"), { target: { value: "Anna" } });
    await screen.findByText("/data/matches/club-night/");
    await clickCreate();
    await waitFor(() => expect(api.createMatchManual).toHaveBeenCalled());
    const body = vi.mocked(api.createMatchManual).mock.calls[0][0];
    expect(body.project_folder).toBe("/data/matches/club-night");
    expect(body.shooters).toEqual([{ name: "Anna", division: "Production Optics" }]);
  });

  it("cannot create while the remembered folder is missing", async () => {
    vi.mocked(api.getCreateMatchSettings).mockResolvedValue({
      parent_dir: "/Volumes/gone",
      exists: false,
      remembered: true,
    });
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    fireEvent.change(screen.getByPlaceholderText(/draw drills/i), { target: { value: "Club night" } });
    fireEvent.change(screen.getByPlaceholderText("Full name"), { target: { value: "Anna" } });
    expect(await screen.findByText(/Folder not found: \/Volumes\/gone/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /create match/i })).toBeDisabled();
  });

  it("imports a results PDF: fills the match and stages, ticks the user's rows, sends results", async () => {
    vi.mocked(api.getScoreboardIdentity).mockResolvedValue({
      shooter_id: 1,
      display_name: "Kim Berg",
      division: null,
      club: null,
      base_url: null,
    });
    vi.mocked(api.importResultsPdf).mockResolvedValue(REPORT);
    vi.mocked(api.createMatchManual).mockResolvedValue({ match_id: "m1" } as never);
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    await waitFor(() => expect(api.getScoreboardIdentity).toHaveBeenCalled());
    pickPdf();
    expect(await screen.findByDisplayValue("Winter Cup 2026")).toBeInTheDocument();
    expect(screen.getByDisplayValue("2026-03-01")).toBeInTheDocument();
    expect(screen.getByDisplayValue("The Long One")).toBeInTheDocument();
    expect(screen.getByDisplayValue("Odd One")).toBeInTheDocument();
    // Both competitors named like the user are listed and ticked; the third is not.
    await waitFor(() =>
      expect((screen.getAllByRole("checkbox") as HTMLInputElement[]).map((b) => b.checked)).toEqual([
        true,
        true,
        false,
      ]),
    );
    expect(screen.getByText("Optics")).toBeInTheDocument();
    await screen.findByText("/data/matches/winter-cup-2026/");
    await clickCreate();
    await waitFor(() => expect(api.createMatchManual).toHaveBeenCalled());
    const body = vi.mocked(api.createMatchManual).mock.calls[0][0];
    expect(body.name).toBe("Winter Cup 2026");
    expect(body.match_date).toBe("2026-03-01");
    expect(body.stages).toEqual([
      { stage_number: 1, stage_name: "The Long One", expected_rounds: 12 },
      { stage_number: 2, stage_name: "Odd One", expected_rounds: null },
    ]);
    expect(body.shooters?.map((s) => [s.name, s.division, s.power_factor, s.results?.length])).toEqual([
      ["Kim Berg", "Open Minor", "minor", 1],
      ["Kim Berg", "Optics", "minor", 1],
    ]);
  });

  it("leaves the form as typed when the file is not a results report", async () => {
    vi.mocked(api.importResultsPdf).mockRejectedValue(
      new ApiError(400, "This is not a Results per stage and division PDF from Shoot'n Score It."),
    );
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    fireEvent.change(screen.getByPlaceholderText("Full name"), { target: { value: "Anna" } });
    pickPdf();
    expect(await screen.findByText(/This is not a Results per stage and division PDF/)).toBeInTheDocument();
    expect(screen.getByDisplayValue("Anna")).toBeInTheDocument();
    expect(screen.getByDisplayValue("Stage 1")).toBeInTheDocument();
    expect(screen.queryByRole("checkbox")).toBeNull();
  });

  it("asks before an import replaces a typed match name", async () => {
    vi.mocked(api.importResultsPdf).mockResolvedValue(REPORT);
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    fireEvent.change(screen.getByPlaceholderText(/draw drills/i), { target: { value: "My own name" } });
    pickPdf();
    expect(await screen.findByText("Replace what you filled in?")).toBeInTheDocument();
    expect(api.importResultsPdf).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Replace" }));
    expect(await screen.findByDisplayValue("Winter Cup 2026")).toBeInTheDocument();
  });

  it("ticks the user's row when the saved name arrives after the import", async () => {
    let settle: (v: unknown) => void = () => {};
    vi.mocked(api.getScoreboardIdentity).mockReturnValue(
      new Promise((resolve) => {
        settle = resolve;
      }) as never,
    );
    vi.mocked(api.importResultsPdf).mockResolvedValue(REPORT);
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    pickPdf();
    await screen.findByDisplayValue("Winter Cup 2026");
    expect((screen.getAllByRole("checkbox") as HTMLInputElement[]).some((b) => b.checked)).toBe(false);
    settle({ shooter_id: 1, display_name: "Alex Lind", division: null, club: null, base_url: null });
    await waitFor(() =>
      expect((screen.getAllByRole("checkbox") as HTMLInputElement[]).map((b) => b.checked)).toEqual([true, false, false]),
    );
  });

  it("says why Create is disabled when no shooter is ticked", async () => {
    vi.mocked(api.importResultsPdf).mockResolvedValue(REPORT);
    renderPage();
    fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
    pickPdf();
    await screen.findByDisplayValue("Winter Cup 2026");
    expect(screen.getByRole("button", { name: /create match/i })).toBeDisabled();
    expect(await screen.findByText("Pick at least one shooter.")).toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("checkbox")[0]);
    await waitFor(() => expect(screen.getByRole("button", { name: /create match/i })).toBeEnabled());
    expect(screen.queryByText("Pick at least one shooter.")).toBeNull();
  });
});
