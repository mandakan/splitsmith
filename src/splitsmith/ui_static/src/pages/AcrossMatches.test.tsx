/** Time across matches: types by seconds lost, the slowest with a link, the matches. */
import { fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api, type ShooterTime } from "@/lib/api";
import { AcrossMatches } from "@/pages/AcrossMatches";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return { ...actual, api: { ...actual.api, getShooterTime: vi.fn() } };
});

const slow = (shot: number, seconds: number) => ({
  match_id: "M1",
  match_name: "Open",
  slug: "anna",
  stage_number: 4,
  stage_name: "B6",
  shot_number: shot,
  at_s: 10,
  seconds,
});
const cls = (interval_class: "transition" | "split", lost_s: number, shot: number) => ({
  interval_class,
  stage_dependent: false,
  count: 20,
  good_s: 0.21,
  median_s: 0.25,
  lost_s,
  lost_per_stage_s: lost_s / 2,
  slowest: [slow(shot, 1.5)],
});
const TIME: ShooterTime = {
  shooter_id: 7,
  name: "Anna",
  you: true,
  stage_count: 2,
  classes: [cls("transition", 6.4, 9), cls("split", 2.1, 3)],
  matches: ["Old", "New"].map((n) => ({
    match_id: n,
    match_name: n,
    match_date: null,
    slug: "anna",
    stage_count: 1,
    draw_s: null,
    split_s: 0.2,
    transition_s: 0.6,
  })),
};

function show(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/time" element={<AcrossMatches />} />
        <Route path="/time/:shooterId" element={<AcrossMatches />} />
      </Routes>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  vi.mocked(api.getShooterTime).mockReset().mockResolvedValue(TIME);
});

describe("AcrossMatches", () => {
  it("asks for you without an id and for the shooter with one", async () => {
    show("/time");
    await screen.findByText("Anna · 2 checked stages in 2 matches");
    expect(api.getShooterTime).toHaveBeenLastCalledWith(null);
    show("/time/12");
    expect(api.getShooterTime).toHaveBeenLastCalledWith(12);
  });

  it("opens on the type that costs most and follows the choice", async () => {
    show("/time");
    const first = await screen.findByRole("link", { name: "Stage 4 B6, shot 9" });
    expect(first).toHaveAttribute("href", "/match/M1/breakdown/anna/4?t=10&shot=9");
    fireEvent.click(within(screen.getByRole("group", { name: "Interval type" })).getByRole("button", { name: "Fire" }));
    expect(screen.getByRole("link", { name: "Stage 4 B6, shot 3" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Stage 4 B6, shot 9" })).toBeNull();
  });

  it("lists the newest match first", async () => {
    show("/time");
    await screen.findByRole("link", { name: "New" });
    const names = screen.getAllByRole("link").map((a) => a.textContent);
    expect(names.indexOf("New")).toBeLessThan(names.indexOf("Old"));
  });

  it("sends you to You when it does not know who you are", async () => {
    vi.mocked(api.getShooterTime).mockResolvedValue({ ...TIME, shooter_id: null, name: null, stage_count: 0, classes: [], matches: [] });
    show("/time");
    expect(await screen.findByRole("link", { name: "You" })).toHaveAttribute("href", "/you");
  });
});
