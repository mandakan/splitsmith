/**
 * When Scoreboard cannot help on the create page: which dead end it is, the
 * words for it, and the match's results page on shootnscoreit.com, where the
 * user downloads the results PDF. Nothing here or on the server requests that
 * site; its robots.txt bars automated clients, so the user's browser opens it.
 * Spec 2026-12-26-results-pdf-guide-design.
 */
import { ApiError, apiErrorText, type ScoreboardMatchData } from "@/lib/api";

export type GuideCase = "restricted" | "down" | "no_hits" | "no_results";

export interface SsiMatch {
  contentType: number;
  id: number;
}

/** A dead end, with the seconds to wait when Scoreboard asked for a pause. */
export interface GuideProblem {
  kind: GuideCase;
  retryAfter: number | null;
}

export const NOT_AFFILIATED = "Splitsmith is not affiliated with Shoot'n Score It.";

const SITE = "https://shootnscoreit.com";
/** IPSC matches, the only kind with this results page. */
const IPSC_CONTENT_TYPE = 22;

export const GUIDE_COPY: Record<GuideCase, { title: string; line: string }> = {
  restricted: {
    title: "This match is restricted",
    line: "Scoreboard can't read it. Use the results PDF instead.",
  },
  down: { title: "Scoreboard is not answering", line: "Try again, or use the results PDF." },
  no_hits: { title: "No matches for that search", line: "Check the spelling, or use the results PDF." },
  no_results: { title: "No results yet", line: "Import the PDF when they are out, or fill in by hand." },
};

function retryAfter(body: unknown): number | null {
  const value = (body as { retry_after?: unknown } | null)?.retry_after;
  return typeof value === "number" && value > 0 ? Math.ceil(value) : null;
}

/** The dead end a failed Scoreboard request is, or null when it is an error
 *  of another kind (an access refusal), which keeps its own message. */
export function problemFromError(err: unknown): GuideProblem | null {
  if (!(err instanceof ApiError)) return { kind: "down", retryAfter: null };
  if (err.status === 404) return { kind: "restricted", retryAfter: null };
  if (err.status === 401 || err.status === 429 || err.status >= 500) {
    return { kind: "down", retryAfter: retryAfter(err.body) };
  }
  return null;
}

/** A match Scoreboard can read but that has nothing to create from. */
export function problemFromMatch(data: ScoreboardMatchData): GuideProblem | null {
  return data.stages.length === 0 || data.competitors.length === 0
    ? { kind: "no_results", retryAfter: null }
    : null;
}

/** The match a link from shootnscoreit.com points at, or null. */
export function matchFromLink(text: string): SsiMatch | null {
  const trimmed = text.trim();
  let url: URL;
  try {
    url = new URL(/^https?:\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`);
  } catch {
    return null;
  }
  if (!/^(www\.)?shootnscoreit\.com$/i.test(url.hostname)) return null;
  const event = url.pathname.match(/^\/event\/(\d+)\/(\d+)(\/|$)/);
  if (event) return { contentType: Number(event[1]), id: Number(event[2]) };
  const results = url.pathname.match(/^\/ipsc\/(?:results\/match|pdf\/reports)\/(\d+)(\/|$)/);
  return results ? { contentType: IPSC_CONTENT_TYPE, id: Number(results[1]) } : null;
}

/** The page with the PDF buttons; the site's front page without a match. */
export function resultsPageUrl(match: SsiMatch | null): string {
  if (!match) return `${SITE}/`;
  if (match.contentType !== IPSC_CONTENT_TYPE) return `${SITE}/event/${match.contentType}/${match.id}/`;
  return `${SITE}/ipsc/results/match/${match.id}/selection/`;
}

export function sameMatchName(a: string, b: string): boolean {
  const plain = (s: string) => s.normalize("NFC").toLowerCase().replace(/\s+/g, " ").trim();
  return plain(a) === plain(b);
}

/** Why the PDF was not taken, naming the button that gives the right one. */
export function pdfErrorText(err: unknown): string {
  const text = apiErrorText(err, "Could not read that file.");
  return text.startsWith("This is not a Results per stage")
    ? "That is another file. Press Division stage results on the results page."
    : text;
}
