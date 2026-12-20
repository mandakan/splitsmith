import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ProjectFolderField, slugProblem, type ProjectFolderValue } from "@/components/match/ProjectFolderField";
import { api } from "@/lib/api";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    api: { ...actual.api, getCreateMatchSettings: vi.fn(), getRecentProjectsDetail: vi.fn() },
  };
});

vi.mock("@/components/FolderPicker", () => ({
  FolderPicker: ({ onCommitFolder, onClose }: { onCommitFolder: (p: string) => Promise<void>; onClose: () => void }) => (
    <button
      type="button"
      onClick={() => {
        void onCommitFolder("/new/place").then(onClose);
      }}
    >
      stub pick
    </button>
  ),
}));

function last(onChange: ReturnType<typeof vi.fn>): ProjectFolderValue {
  return onChange.mock.calls[onChange.mock.calls.length - 1][0] as ProjectFolderValue;
}

describe("ProjectFolderField", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.getRecentProjectsDetail).mockResolvedValue([]);
    vi.mocked(api.getCreateMatchSettings).mockResolvedValue({
      parent_dir: "/data/matches",
      exists: true,
      remembered: true,
    });
  });

  it("starts from the remembered parent and names the folder after the match", async () => {
    const onChange = vi.fn();
    render(<ProjectFolderField hostedMode={false} matchName="Winter Cup 2026" onChange={onChange} />);
    expect(await screen.findByText("/data/matches")).toBeInTheDocument();
    await waitFor(() =>
      expect(last(onChange)).toEqual({ projectFolder: "/data/matches/winter-cup-2026", valid: true }),
    );
    expect(screen.getByText("/data/matches/winter-cup-2026/")).toBeInTheDocument();
  });

  it("says a remembered folder is gone and is not valid until one is picked", async () => {
    vi.mocked(api.getCreateMatchSettings).mockResolvedValue({
      parent_dir: "/Volumes/gone",
      exists: false,
      remembered: true,
    });
    const onChange = vi.fn();
    render(<ProjectFolderField hostedMode={false} matchName="Winter Cup" onChange={onChange} />);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Folder not found: /Volumes/gone. Pick where matches go.",
    );
    expect(last(onChange)).toEqual({ projectFolder: null, valid: false });
    fireEvent.click(screen.getByRole("button", { name: /change/i }));
    fireEvent.click(screen.getByRole("button", { name: "stub pick" }));
    await waitFor(() => expect(last(onChange)).toEqual({ projectFolder: "/new/place/winter-cup", valid: true }));
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("keeps a folder name the user typed when the match name changes", async () => {
    const onChange = vi.fn();
    const { rerender } = render(<ProjectFolderField hostedMode={false} matchName="One" onChange={onChange} />);
    await screen.findByText("/data/matches");
    fireEvent.change(screen.getByLabelText("Folder name"), { target: { value: "mine" } });
    rerender(<ProjectFolderField hostedMode={false} matchName="Two" onChange={onChange} />);
    await waitFor(() => expect(last(onChange).projectFolder).toBe("/data/matches/mine"));
  });

  it("is not valid without a match name", async () => {
    const onChange = vi.fn();
    render(<ProjectFolderField hostedMode={false} matchName="" onChange={onChange} />);
    await screen.findByText("/data/matches");
    expect(last(onChange).valid).toBe(false);
  });

  it("renders nothing hosted and reports a valid value with no folder", () => {
    const onChange = vi.fn();
    const { container } = render(<ProjectFolderField hostedMode matchName="Winter Cup" onChange={onChange} />);
    expect(container).toBeEmptyDOMElement();
    expect(last(onChange)).toEqual({ projectFolder: null, valid: true });
    expect(api.getCreateMatchSettings).not.toHaveBeenCalled();
  });

  it("flags a taken or malformed folder name", () => {
    expect(slugProblem("winter-cup", new Set(["winter-cup"]))).toMatch(/already exists/);
    expect(slugProblem("Winter Cup", new Set())).toMatch(/kebab-case/);
    expect(slugProblem("winter-cup", new Set())).toBeNull();
  });
});
