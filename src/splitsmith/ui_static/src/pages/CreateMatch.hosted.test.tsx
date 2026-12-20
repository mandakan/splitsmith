/**
 * Hosted has no folder block. The deployment mode is fetched once per page
 * load, so it can arrive after the create page has rendered as local: this
 * file starts with that answer still in flight (lib/features caches it per
 * module, hence a file of its own).
 */
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { expect, it, vi } from "vitest";

import { ConfirmProvider } from "@/components/useConfirm";
import { api } from "@/lib/api";
import { CreateMatch } from "@/pages/CreateMatch";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    api: {
      ...actual.api,
      getServerFeatures: vi.fn(),
      createMatchManual: vi.fn(),
      getScoreboardIdentity: vi.fn().mockResolvedValue(null),
      getRecentProjectsDetail: vi.fn().mockResolvedValue([]),
      getCreateMatchSettings: vi.fn().mockRejectedValue(new Error("not found")),
    },
  };
});

it("can create hosted when the mode arrives after the page", async () => {
  let settle: (v: { lab: boolean; mode: string }) => void = () => {};
  vi.mocked(api.getServerFeatures).mockReturnValue(
    new Promise((resolve) => {
      settle = resolve as typeof settle;
    }) as never,
  );
  vi.mocked(api.createMatchManual).mockResolvedValue({ match_id: "m1" } as never);
  render(
    <MemoryRouter initialEntries={["/pick/new"]}>
      <ConfirmProvider>
        <CreateMatch />
      </ConfirmProvider>
    </MemoryRouter>,
  );
  fireEvent.click(screen.getByRole("tab", { name: /manual setup/i }));
  expect(await screen.findByText("Parent folder")).toBeInTheDocument();
  settle({ lab: false, mode: "hosted" });
  await waitFor(() => expect(screen.queryByText("Parent folder")).toBeNull());
  // Typed after the folder block is gone: nothing reports a folder any more.
  fireEvent.change(screen.getByPlaceholderText(/draw drills/i), { target: { value: "Club night" } });
  fireEvent.change(screen.getByPlaceholderText("Full name"), { target: { value: "Anna" } });
  const create = screen.getByRole("button", { name: /create match/i });
  await waitFor(() => expect(create).toBeEnabled());
  fireEvent.click(create);
  await waitFor(() => expect(api.createMatchManual).toHaveBeenCalled());
  expect(vi.mocked(api.createMatchManual).mock.calls[0][0].project_folder).toBeNull();
});
