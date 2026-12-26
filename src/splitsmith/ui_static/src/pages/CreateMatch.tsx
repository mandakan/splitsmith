/* eslint-disable no-restricted-syntax -- visual budget: remove when this file is rebuilt (spec 2026-09-13 s5) */
/**
 * CreateMatch route (/pick/new) -- two-variant create-match flow (#322).
 *
 * Renders both variants from polished/04-create-match.html in the
 * Shot Timer aesthetic:
 *
 *   A. From scoreboard -- search scoreboard.urdr.dev, pick the match,
 *      pick the primary competitor, set the project folder, fetch.
 *      When Scoreboard cannot read the match or does not answer, the
 *      results PDF guide takes its place (ResultsPdfGuide), so there is
 *      always a way on without leaving the page.
 *
 *   B. Manual -- a stage editor + primary-shooter section. The scaffold
 *      is created via POST /api/match/create-manual and the SPA is
 *      navigated to the home page so the user lands on what will become
 *      the empty match-overview surface (#323) once that ships.
 *
 * Both variants share the page chrome and the segmented [Scoreboard | Manual]
 * toggle, mirroring the polished reference. The page opens on A; B is
 * where a results PDF lands, and a tab for the rest.
 */

import {
  ArrowLeft,
  ArrowRight,
  Check,
  ChevronDown,
  FileUp,
  Plus,
  Search,
  X,
} from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { ImportedShooterList } from "@/components/match/ImportedShooterList";
import { ProjectFolderField, type ProjectFolderValue } from "@/components/match/ProjectFolderField";
import { ResultsPdfGuide } from "@/components/match/ResultsPdfGuide";
import { useConfirm } from "@/components/useConfirm";
import { CompetitorRow } from "@/components/scoreboard/CompetitorRow";
import { ResultRow } from "@/components/scoreboard/ResultRow";
import { Brand, Kicker } from "@/components/ui";
import { Button } from "@/components/ui/button";
import {
  apiErrorText,
  api,
  type CreateMatchCompetitorPick,
  type CreateMatchStageDraft,
  type ResultsReport,
  type ScoreboardMatchCompetitor,
  type ScoreboardMatchData,
  type ScoreboardMatchRef,
} from "@/lib/api";
import { orderCompetitors, ownNumbers, stagesFromReport, toShooters } from "@/lib/resultsImport";
import {
  pdfErrorText,
  problemFromError,
  problemFromMatch,
  sameMatchName,
  type GuideProblem,
} from "@/lib/resultsGuide";
import { createBlocker } from "@/lib/createBlocker";
import { useDeploymentMode } from "@/lib/features";
import { cn } from "@/lib/utils";

type Variant = "scoreboard" | "manual";

// Wire shape mirrors ``splitsmith.ui.scoreboard.models.MatchRef`` --
// reuse the type from api.ts instead of redefining (the previous local
// interface drifted -- ``match_id``/``match_date``/``club`` -- which
// made every row look "selected" because every field was undefined).
type ScoreboardSearchResult = ScoreboardMatchRef;

const DIVISIONS = [
  "Production Optics",
  "Production",
  "Open",
  "Standard",
  "Classic",
  "Revolver",
];

export function CreateMatch() {
  const navigate = useNavigate();
  // Scoreboard first: most matches are on it and the fetch fills stages
  // and shooters. Manual is the fallback the "unavailable" notice hands
  // the user to, and the tab for matches that were never scored there.
  const [variant, setVariant] = useState<Variant>("scoreboard");
  const [error, setError] = useState<string | null>(null);
  // A results PDF taken on the scoreboard tab: Manual setup opens filled in.
  const [imported, setImported] = useState<ResultsReport | null>(null);

  return (
    <div
      className="relative min-h-screen text-ink"
      style={{
        backgroundImage:
          "radial-gradient(1400px 600px at 50% -100px, rgba(255,45,45,0.04), transparent 60%), linear-gradient(to bottom, var(--color-bg-glow), var(--color-bg))",
        backgroundAttachment: "fixed",
      }}
    >
      <header className="sticky top-0 z-chrome border-b border-rule bg-gradient-to-b from-surface to-bg">
        <div
          aria-hidden
          className="pointer-events-none absolute inset-x-0 -bottom-px h-px"
          style={{
            background:
              "linear-gradient(to right, transparent, var(--color-led) 18%, var(--color-led) 22%, var(--color-rule-strong) 30%, var(--color-rule-strong) 70%, var(--color-led) 78%, var(--color-led) 82%, transparent)",
            opacity: 0.55,
          }}
        />
        <div className="mx-auto flex max-w-[1100px] items-center gap-6 px-8 py-3.5">
          <Brand variant="compact" />
          <div className="ml-auto" />
        </div>
        <div className="border-t border-rule bg-bg">
          <div className="mx-auto flex max-w-[1100px] items-center gap-3 px-8 py-2.5 font-mono text-[0.6875rem] uppercase tracking-[0.06em] text-subtle">
            <button
              type="button"
              // Replace, not push: /pick/new is a transient form. If we
              // pushed /pick here the back stack ends up [..., /pick,
              // /pick/new, /pick] and a later open-match (which replaces
              // top with /) leaves /pick/new lurking under /, so the
              // browser back button lands on the form instead of the
              // picker.
              onClick={() => navigate("/pick", { replace: true })}
              className="inline-flex items-center gap-1.5 text-subtle transition-colors hover:text-ink-2"
            >
              <ArrowLeft className="size-3" />
              Matches
            </button>
            <span className="text-whisper">/</span>
            <span className="font-semibold text-ink">New match</span>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-[1100px] px-8 pb-20 pt-10">
        <div className="mb-7">
          <Kicker className="mb-3">New match &middot; setup</Kicker>
          <h1 className="mb-3 font-display text-4xl font-bold uppercase leading-none tracking-tight text-ink">
            Create a match
          </h1>
          <p className="max-w-[40rem] text-[0.9375rem] text-muted">
            Scoreboard matches bring their stages and shooters. Manual setup is
            for the rest.
          </p>
        </div>

        <div
          className="mb-5 inline-flex rounded-[9px] border border-rule bg-surface-2 p-0.5"
          role="tablist"
        >
          <SourceTab
            active={variant === "scoreboard"}
            onClick={() => setVariant("scoreboard")}
          >
            <Search className="size-3.5" />
            From scoreboard
          </SourceTab>
          <SourceTab
            active={variant === "manual"}
            onClick={() => setVariant("manual")}
          >
            <Plus className="size-3.5" />
            Manual setup
          </SourceTab>
        </div>

        {error ? (
          <div className="mb-4 rounded-md border border-led/40 bg-led/10 px-3 py-2 text-sm text-led">
            {error}
          </div>
        ) : null}

        {variant === "scoreboard" ? (
          <ScoreboardVariant
            onError={setError}
            onSwitchToManual={() => {
              setImported(null);
              setVariant("manual");
            }}
            onImported={(report) => {
              setImported(report);
              setVariant("manual");
            }}
          />
        ) : (
          <ManualVariant onError={setError} imported={imported} />
        )}
      </main>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Source tab                                                                 */
/* -------------------------------------------------------------------------- */

function SourceTab({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      role="tab"
      aria-selected={active}
      onClick={onClick}
      className={cn(
        "inline-flex min-h-10 items-center gap-2 rounded-md px-4 py-2 font-display text-xs font-semibold uppercase tracking-[0.1em] transition-all",
        active
          ? "bg-ink font-bold text-bg"
          : "text-muted hover:text-ink-2",
      )}
    >
      {children}
    </button>
  );
}

/* -------------------------------------------------------------------------- */
/* Scoreboard variant                                                         */
/* -------------------------------------------------------------------------- */

function ScoreboardVariant({
  onError,
  onSwitchToManual,
  onImported,
}: {
  onError: (e: string | null) => void;
  onSwitchToManual: () => void;
  onImported: (report: ResultsReport) => void;
}) {
  const navigate = useNavigate();
  const confirm = useConfirm();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<ScoreboardSearchResult[] | null>(null);
  const [searching, setSearching] = useState(false);
  // Why the search, or the picked match, gave nothing to work with.
  const [searchProblem, setSearchProblem] = useState<GuideProblem | null>(null);
  const [pickProblem, setPickProblem] = useState<GuideProblem | null>(null);
  // Bumped by Try again on a picked match.
  const [attempt, setAttempt] = useState(0);
  const [selected, setSelected] = useState<ScoreboardSearchResult | null>(null);
  const [matchData, setMatchData] = useState<ScoreboardMatchData | null>(null);
  const [loadingRoster, setLoadingRoster] = useState(false);
  const [competitorFilter, setCompetitorFilter] = useState("");
  // competitor.id -> checked. No "me" / operator concept here -- the
  // operator running the app may be coaching and not a shooter at all
  // (see issue #350).
  const [checked, setChecked] = useState<Set<number>>(new Set());
  const [creating, setCreating] = useState(false);
  // In hosted mode the server picks the project folder
  // (``users/<user_id>/projects/<slug>/``); the picker UI is suppressed
  // because there's no useful host filesystem inside the container.
  const { mode: deploymentMode } = useDeploymentMode();
  const hostedMode = deploymentMode === "hosted";
  // Division facet -- ``null`` means "any". Selected division narrows the
  // accordion list to a single group. Squad isn't on the wire today, so
  // division does double duty as both the facet chip row and the
  // accordion grouping axis.
  const [divisionFacet, setDivisionFacet] = useState<string | null>(null);
  // Open/closed state per division accordion. Defaults are decided after
  // roster load: all open when the roster is small (<=40), all collapsed
  // otherwise so the operator scans group headers first.
  const [openDivisions, setOpenDivisions] = useState<Record<string, boolean>>({});
  const [folder, setFolder] = useState<ProjectFolderValue>({ projectFolder: null, valid: hostedMode, problem: null });
  // Hosted has no folder block; the mode can arrive after the first render.
  const folderOk = hostedMode || folder.valid;
  const step2Ref = useRef<HTMLDivElement | null>(null);

  // Scroll step 2 into view when the user picks a match (the detail
  // panel renders below the results list, which can land off-screen).
  useEffect(() => {
    if (selected && step2Ref.current) {
      step2Ref.current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [selected?.id]);

  // Auto-load the match roster when the user picks a match. Reset
  // step-2 state so re-picking a different match doesn't carry stale
  // selections.
  useEffect(() => {
    setPickProblem(null);
    if (!selected) {
      setMatchData(null);
      setChecked(new Set());
      return;
    }
    setMatchData(null);
    setChecked(new Set());
    setLoadingRoster(true);
    let cancelled = false;
    (async () => {
      try {
        const data = await api.getScoreboardMatchDataUnbound(
          selected.content_type,
          selected.id,
        );
        if (cancelled) return;
        setMatchData(data);
        setPickProblem(problemFromMatch(data));
      } catch (e) {
        if (!cancelled) {
          const problem = problemFromError(e);
          if (problem) setPickProblem(problem);
          else onError(apiErrorText(e, "Could not open that match."));
        }
      } finally {
        if (!cancelled) setLoadingRoster(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [selected?.id, selected?.content_type, attempt, onError]);

  // Re-default accordion open state when a new roster arrives. Auto-
  // collapse for rosters > 40 so the operator scans group headers first;
  // small matches stay expanded so checkboxes are immediately reachable.
  useEffect(() => {
    if (!matchData) return;
    const divisions = new Set<string>();
    for (const c of matchData.competitors) {
      divisions.add(c.division ?? "Unknown division");
    }
    const expand = matchData.competitors.length <= 40;
    const next: Record<string, boolean> = {};
    for (const d of divisions) next[d] = expand;
    setOpenDivisions(next);
    setDivisionFacet(null);
  }, [matchData]);

  // ENTER triggers a search against the unbound /api/scoreboard/search
  // endpoint. No answer and no hits both show the results PDF guide, so the
  // user has a way on without leaving the page.
  async function runSearch() {
    if (!query.trim()) {
      setResults(null);
      setSearchProblem(null);
      return;
    }
    setSearching(true);
    setSearchProblem(null);
    setSelected(null);
    onError(null);
    try {
      const found = await api.searchScoreboard(query.trim());
      setResults(found);
      if (found.length === 0) setSearchProblem({ kind: "no_hits", retryAfter: null });
    } catch (e) {
      setResults(null);
      // Search has no match to be refused: a 404 here is Scoreboard failing.
      const problem = problemFromError(e);
      if (problem) setSearchProblem({ ...problem, kind: "down" });
      else onError(apiErrorText(e, "Could not search."));
    } finally {
      setSearching(false);
    }
  }

  /** Read a results PDF; resolves to why it was refused, or null. */
  async function takePdf(file: File): Promise<string | null> {
    let report: ResultsReport;
    try {
      report = await api.importResultsPdf(file);
    } catch (e) {
      return pdfErrorText(e);
    }
    if (selected && !sameMatchName(selected.name, report.match_name)) {
      const answer = await confirm({
        title: "Use this PDF?",
        body: `You picked ${selected.name}. The PDF is from ${report.match_name}.`,
        confirmLabel: "Use it",
        cancelLabel: "Choose another file",
        destructive: false,
      });
      if (!answer.confirmed) return null;
    }
    onImported(report);
    return null;
  }

  function toggleChecked(id: number) {
    setChecked((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  const competitors = matchData?.competitors ?? [];
  const filteredCompetitors = useMemo(() => {
    const q = competitorFilter.trim().toLowerCase();
    return competitors.filter((c) => {
      if (divisionFacet && (c.division ?? "Unknown division") !== divisionFacet) {
        return false;
      }
      if (!q) return true;
      const hay = `${c.name} ${c.club ?? ""} ${c.division ?? ""}`.toLowerCase();
      return hay.includes(q);
    });
  }, [competitors, competitorFilter, divisionFacet]);

  // Distinct divisions in roster order. Used by the facet chip row to
  // surface the meaningful categories without us having to predict them.
  // ``count`` is total roster size in that division (not the filtered
  // count) so the chip badge stays stable while the operator types.
  const divisionFacets = useMemo(() => {
    const counts = new Map<string, number>();
    for (const c of competitors) {
      const d = c.division ?? "Unknown division";
      counts.set(d, (counts.get(d) ?? 0) + 1);
    }
    return Array.from(counts.entries()).map(([division, count]) => ({
      division,
      count,
    }));
  }, [competitors]);

  // Group the *filtered* roster by division so the accordion bodies
  // shrink as the operator types into the search box. When the active
  // facet narrows to a single division this is just one group.
  const groupedFiltered = useMemo(() => {
    const groups = new Map<string, ScoreboardMatchCompetitor[]>();
    for (const c of filteredCompetitors) {
      const d = c.division ?? "Unknown division";
      const arr = groups.get(d) ?? [];
      arr.push(c);
      groups.set(d, arr);
    }
    return Array.from(groups.entries());
  }, [filteredCompetitors]);

  const blocker = createBlocker({
    name: selected?.name ?? "",
    // The stages come with the scoreboard match; there are none to add here.
    stageCount: 1,
    shooterCount: checked.size,
    folderProblem: folderOk ? null : folder.problem,
  });

  const canCreate =
    !!selected &&
    !!matchData &&
    checked.size > 0 &&
    folderOk &&
    !creating;

  async function create() {
    if (!selected || !matchData) return;
    const picks: CreateMatchCompetitorPick[] = [];
    for (const c of matchData.competitors) {
      if (!checked.has(c.id)) continue;
      picks.push({
        name: c.name,
        division: c.division,
        selected_shooter_id: c.shooterId,
        selected_competitor_id: c.id,
      });
    }
    if (picks.length === 0) {
      onError("Pick at least one shooter to add.");
      return;
    }
    setCreating(true);
    onError(null);
    try {
      const health = await api.createMatchFromScoreboard({
        // Hosted mode: server picks the path; the SPA doesn't have a
        // useful host filesystem to point at. See #425.
        project_folder: hostedMode ? null : folder.projectFolder,
        name: selected.name,
        match_id: selected.id,
        content_type: selected.content_type,
        competitors: picks,
      });
      // Use the match_id from the create response so we land on the
      // canonical /match/:matchId/ route. Navigating to "/" would just
      // fall through the catch-all to /pick.
      navigate(health.match_id ? `/match/${health.match_id}/` : "/pick", {
        replace: true,
      });
    } catch (e) {
      setCreating(false);
      onError(apiErrorText(e, "Could not create the match."));
    }
  }

  return (
    <div className="overflow-hidden rounded-2xl border border-rule-strong bg-gradient-to-b from-surface to-surface-2 shadow-[inset_0_1px_0_rgba(255,255,255,0.03),0_24px_48px_-24px_rgba(0,0,0,0.7)]">
      {/* Step 1: locate */}
      <Section eyebrow="01 Locate match" title="Find the match on scoreboard.urdr.dev">
        <p className="-mt-1 mb-4 max-w-xl text-[0.8125rem] text-muted">
          Search by name, club or date. Level II and up by default.
        </p>

        <label
          className="flex min-h-11 items-center gap-2.5 rounded-lg border border-rule bg-surface-3 px-3.5 py-2.5 transition-colors focus-within:border-led focus-within:bg-bg-glow focus-within:shadow-[0_0_0_3px_var(--color-led-tint)]"
        >
          <Search aria-hidden className="size-4 text-subtle" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                void runSearch();
              }
            }}
            placeholder="Search matches... (Enter to search)"
            className="flex-1 bg-transparent text-sm text-ink outline-none placeholder:text-subtle"
          />
        </label>

        {searching && (
          <p role="status" className="mt-4 text-md text-muted">
            Searching...
          </p>
        )}

        {searchProblem && (
          <div className="mt-5">
            <ResultsPdfGuide
              problem={searchProblem}
              match={null}
              onRetry={() => void runSearch()}
              onFile={takePdf}
              onManual={onSwitchToManual}
            />
          </div>
        )}

        {results !== null && results.length > 0 && (
          <div className="mt-4">
            <div className="mb-3 flex items-center justify-between font-mono text-[0.6875rem] uppercase tracking-[0.08em] text-subtle">
              <span>
                <b className="font-bold text-ink-2">{results.length}</b>{" "}
                matches found
              </span>
              <span className="text-subtle">
                Level II and above &middot;{" "}
                <button type="button" className="text-led hover:text-led-soft">
                  include club matches
                </button>
              </span>
            </div>

            <div className="overflow-hidden rounded-[10px] border border-rule bg-bg-glow">
              {results.map((r) => (
                <ResultRow
                  key={`${r.content_type}-${r.id}`}
                  result={r}
                  selected={
                    selected?.id === r.id &&
                    selected?.content_type === r.content_type
                  }
                  onSelect={() => setSelected(r)}
                />
              ))}
            </div>
          </div>
        )}

      </Section>

      {selected && pickProblem && (
        <div ref={step2Ref}>
          <Section eyebrow={`02 ${selected.name}`}>
            <ResultsPdfGuide
              problem={pickProblem}
              match={{ contentType: selected.content_type, id: selected.id }}
              takeFocus
              onRetry={() => setAttempt((n) => n + 1)}
              onFile={takePdf}
              onManual={onSwitchToManual}
            />
          </Section>
        </div>
      )}

      {selected && !pickProblem && (
        <div ref={step2Ref}>
          <Section
            eyebrow="02 Pick shooters"
            title={`Add shooters from ${selected.name}`}
          >
            <p className="-mt-1 mb-4 max-w-2xl text-[0.8125rem] text-muted">
              Tick everyone you filmed. Their stage times come with them.
            </p>

            <label className="flex min-h-10 items-center gap-2.5 rounded-lg border border-rule bg-surface-3 px-3.5 py-2 transition-colors focus-within:border-led focus-within:bg-bg-glow focus-within:shadow-[0_0_0_3px_var(--color-led-tint)]">
              <Search aria-hidden className="size-4 text-subtle" />
              <input
                type="text"
                value={competitorFilter}
                onChange={(e) => setCompetitorFilter(e.target.value)}
                placeholder="Filter by name, club, or division..."
                className="flex-1 bg-transparent text-sm text-ink outline-none placeholder:text-subtle"
              />
              {competitorFilter && (
                <button
                  type="button"
                  onClick={() => setCompetitorFilter("")}
                  className="rounded p-0.5 text-subtle hover:bg-surface-2 hover:text-ink"
                  aria-label="Clear filter"
                >
                  <X className="size-3.5" />
                </button>
              )}
            </label>

            {/* Division facets. A single ``All`` chip plus one chip per
                division. Clicking a division narrows the accordion list
                to that one group; clicking the active chip (or All)
                clears the facet. */}
            {divisionFacets.length > 1 && (
              <div className="mt-3 flex flex-wrap items-center gap-1.5">
                <FacetChip
                  active={divisionFacet == null}
                  onClick={() => setDivisionFacet(null)}
                  count={competitors.length}
                >
                  All
                </FacetChip>
                {divisionFacets.map((f) => (
                  <FacetChip
                    key={f.division}
                    active={divisionFacet === f.division}
                    onClick={() =>
                      setDivisionFacet(
                        divisionFacet === f.division ? null : f.division,
                      )
                    }
                    count={f.count}
                  >
                    {f.division}
                  </FacetChip>
                ))}
              </div>
            )}

            <div className="mt-3 flex items-center justify-between font-mono text-[0.6875rem] uppercase tracking-[0.08em] text-subtle">
              <span>
                {loadingRoster ? (
                  <span>Loading roster...</span>
                ) : (
                  <>
                    <b className="font-bold text-ink-2">{checked.size}</b> of{" "}
                    {competitors.length} selected
                  </>
                )}
              </span>
              {competitors.length > 0 && (
                <span>
                  {filteredCompetitors.length === competitors.length
                    ? `${competitors.length} shooters`
                    : `${filteredCompetitors.length} shown · ${competitors.length} total`}
                </span>
              )}
            </div>

            <div className="mt-2 max-h-96 overflow-y-auto rounded-[10px] border border-rule bg-bg-glow">
              {loadingRoster ? (
                <div className="px-4 py-8 text-center font-mono text-xs uppercase tracking-[0.08em] text-muted">
                  Loading roster from scoreboard...
                </div>
              ) : filteredCompetitors.length === 0 ? (
                <div className="px-4 py-8 text-center font-mono text-xs uppercase tracking-[0.08em] text-muted">
                  {competitors.length === 0
                    ? "No competitors on this match yet."
                    : "No shooters match that filter."}
                </div>
              ) : (
                groupedFiltered.map(([division, rows]) => {
                  const selectedInGroup = rows.filter((c) =>
                    checked.has(c.id),
                  ).length;
                  const open = openDivisions[division] ?? true;
                  return (
                    <DivisionAccordion
                      key={division}
                      division={division}
                      count={rows.length}
                      selected={selectedInGroup}
                      open={open}
                      onToggle={() =>
                        setOpenDivisions((prev) => ({
                          ...prev,
                          [division]: !open,
                        }))
                      }
                      onSelectAll={() => {
                        setChecked((prev) => {
                          const next = new Set(prev);
                          for (const c of rows) next.add(c.id);
                          return next;
                        });
                      }}
                      onClear={() => {
                        setChecked((prev) => {
                          const next = new Set(prev);
                          for (const c of rows) next.delete(c.id);
                          return next;
                        });
                      }}
                    >
                      {open
                        ? rows.map((c) => (
                            <CompetitorRow
                              key={c.id}
                              competitor={c}
                              checked={checked.has(c.id)}
                              onToggle={() => toggleChecked(c.id)}
                            />
                          ))
                        : null}
                    </DivisionAccordion>
                  );
                })
              )}
            </div>

            {/* Sticky selection footer. Lives in normal flow but
                ``position: sticky`` so it pins to the viewport bottom
                while the operator scrolls section 02. The Create
                button is rendered at the bottom of the form, but the
                running tally is more useful next to the list. */}
            <div className="sticky bottom-3 z-10 mt-3 flex items-center justify-between rounded-lg border border-rule-strong bg-surface/95 px-4 py-2.5 font-mono text-[0.6875rem] uppercase tracking-[0.08em] text-ink-2 backdrop-blur">
              <span>
                <b
                  className={cn(
                    "font-bold",
                    checked.size > 0 ? "text-led-text" : "text-muted",
                  )}
                >
                  {checked.size}
                </b>{" "}
                of {competitors.length} selected
              </span>
              {checked.size > 0 && (
                <button
                  type="button"
                  onClick={() => setChecked(new Set())}
                  className="text-subtle transition-colors hover:text-ink-2"
                >
                  Clear selection
                </button>
              )}
            </div>
          </Section>

          {!hostedMode && (
            <Section eyebrow="03 Project folder" title="Where to save this match">
              <ProjectFolderField hostedMode={hostedMode} matchName={selected.name} onChange={setFolder} />
            </Section>
          )}

          <Section eyebrow="Preview">
            <div className="flex flex-wrap items-center gap-3.5 rounded-[10px] border border-done bg-gradient-to-r from-done/10 to-done/[0.02] px-4 py-3 font-mono text-xs uppercase tracking-[0.06em] text-ink-2">
              <span className="inline-flex size-6 items-center justify-center rounded-full bg-done text-bg shadow-[0_0_10px_var(--color-done-glow)]">
                <Check className="size-3.5" strokeWidth={3} />
              </span>
              <span>
                {canCreate ? (
                  <>
                    Ready to create &middot;{" "}
                    <b className="font-bold text-done">{checked.size}</b>{" "}
                    shooter{checked.size === 1 ? "" : "s"}
                  </>
                ) : (
                  <span className="text-muted">
                    Pick at least one shooter above.
                  </span>
                )}
              </span>
            </div>
          </Section>

          <FooterActions
            onCancel={() => navigate("/pick", { replace: true })}
            blocker={creating || !matchData ? null : blocker}
            primary={
              <Button
                type="button"
                variant="primary"
                onClick={() => void create()}
                disabled={!canCreate}
              >
                <span>{creating ? "Creating..." : "Create match"}</span>
                <ArrowRight className="size-3.5" />
              </Button>
            }
          />
        </div>
      )}

    </div>
  );
}

function FacetChip({
  active,
  count,
  onClick,
  children,
}: {
  active: boolean;
  count: number;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 font-display text-[0.6875rem] font-bold uppercase tracking-[0.06em] transition-colors",
        active
          ? "border-led bg-led-tint text-led-text"
          : "border-rule bg-surface-3 text-ink-2 hover:border-rule-strong hover:bg-surface-2",
      )}
    >
      <span>{children}</span>
      <span
        className={cn(
          "font-mono text-[0.625rem] tabular-nums",
          active ? "text-led-text" : "text-muted",
        )}
      >
        {count}
      </span>
    </button>
  );
}

function DivisionAccordion({
  division,
  count,
  selected,
  open,
  onToggle,
  onSelectAll,
  onClear,
  children,
}: {
  division: string;
  count: number;
  selected: number;
  open: boolean;
  onToggle: () => void;
  onSelectAll: () => void;
  onClear: () => void;
  children: React.ReactNode;
}) {
  const allSelected = selected > 0 && selected === count;
  return (
    <div className="border-b border-rule last:border-b-0">
      <div className="flex items-center gap-2 bg-surface-2 px-3 py-2">
        <button
          type="button"
          onClick={onToggle}
          aria-expanded={open}
          className="flex flex-1 items-center gap-2 text-left transition-colors hover:text-ink"
        >
          <ChevronDown
            aria-hidden
            className={cn(
              "size-3.5 shrink-0 text-subtle transition-transform",
              open ? "rotate-0" : "-rotate-90",
            )}
          />
          <span className="font-display text-[0.6875rem] font-bold uppercase tracking-[0.08em] text-ink">
            {division}
          </span>
          <span className="font-mono text-[0.625rem] tabular-nums text-muted">
            {selected > 0 ? `${selected}/${count}` : count}
          </span>
        </button>
        <button
          type="button"
          onClick={allSelected ? onClear : onSelectAll}
          className="rounded border border-rule bg-surface-3 px-2 py-0.5 font-mono text-[0.625rem] uppercase tracking-[0.08em] text-ink-2 transition-colors hover:border-rule-strong hover:text-ink"
        >
          {allSelected ? "Clear" : "All"}
        </button>
      </div>
      {open ? children : null}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Manual variant                                                             */
/* -------------------------------------------------------------------------- */

interface TypedShooter {
  name: string;
  division: string;
}

const FIRST_STAGE: CreateMatchStageDraft = { stage_number: 1, stage_name: "Stage 1", expected_rounds: 12 };

function ManualVariant({
  onError,
  imported,
}: {
  onError: (e: string | null) => void;
  /** A report already read on the scoreboard tab. */
  imported: ResultsReport | null;
}) {
  const navigate = useNavigate();
  const confirm = useConfirm();
  const { mode: deploymentMode } = useDeploymentMode();
  const hostedMode = deploymentMode === "hosted";
  const today = new Date().toISOString().slice(0, 10);
  const [name, setName] = useState(imported?.match_name ?? "");
  const [matchDate, setMatchDate] = useState(imported?.match_date ?? today);
  const [folder, setFolder] = useState<ProjectFolderValue>({ projectFolder: null, valid: hostedMode, problem: null });
  const [stages, setStages] = useState<CreateMatchStageDraft[]>(() =>
    imported ? stagesFromReport(imported) : [FIRST_STAGE],
  );
  // An imported results report: its competitors are picked by number.
  const [report, setReport] = useState<ResultsReport | null>(imported);
  const [picked, setPicked] = useState<Set<number>>(new Set());
  const [typed, setTyped] = useState<TypedShooter[]>(imported ? [] : [{ name: "", division: DIVISIONS[0] }]);
  const [showGuide, setShowGuide] = useState(false);
  const shootersRef = useRef<HTMLDivElement | null>(null);
  const [ownName, setOwnName] = useState<string | null>(null);
  const [importing, setImporting] = useState(false);
  const [creating, setCreating] = useState(false);
  const fileRef = useRef<HTMLInputElement | null>(null);
  // Hosted has no folder block; the mode can arrive after the first render.
  const folderOk = hostedMode || folder.valid;
  // Whether the user has ticked or unticked anyone since the import.
  const pickedByHand = useRef(false);

  // The saved scoreboard name, so the user's own row leads the imported
  // list ticked. Best effort: without it nobody is preselected.
  useEffect(() => {
    let cancelled = false;
    api
      .getScoreboardIdentity()
      .then((identity) => {
        if (!cancelled) setOwnName(identity?.display_name ?? null);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, []);

  // Coming from the scoreboard tab with a PDF, what is left is who was filmed.
  useEffect(() => {
    if (!imported) return;
    shootersRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    shootersRef.current?.focus({ preventScroll: true });
  }, [imported]);

  const totalExpected = useMemo(
    () => stages.reduce((sum, s) => sum + (Number(s.expected_rounds) || 0), 0),
    [stages],
  );
  const listed = useMemo(() => (report ? orderCompetitors(report, ownName) : []), [report, ownName]);
  const typedNamed = typed.filter((t) => t.name.trim());
  const shooterCount = picked.size + typedNamed.length;
  const blocker = createBlocker({
    name,
    stageCount: stages.length,
    shooterCount,
    folderProblem: folderOk ? null : folder.problem,
  });

  function updateStage(index: number, patch: Partial<CreateMatchStageDraft>) {
    setStages((prev) => prev.map((s, i) => (i === index ? { ...s, ...patch } : s)));
  }

  function addStage() {
    setStages((prev) => {
      const next = Math.max(0, ...prev.map((s) => s.stage_number)) + 1;
      return [...prev, { stage_number: next, stage_name: `Stage ${next}`, expected_rounds: 12 }];
    });
  }

  function removeStage(index: number) {
    setStages((prev) => {
      const rest = prev.filter((_, i) => i !== index);
      // Imported results name stages by number, so those numbers stay.
      return report ? rest : rest.map((s, i) => ({ ...s, stage_number: i + 1 }));
    });
  }

  async function importPdf(file: File) {
    const filled =
      report !== null || stages.length > 1 || stages[0]?.stage_name !== FIRST_STAGE.stage_name || name.trim() !== "";
    if (filled) {
      const answer = await confirm({
        title: "Replace what you filled in?",
        body: "The match name, date and stages are replaced by the ones in the PDF. Shooters you typed stay.",
        confirmLabel: "Replace",
        destructive: false,
      });
      if (!answer.confirmed) return;
    }
    setImporting(true);
    onError(null);
    try {
      const next = await api.importResultsPdf(file);
      setReport(next);
      setName(next.match_name);
      if (next.match_date) setMatchDate(next.match_date);
      setStages(stagesFromReport(next));
      pickedByHand.current = false;
      setTyped((prev) => prev.filter((t) => t.name.trim()));
    } catch (e) {
      onError(pdfErrorText(e));
    } finally {
      setImporting(false);
    }
  }

  // The saved name can arrive after the import: tick the user's rows then,
  // unless they have already chosen for themselves.
  useEffect(() => {
    if (report && !pickedByHand.current) setPicked(new Set(ownNumbers(report, ownName)));
  }, [report, ownName]);

  function togglePicked(number: number) {
    pickedByHand.current = true;
    setPicked((prev) => {
      const next = new Set(prev);
      if (next.has(number)) next.delete(number);
      else next.add(number);
      return next;
    });
  }

  async function submit() {
    if (!name.trim() || shooterCount === 0 || stages.length === 0 || !folderOk) return;
    setCreating(true);
    onError(null);
    try {
      const health = await api.createMatchManual({
        name: name.trim(),
        // Hosted mode: server picks the path; see #425.
        project_folder: hostedMode ? null : folder.projectFolder,
        match_date: matchDate || null,
        stages: stages.map((s) => ({
          stage_number: s.stage_number,
          stage_name: s.stage_name.trim() || `Stage ${s.stage_number}`,
          expected_rounds: s.expected_rounds ?? null,
        })),
        shooters: [
          ...(report
            ? toShooters(
                report,
                picked,
                stages.map((s) => s.stage_number),
              )
            : []),
          ...typedNamed.map((t) => ({ name: t.name.trim(), division: t.division })),
        ],
      });
      navigate(health.match_id ? `/match/${health.match_id}/` : "/pick", {
        replace: true,
      });
    } catch (e) {
      setCreating(false);
      onError(apiErrorText(e, "Could not create the match."));
    }
  }

  const stageGrid = { gridTemplateColumns: "48px 1fr 130px 36px" };
  return (
    <div className="overflow-hidden rounded-2xl border border-rule-strong bg-gradient-to-b from-surface to-surface-2 shadow-[inset_0_1px_0_rgba(255,255,255,0.03),0_24px_48px_-24px_rgba(0,0,0,0.7)]">
      <Section eyebrow="01 Match details" title="Name and date">
        <div className="-mt-1 mb-5 flex flex-wrap items-center gap-x-4 gap-y-2 rounded-lg border border-rule bg-surface-3 px-4 py-3">
          <Button type="button" onClick={() => fileRef.current?.click()} disabled={importing}>
            <FileUp />
            {importing ? "Reading..." : "Import results PDF"}
          </Button>
          <p className="min-w-0 flex-1 text-[0.8125rem] text-muted">
            {report
              ? `Read ${report.stages.length} stages and ${report.competitors.length} shooters. Check them below.`
              : "The results PDF from Shoot'n Score It fills in everything below."}
          </p>
          <Button type="button" variant="ghost" aria-expanded={showGuide} onClick={() => setShowGuide((v) => !v)}>
            Where do I find it?
          </Button>
          <input
            ref={fileRef}
            type="file"
            accept="application/pdf,.pdf"
            aria-label="Results PDF"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              // Cleared so picking the same file again fires a change.
              e.target.value = "";
              if (file) void importPdf(file);
            }}
          />
        </div>
        {showGuide && (
          <div className="mb-5">
            <ResultsPdfGuide problem={null} match={null} />
          </div>
        )}
        <div className="grid gap-x-5 gap-y-4 sm:grid-cols-2">
          <FormField label="Match name" required>
            <TextInput value={name} onChange={setName} placeholder="Bromma club night, draw drills" />
          </FormField>
          <FormField label="Date" required>
            <TextInput value={matchDate} onChange={setMatchDate} type="date" mono />
          </FormField>
        </div>
      </Section>

      <Section eyebrow="02 Stages" title="One row per stage">
        <p className="-mt-1 mb-4 text-[0.8125rem] text-muted">
          {report
            ? "Expected shots come from each stage's maximum points. Fix any that are off."
            : "Expected shots guide shot detection."}
        </p>

        <div className="overflow-hidden rounded-xl border border-rule bg-bg-glow">
          <div
            className="grid items-center gap-3.5 border-b border-rule bg-surface-2 px-4 py-2.5 font-mono text-[0.5625rem] font-bold uppercase tracking-[0.18em] text-subtle"
            style={stageGrid}
          >
            <span>#</span>
            <span>Name</span>
            <span className="text-right">Expected shots</span>
            <span />
          </div>
          {stages.map((s, i) => (
            <div
              key={s.stage_number}
              className="grid items-center gap-3.5 border-b border-rule px-4 py-2.5 last:border-b-0"
              style={stageGrid}
            >
              <span className="inline-flex h-8 w-9 items-center justify-center rounded-md border border-rule-strong bg-surface-3 font-mono text-xs font-bold tabular-nums text-ink">
                {String(s.stage_number).padStart(2, "0")}
              </span>
              <TextInput
                value={s.stage_name}
                onChange={(v) => updateStage(i, { stage_name: v })}
                placeholder={`Stage ${s.stage_number}`}
                compact
              />
              <TextInput
                value={String(s.expected_rounds ?? "")}
                onChange={(v) =>
                  updateStage(i, {
                    expected_rounds: v === "" ? null : Number(v),
                  })
                }
                placeholder="12"
                compact
                mono
                type="number"
                alignRight
              />
              <button
                type="button"
                onClick={() => removeStage(i)}
                aria-label="Remove stage"
                className="inline-flex size-7 items-center justify-center rounded-md text-subtle transition-colors hover:bg-led/10 hover:text-led"
              >
                <X className="size-3.5" />
              </button>
            </div>
          ))}
          <div className="flex items-center justify-between bg-surface-2 px-4 py-2.5 font-mono text-[0.6875rem] uppercase tracking-[0.08em] text-muted">
            <span>
              <b className="font-bold text-ink">{stages.length} stages</b> &middot;{" "}
              <b className="font-bold text-ink">{totalExpected}</b> expected shots total
            </span>
            <button
              type="button"
              onClick={addStage}
              className="inline-flex items-center gap-1.5 rounded-md border border-dashed border-rule-strong px-3 py-1.5 font-display text-[0.6875rem] font-semibold uppercase tracking-[0.1em] text-led transition-colors hover:border-led hover:bg-led/10"
            >
              <Plus className="size-3" />
              Add stage
            </button>
          </div>
        </div>
      </Section>

      <div ref={shootersRef} tabIndex={-1} role="group" aria-label="Shooters" className="outline-none">
      <Section eyebrow="03 Shooters" title={report ? "Pick the shooters" : "Add a shooter"}>
        <p className="-mt-1 mb-4 text-[0.8125rem] text-muted">
          {report
            ? "Tick everyone you filmed. Their stage times and scores come with them."
            : "Add more later on the Footage page."}
        </p>
        {report && <ImportedShooterList competitors={listed} picked={picked} onToggle={togglePicked} />}
        <div className={cn("flex flex-col gap-3", report && typed.length > 0 && "mt-4")}>
          {typed.map((t, i) => (
            <div key={i} className="grid items-end gap-x-5 gap-y-3 sm:grid-cols-[1fr_1fr_36px]">
              <FormField label="Shooter name" required={!report && i === 0}>
                <TextInput
                  value={t.name}
                  onChange={(v) => setTyped((prev) => prev.map((x, j) => (j === i ? { ...x, name: v } : x)))}
                  placeholder="Full name"
                />
              </FormField>
              <FormField label="Division">
                <Select
                  value={t.division}
                  onChange={(v) => setTyped((prev) => prev.map((x, j) => (j === i ? { ...x, division: v } : x)))}
                  options={DIVISIONS}
                />
              </FormField>
              {(report || typed.length > 1) && (
                <button
                  type="button"
                  onClick={() => setTyped((prev) => prev.filter((_, j) => j !== i))}
                  aria-label="Remove shooter"
                  className="mb-1.5 inline-flex size-7 items-center justify-center rounded-md text-subtle transition-colors hover:bg-led/10 hover:text-led"
                >
                  <X className="size-3.5" />
                </button>
              )}
            </div>
          ))}
        </div>
        <Button
          type="button"
          size="sm"
          className="mt-4"
          onClick={() => setTyped((prev) => [...prev, { name: "", division: DIVISIONS[0] }])}
        >
          <Plus />
          {report ? "Add a shooter by hand" : "Add shooter"}
        </Button>
      </Section>
      </div>

      {!hostedMode && (
        <Section eyebrow="04 Project folder" title="Where to save this match">
          <ProjectFolderField hostedMode={hostedMode} matchName={name} onChange={setFolder} />
        </Section>
      )}

      <FooterActions
        onCancel={() => navigate("/pick", { replace: true })}
        blocker={creating ? null : blocker}
        primary={
          <Button
            type="button"
            variant="primary"
            onClick={() => void submit()}
            disabled={creating || !name.trim() || !folderOk || shooterCount === 0 || stages.length === 0}
          >
            <span>{creating ? "Creating..." : "Create match"}</span>
            <ArrowRight className="size-3.5" />
          </Button>
        }
      />
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Shared bits                                                                */
/* -------------------------------------------------------------------------- */

function Section({
  eyebrow,
  title,
  children,
}: {
  eyebrow: string;
  title?: string;
  children: React.ReactNode;
}) {
  // Eyebrow is structural ("01 Locate match"), not a stepper. The kicker
  // colour is muted subtle so it reads as "section number" rather than
  // "step indicator" -- the page used to render the LED-red "Step 1"
  // / "Step 2" / "Step 3" stepper which implied an enforced order the
  // form doesn't actually require.
  return (
    <div className="border-b border-rule px-7 py-6 last:border-b-0">
      <div className="mb-2 font-mono text-[0.5625rem] font-bold uppercase tracking-[0.2em] text-subtle">
        {eyebrow}
      </div>
      {title && (
        <h2 className="mb-1.5 font-display text-[1.0625rem] font-bold uppercase tracking-tight text-ink">
          {title}
        </h2>
      )}
      {children}
    </div>
  );
}

function FormField({
  label,
  required,
  children,
}: {
  label: string;
  required?: boolean;
  children: React.ReactNode;
}) {
  return (
    <div className="flex flex-col gap-2">
      <label className="font-mono text-[0.6875rem] font-semibold uppercase tracking-[0.08em] text-muted">
        {label}
        {required && <span className="ml-1 text-led">*</span>}
      </label>
      {children}
    </div>
  );
}

function TextInput({
  value,
  onChange,
  placeholder,
  type = "text",
  mono = false,
  compact = false,
  alignRight = false,
}: {
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
  type?: string;
  mono?: boolean;
  compact?: boolean;
  alignRight?: boolean;
}) {
  return (
    <input
      type={type}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      placeholder={placeholder}
      className={cn(
        "w-full rounded-lg border border-rule bg-surface-3 text-ink outline-none transition-all",
        "focus:border-led focus:bg-bg-glow focus:shadow-[0_0_0_3px_var(--color-led-tint)]",
        compact ? "px-3 py-2 text-[0.8125rem]" : "px-3.5 py-2.5 text-sm",
        mono && "font-mono tabular-nums",
        alignRight && "text-right",
      )}
    />
  );
}

function Select({
  value,
  onChange,
  options,
  compact = false,
}: {
  value: string;
  onChange: (v: string) => void;
  options: string[];
  compact?: boolean;
}) {
  return (
    <div className="relative">
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className={cn(
          "w-full appearance-none rounded-lg border border-rule bg-surface-3 pr-8 text-ink outline-none transition-all",
          "focus:border-led focus:bg-bg-glow focus:shadow-[0_0_0_3px_var(--color-led-tint)]",
          compact ? "px-3 py-2 text-[0.8125rem]" : "px-3.5 py-2.5 text-sm",
        )}
      >
        {options.map((opt) => (
          <option key={opt} value={opt}>
            {opt}
          </option>
        ))}
      </select>
      <ChevronDown
        aria-hidden
        className="pointer-events-none absolute right-3 top-1/2 size-3.5 -translate-y-1/2 text-muted"
      />
    </div>
  );
}

function FooterActions({
  onCancel,
  blocker,
  primary,
}: {
  onCancel: () => void;
  /** Why the primary action is disabled. */
  blocker: string | null;
  primary: React.ReactNode;
}) {
  return (
    <div className="flex items-center justify-between border-t border-rule bg-surface px-7 py-5">
      <Button type="button" variant="ghost" onClick={onCancel}>
        Cancel
      </Button>
      <div className="flex min-w-0 items-center gap-3.5">
        {blocker && (
          <p role="status" className="text-right text-[0.8125rem] text-ink-2">
            {blocker}
          </p>
        )}
        <div className="shrink-0">{primary}</div>
      </div>
    </div>
  );
}
