import { describe, expect, it } from "vitest";

import { createBlocker } from "@/lib/createBlocker";

const READY = { name: "Winter Cup", stageCount: 6, shooterCount: 1, folderProblem: null };

describe("createBlocker", () => {
  it("is null when the match can be created", () => {
    expect(createBlocker(READY)).toBeNull();
  });

  it("names the first thing missing, in page order", () => {
    expect(createBlocker({ name: " ", stageCount: 0, shooterCount: 0, folderProblem: "x" })).toMatch(/name/);
    expect(createBlocker({ ...READY, stageCount: 0, shooterCount: 0 })).toMatch(/stage/);
    expect(createBlocker({ ...READY, shooterCount: 0, folderProblem: "x" })).toMatch(/shooter/);
    expect(createBlocker({ ...READY, folderProblem: "Pick a parent folder." })).toBe("Pick a parent folder.");
  });
});
