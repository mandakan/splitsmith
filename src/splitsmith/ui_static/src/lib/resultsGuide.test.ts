import { describe, expect, it } from "vitest";

import { ApiError } from "@/lib/api";
import {
  matchFromLink,
  pdfErrorText,
  problemFromError,
  problemFromMatch,
  resultsPageUrl,
  sameMatchName,
} from "@/lib/resultsGuide";

describe("problemFromError", () => {
  it.each([
    [new ApiError(404, "x"), "restricted", null],
    [new ApiError(401, "x"), "down", null],
    [new ApiError(429, "x", { retry_after: 11.2 }), "down", 12],
    [new ApiError(500, "x"), "down", null],
    [new ApiError(502, "x", { code: "scoreboard_offline" }), "down", null],
    [new TypeError("Failed to fetch"), "down", null],
  ])("%s", (err, kind, retryAfter) => {
    expect(problemFromError(err)).toEqual({ kind, retryAfter });
  });

  it("leaves an access refusal to its own message", () => {
    expect(problemFromError(new ApiError(403, "x"))).toBeNull();
  });
});

it("problemFromMatch: nothing to create from without stages or competitors", () => {
  const one = [{}];
  expect(problemFromMatch({ stages: [], competitors: one } as never)?.kind).toBe("no_results");
  expect(problemFromMatch({ stages: one, competitors: [] } as never)?.kind).toBe("no_results");
  expect(problemFromMatch({ stages: one, competitors: one } as never)).toBeNull();
});

describe("matchFromLink", () => {
  it.each([
    "https://shootnscoreit.com/event/22/29941/",
    "  shootnscoreit.com/event/22/29941  ",
    "https://www.shootnscoreit.com/event/22/29941/?tab=1",
    "https://shootnscoreit.com/ipsc/results/match/29941/selection/",
    "https://shootnscoreit.com/ipsc/results/match/29941/div/hg1/",
  ])("reads %s", (link) => {
    expect(matchFromLink(link)).toEqual({ contentType: 22, id: 29941 });
  });

  it.each([
    "",
    "winter cup",
    "https://shootnscoreit.com/",
    "https://shootnscoreit.com/event/stage/24/101/",
    "https://shootnscoreit.com.example.org/event/22/1/",
    "javascript:alert(1)//shootnscoreit.com/event/22/1/",
  ])("refuses %s", (link) => {
    expect(matchFromLink(link)).toBeNull();
  });
});

it("resultsPageUrl", () => {
  expect(resultsPageUrl({ contentType: 22, id: 7 })).toBe("https://shootnscoreit.com/ipsc/results/match/7/selection/");
  expect(resultsPageUrl({ contentType: 91, id: 7 })).toBe("https://shootnscoreit.com/event/91/7/");
  expect(resultsPageUrl(null)).toBe("https://shootnscoreit.com/");
});

it("sameMatchName ignores case and spacing", () => {
  expect(sameMatchName("Winter  Cup 2026 ", "winter cup 2026")).toBe(true);
  expect(sameMatchName("Winter Cup 2026", "Winter Cup 2025")).toBe(false);
});

it("pdfErrorText names the right button only for a wrong file", () => {
  expect(pdfErrorText(new ApiError(400, "This is not a Results per stage and division PDF from Shoot'n Score It."))).toMatch(
    /Press Division stage results/,
  );
  const empty = "This PDF has no results yet. Download it again when the match is scored.";
  expect(pdfErrorText(new ApiError(400, empty))).toBe(empty);
});
