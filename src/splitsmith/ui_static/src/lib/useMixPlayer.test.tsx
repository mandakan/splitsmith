import { act, renderHook } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

import type { ExportPlan } from "./api";
import { MixPlayer } from "./mixPlayer";
import { useMixPlayer } from "./useMixPlayer";

afterEach(() => vi.restoreAllMocks());

it("stops when the timeline goes, and its Pause with it", () => {
  vi.spyOn(MixPlayer.prototype, "play").mockResolvedValue(undefined);
  const pause = vi.spyOn(MixPlayer.prototype, "pause").mockReturnValue(undefined);
  const track = { id: "song-0123456789ab", label: "Song", seconds: 60, lufs: -10 };
  const plan: ExportPlan = { seconds: 10, items: [], music: null };
  const { result, rerender } = renderHook(({ p }) => useMixPlayer("anna", p, track), {
    initialProps: { p: plan as ExportPlan | null },
  });
  act(() => result.current.toggle());
  expect(pause).not.toHaveBeenCalled();
  rerender({ p: null });
  expect(pause).toHaveBeenCalled();
});
