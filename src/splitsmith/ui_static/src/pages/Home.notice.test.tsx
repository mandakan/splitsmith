/**
 * Overview's one notice slot (issue 1794): with several things waiting,
 * the page shows one, and the hosted sync row and the audio model live in
 * the Settings sheet instead of on the page.
 */
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Outlet, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { MatchShellOutletContext } from "@/components/match/MatchShell";
import { ConfirmProvider } from "@/components/useConfirm";
import { api, type MatchProject, type ShooterListEntry } from "@/lib/api";
import { Home } from "@/pages/Home";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    api: {
      ...actual.api,
      listMatchShooters: vi.fn(),
      getTriage: vi.fn(),
      acceptStage: vi.fn(),
      getSyncStatus: vi.fn(),
      getSyncSettings: vi.fn(),
      getAutoSync: vi.fn(),
      getHighlights: vi.fn(),
      getDetectionModel: vi.fn(),
    },
  };
});

vi.mock("@/lib/features", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/features")>();
  return {
    ...actual,
    useDeploymentMode: vi.fn(() => ({ mode: "local" as const, resolved: true })),
  };
});

function projectFixture(): MatchProject {
  return { capabilities: [], competitor_division: null, power_factor: null, identity: { accent: null, club: null, logo: null }, trim_audit_encoder: "auto",
    schema_version: 1,
    name: "bromma-2026",
    created_at: "2026-01-01T00:00:00Z",
    updated_at: "2026-01-01T00:00:00Z",
    competitor_name: null,
    scoreboard_match_id: null,
    scoreboard_content_type: null,
    selected_shooter_id: null,
    selected_competitor_id: null,
    shooter_token: null,
    match_date: null,
    stages: [
      { figures: null, start: "standard", shot_order: null, status: null,
        stage_number: 1,
        stage_name: "Stage One",
        time_seconds: 20,
        scorecard_updated_at: null,
        videos: [],
        skipped: false,
        placeholder: false,
        time_seconds_manual: false,
        stage_rounds: null,
        scorecard: null,
      },
    ],
    unassigned_videos: [],
    last_scanned_dir: null,
    raw_dir: null,
    audio_dir: null,
    trimmed_dir: null,
    exports_dir: null,
    probes_dir: null,
    thumbs_dir: null,
    trim_pre_buffer_seconds: 5,
    trim_post_buffer_seconds: 5,
    automation: {},
    nudges_dismissed_stages: [],
    compare_camera: null,
    raw_videos: [],
    origin: "desktop",
  };
}

function shooterFixture(): ShooterListEntry {
  return { identity: { accent: null, club: null, logo: null },
    slug: "mathias",
    name: "Mathias",
    selected_shooter_id: null,
    selected_competitor_id: null,
    stages_audited: 0,
    stages_total: 1,
    video_count: 0,
    cameras: [],
    stages_missing_trim: 0, stages_without_time: 0,
    stage_statuses: [],
  };
}

function OutletCtx({ ctx }: { ctx: MatchShellOutletContext }) {
  return <Outlet context={ctx} />;
}

function renderHome(ctx: Partial<MatchShellOutletContext>) {
  const base: MatchShellOutletContext = {
    project: projectFixture(),
    health: null,
    shooters: [shooterFixture()],
    refresh: () => {},
    origin: "desktop",
    capabilities: ["review", "share_manage"],
    ...ctx,
  };
  return render(
    <ConfirmProvider>
      <MemoryRouter initialEntries={["/match/m1"]}>
        <Routes>
          <Route path="/match/:matchId" element={<OutletCtx ctx={base} />}>
            <Route index element={<Home />} />
          </Route>
        </Routes>
      </MemoryRouter>
    </ConfirmProvider>,
  );
}

describe("Overview notice slot", () => {
  beforeEach(() => {
    vi.mocked(api.listMatchShooters).mockResolvedValue({
      match_root: "/root",
      match_name: "bromma-2026",
      shooters: [shooterFixture()],
      origin: "desktop",
      capabilities: ["edit", "review"],
    });
    vi.mocked(api.getSyncStatus).mockResolvedValue({
      configured: true,
      errors: [],
      last_synced_at: "2026-12-01T10:00:00Z",
      pending_docs: 0,
      pending_media: 0,
      remote_changes: 0,
      stale: false,
    } as Awaited<ReturnType<typeof api.getSyncStatus>>);
    vi.mocked(api.getSyncSettings).mockResolvedValue({ base_url: null } as never);
    vi.mocked(api.getAutoSync).mockResolvedValue({
      enabled: true,
      setting: null,
      global_enabled: true,
      paused_reason: "the hosted token expired",
      full_media: false,
      full_trims_on_hosted: 0,
      last_auto: null,
    });
    vi.mocked(api.getHighlights).mockRejectedValue(new Error("none"));
    vi.mocked(api.getDetectionModel).mockResolvedValue({ model_set: "base", required: [], present: true, active_job: null });
    vi.mocked(api.getTriage).mockResolvedValue({
      beep_low_confidence_threshold: 0.5,
      flagged_count: 0,
      beep_tone_flag_ms: 20,
      cells: [
        { beep_tone_offset_ms: null,
          slug: "mathias",
          shooter_name: "Mathias",
          stage_number: 1,
          stage_name: "Stage One",
          status: "in_progress",
          beep_confidence: 0.9,
          anomalies: [],
          needs_attention: null,
          video_count: 1,
          beep_time: 5,
          beep_reviewed: true,
          shot_count: 12,
          draw: 1.5,
          avg_split: 0.3,
          time_seconds: 20,
        },
      ],
    });
  });

  it("shows stage details alone while sync also needs the user", async () => {
    const untimed = { ...shooterFixture(), stages_without_time: 3 };
    renderHome({ shooters: [untimed], capabilities: ["edit", "review"] });
    expect(await screen.findByRole("link", { name: "Fill in for Mathias" })).toBeInTheDocument();
    await waitFor(() => expect(api.getAutoSync).toHaveBeenCalled());
    expect(screen.queryByText(/Auto-sync paused/)).toBeNull();
    expect(screen.queryByRole("region", { name: "Hosted sync" })).toBeNull();
    expect(screen.queryByRole("region", { name: "Audio model for head cameras" })).toBeNull();
  });

  it("shows the sync trouble once stage times are in, and Settings opens the sync row", async () => {
    renderHome({ capabilities: ["edit", "review"] });
    expect(await screen.findByText("Auto-sync paused: the hosted token expired")).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "Audio model for head cameras" })).toBeNull();
    await userEvent.click(screen.getByRole("button", { name: "Sync settings" }));
    const sheet = await screen.findByRole("dialog", { name: "Settings" });
    expect(within(sheet).getByRole("region", { name: "Hosted sync" })).toBeInTheDocument();
    expect(within(sheet).getByRole("region", { name: "Audio model for head cameras" })).toBeInTheDocument();
  });
});
