/**
 * Export (/match/:id/export/:slug) -- spec 2026-09-13 s4.8.
 *
 * Mode / stages / options / summary, on the primitives. The output mode
 * is one segmented control: Timeline (FCPXML + CSV + report), Trims only
 * (one lossless cut per stage) and, on a multi-shooter match, Compare
 * grid (every shooter beep-aligned into one MP4 -- what the slug-less
 * Match export page used to do on its own). The stage picker is a table
 * where every stage that cannot export says why in one line and offers
 * the fix; the ladder lives in lib/exportPlan.ts, and hosted copy never
 * names a drive. The summary rail carries the page's one primary and,
 * in its footer, Reclaim space. Deleting a match lives on the Matches row.
 *
 * Mounted under <MatchShell />, so the chrome is shared with the other
 * match pages. Data plumbing (overview + project + runs load, the three
 * submit paths, the cleanup dialog reload) is unchanged from the
 * pre-restructure page.
 */

import { gradeTiles } from "@/lib/grades";
import { GRID_MUSIC, chosenTrack, musicBed } from "@/lib/music";
import { useGrades } from "@/lib/useGrades";
import { useMusic } from "@/lib/useMusic";
import { Download, ExternalLink } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Navigate, useOutletContext, useParams, useSearchParams } from "react-router-dom";

import { CleanupDialog } from "@/components/CleanupDialog";
import { DesktopGate } from "@/components/DesktopOnlyNotice";
import { DesktopCommandLine } from "@/components/desktop/DesktopCommandLine";
import { CutGroup } from "@/components/export/CutGroup";
import { DetailsGroup } from "@/components/export/DetailsGroup";
import { ExportHistory } from "@/components/export/ExportHistory";
import { ExportProgress } from "@/components/export/ExportProgress";
import { ExportWarnings } from "@/components/export/ExportWarnings";
import { LookGroup } from "@/components/export/LookGroup";
import { MusicGroup } from "@/components/export/MusicGroup";
import { LookHealth } from "@/components/export/LookHealth";
import { OutputGroup } from "@/components/export/OutputGroup";
import { PresetRow } from "@/components/export/PresetRow";
import { PreviewPane } from "@/components/export/PreviewPane";
import { SavePresetSheet } from "@/components/export/SavePresetSheet";
import { Section } from "@/components/export/Section";
import { StageTable } from "@/components/export/StageTable";
import type { MatchShellOutletContext } from "@/components/match/MatchShell";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/Label";
import { PageHeader } from "@/components/ui/PageHeader";
import { Segmented } from "@/components/ui/Segmented";
import { useConfirm } from "@/components/useConfirm";
import {
  api,
  capabilityDenied,
  errorLine,
  READ_ONLY_MIRROR_MESSAGE,
  type ErrorLine,
  type CompareGridResult,
  type ExportOverview,
  type ExportPreset,
  type ExportRun,
  type Job,
  type MatchExportResult,
  type MatchProject,
  type YouTubeSettings,
} from "@/lib/api";
import { cameraChoices, camsSummary, syncedSecondaryCount } from "@/lib/camOptions";
import { mountLabel } from "@/lib/shareCameras";
import { commandTitle, renderPresenceLine, rendersOnDesktop } from "@/lib/desktopCommands";
import { rowUploadOptions } from "@/lib/youtubeRows";
import { exportLimitRunning, limitReached } from "@/lib/exportProgress";
import { matchHref } from "@/lib/matchHref";
import { useActiveExports } from "@/lib/useActiveExports";
import { hostedDownloads as buildHostedDownloads } from "@/lib/exportDownloads";
import type { LookFocus } from "@/lib/exportPreview";
import {
  applyBody,
  DEFAULT_EXPORT_SETTINGS,
  groupSummary,
  isDirty,
  lastMatchFormat,
  loadLastUsed,
  NEW_PRESET_ID,
  rendersAsDesktopRequest,
  saveLastUsed,
  settingsToBody,
  startingPreset,
  type ExportSettings,
  type PresetContext,
  type SettingsGroup,
} from "@/lib/exportPresets";
import {
  estimateDuration,
  exportRows,
  formatDuration,
  summaryLines,
  type ExportMode,
  type FixTarget,
} from "@/lib/exportPlan";
import { useDeploymentMode } from "@/lib/features";
import { requestLook, transitionLabel } from "@/lib/looks";
import { DEFAULT_OVERLAY_STYLE, overlayStyleLabel, visibleOverlayStyle } from "@/lib/overlayStyle";
import { refreshLooks, useLooks } from "@/lib/useLooks";
import { useMatchHref } from "@/lib/matchHref";
import { ReelPanel } from "@/components/export/ReelPanel";
import { useDesktopCommands } from "@/lib/useDesktopCommands";
import { type RendererState, useRenderer } from "@/lib/useRenderer";
import { visibleTransitionKind } from "@/lib/lookGallery";
import { describeRenderOptions, renderOptionsSeconds, type OutputFormat } from "@/lib/renderOptions";
import { cn } from "@/lib/utils";
import {
  buildCompareGridPayload,
  gridFreeCells,
  buildMatchExportPayload,
  CANVAS_CHOICES,
  summarizeGridResult,
} from "@/pages/matchExportModel";

/** What ``ui/match_exports.py`` names the timeline file per format. */
const BUNDLE_EXTENSION: Record<OutputFormat, string> = { fcpxml: ".fcpxml", fcp7xml: ".xml", mp4: ".mp4" };

/** The Export route: phones get the desktop-only notice, except on a
 *  desktop-synced match, where the page is the request the phone sends
 *  to the desktop. */
export function ExportRoute() {
  const { mode } = useDeploymentMode();
  const ctx = useOutletContext<MatchShellOutletContext | undefined>();
  return (
    <DesktopGate screen="Export" allowOnMobile={rendersOnDesktop(mode === "hosted", ctx?.origin, ctx?.capabilities)}>
      <Export />
    </DesktopGate>
  );
}

export function Export() {
  const { slug, matchId } = useParams<{ slug: string; matchId?: string }>();
  if (!slug) return <Navigate to={matchId ? `/match/${matchId}/ingest` : "/pick"} replace />;
  return <ExportInner slug={slug} />;
}

function ExportInner({ slug }: { slug: string }) {
  const { matchId } = useParams<{ matchId?: string }>();
  const { mode: deploymentMode } = useDeploymentMode();
  // Overlays and cards need the renderer; a local install without it is
  // told so here, with the install, instead of exporting without them.
  const renderer = useRenderer(deploymentMode === "local");
  const looksState = useLooks();
  const gradeCatalog = useGrades(deploymentMode === "hosted");
  const hosted = deploymentMode === "hosted";
  const ctx = useOutletContext<MatchShellOutletContext>();
  const href = useMatchHref();
  const confirm = useConfirm();
  // #756: gate on the server-derived capability, not this page's own
  // `project` (that's the per-shooter export overview, not the match
  // capability set) - a mirror match 403s every write here.
  const editDenied = capabilityDenied(ctx?.capabilities, "edit");
  // A desktop-synced match cannot export here (no sources, no edit), but
  // its desktop can: the form becomes a request the desktop renders and
  // uploads (``rendersOnDesktop``, which ExportRoute also uses to let a
  // phone through). Match video only; the compare grid and trims have no
  // upload.
  const onDesktop = rendersOnDesktop(hosted, ctx?.origin, ctx?.capabilities);
  const desktop = useDesktopCommands(onDesktop);
  const shooters = useMemo(() => ctx?.shooters ?? [], [ctx?.shooters]);
  const [project, setProject] = useState<MatchProject | null>(null);
  const [overview, setOverview] = useState<ExportOverview | null>(null);
  const [runs, setRuns] = useState<ExportRun[]>([]);
  // A first visit picks its preset from the history, so it waits for it.
  const [runsLoaded, setRunsLoaded] = useState<boolean>(false);
  // The YouTube connection: the install's channel locally, the account's
  // hosted. Null until the server answers; the row renders nothing while
  // null.
  const [youtubeSettings, setYoutubeSettings] = useState<YouTubeSettings | null>(null);
  const [uploadBusy, setUploadBusy] = useState<string | null>(null);
  const [error, setError] = useState<ErrorLine | null>(null);
  const [job, setJob] = useState<Job | null>(null);
  const [result, setResult] = useState<MatchExportResult | null>(null);
  const [gridResult, setGridResult] = useState<CompareGridResult | null>(null);
  // Trims-only queues one job per stage instead of a single bundle job,
  // so it reports "N queued" here and hands progress to the jobs rail.
  const [queueing, setQueueing] = useState<boolean>(false);
  const [queuedNote, setQueuedNote] = useState<string | null>(null);
  const [cleanupOpen, setCleanupOpen] = useState<boolean>(false);
  // The account's running exports (spec 2026-10-25): this match's show
  // their progress here; any of them may hold the account's export limit.
  const exportsState = useActiveExports();
  const active = exportsState.active;
  const runningHere = (active?.exports ?? []).filter((e) => e.match_id === (matchId ?? e.match_id));
  const endedHere = exportsState.ended.filter((e) => e.match_id === (matchId ?? e.match_id));
  const runningElsewhere = (active?.exports ?? []).find((e) => matchId && e.match_id !== matchId) ?? null;
  const atLimit = limitReached(active);

  const reload = useCallback(async () => {
    try {
      const [proj, ov] = await Promise.all([api.getProject(slug), api.getExportOverview(slug)]);
      setProject(proj);
      setOverview(ov);
      setError(null);
    } catch (e) {
      setError(errorLine(e, "Could not load the export page."));
    }
    // History is secondary to the page's purpose (#629) -- a failed fetch
    // here must never surface an error toast or block the form above.
    try {
      const { runs: fetchedRuns } = await api.getExportRuns(slug);
      setRuns(fetchedRuns);
    } catch {
      setRuns([]);
    }
    setRunsLoaded(true);
  }, [slug]);

  const reloadYouTube = useCallback(async () => {
    try {
      setYoutubeSettings(await api.getYouTubeSettings());
    } catch {
      setYoutubeSettings(null);
    }
  }, []);

  useEffect(() => {
    void reloadYouTube();
  }, [reloadYouTube]);

  useEffect(() => {
    void reload();
  }, [reload]);

  // Trim jobs outlive a navigation away from this page; the post-run
  // refresh below checks this before touching state.
  const mountedRef = useRef(true);
  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  // === Form state ===
  // The recurring half of the form is one object so a preset applies and
  // compares as a unit (lib/exportPresets). Match-specific fields stay
  // separate below and are never stored.
  // A desktop request remembers its own last-used (``PresetContext``).
  // The context can resolve after the first render (capabilities load
  // with the match), so ``settingsContext`` names whose settings the form
  // holds and an effect below swaps them when the two differ.
  const presetContext: PresetContext = onDesktop ? "desktop" : "own";
  const [settingsContext, setSettingsContext] = useState<PresetContext>(presetContext);
  const [settings, setSettings] = useState<ExportSettings>(() => {
    const last = loadLastUsed(window.localStorage, presetContext);
    return last ? applyBody(DEFAULT_EXPORT_SETTINGS, last.body) : DEFAULT_EXPORT_SETTINGS;
  });
  const patch = useCallback((p: Partial<ExportSettings>) => setSettings((s) => ({ ...s, ...p })), []);
  // What the form shows and sends. The desktop renders a YouTube MP4 of
  // the match and nothing else, whatever the stored settings say; the
  // override is never written back, so the hosted-native pages keep the
  // user's own choices.
  const view = useMemo<ExportSettings>(
    () => (onDesktop ? { ...settings, mode: "single", outputFormat: "mp4", youtube: true } : settings),
    [onDesktop, settings],
  );
  // The Look the requests carry and the transition kinds the filter admits
  // (#1246): resolved against the catalog once it answers; Export waits for it.
  const lookRequest = requestLook(looksState, view);
  // The overlay style the request carries: resolved like the Look once the
  // catalog answers, the stored one (the server falls back) when it cannot.
  const overlayStyle =
    looksState.loaded && !looksState.failed
      ? visibleOverlayStyle(looksState.looks, lookRequest.choice.look, view.overlayStyle)
      : view.overlayStyle;
  const {
    mode,
    outputFormat,
    overlayCodec,
    camOptions,
    youtube,
    headPad,
    tailPad,
    transitionKind,
    transitionSeconds,
    renderOptions,
    includeOverlay,
    useBreakdown,
    gridOverlay,
    gridHoldSeconds,
    gridFreeCell,
    uploadOptions,
  } = view;
  // The songs are files on this computer: no group, and no request, hosted.
  const music = useMusic(matchId, mode === "compare" ? GRID_MUSIC : slug, deploymentMode === "local");
  const canvas = CANVAS_CHOICES.find((c) => c.id === settings.canvas) ?? CANVAS_CHOICES[0];

  const [selection, setSelection] = useState<Set<number>>(() => new Set());
  const [projectName, setProjectName] = useState<string>("");
  const [descriptionLead, setDescriptionLead] = useState<string>("");
  // Compare grid: the reference shooter sets the frame rate.
  const [audioFrom, setAudioFrom] = useState<string>("");

  // Presets. Built-ins come from the server too; a failed load leaves the
  // row with Custom alone and the page fully usable.
  const [presets, setPresets] = useState<ExportPreset[]>([]);
  const [activePresetId, setActivePresetId] = useState<string | null>(
    () => loadLastUsed(window.localStorage, presetContext)?.presetId ?? null,
  );
  const [saveSheet, setSaveSheet] = useState<{ mode: "saveAs" | "rename"; id?: string } | null>(null);
  // The rail's preview follows the last picked Look tile and, while the
  // pointer is on one, that tile's generic thumbnail.
  const [lookFocus, setLookFocus] = useState<LookFocus | null>(null);
  const [lookHover, setLookHover] = useState<LookFocus | null>(null);
  const [openGroups, setOpenGroups] = useState<Record<SettingsGroup, boolean>>({
    output: false,
    cut: false,
    look: false,
    music: false,
  });
  const toggleGroup = (g: SettingsGroup) => setOpenGroups((o) => ({ ...o, [g]: !o[g] }));

  useEffect(() => {
    let cancelled = false;
    Promise.resolve(api.getExportPresets())
      .then((r) => {
        if (!cancelled) setPresets(r.presets);
      })
      .catch(() => {
        if (!cancelled) setPresets([]);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const hadLastUsed = useRef(loadLastUsed(window.localStorage, presetContext) !== null);
  useEffect(() => {
    if (settingsContext === presetContext) return;
    const last = loadLastUsed(window.localStorage, presetContext);
    setSettings(last ? applyBody(DEFAULT_EXPORT_SETTINGS, last.body) : DEFAULT_EXPORT_SETTINGS);
    setActivePresetId(last?.presetId ?? null);
    hadLastUsed.current = last !== null;
    setSettingsContext(presetContext);
  }, [presetContext, settingsContext]);

  // Nothing remembered: start where ``startingPreset`` says, which for
  // the page's own export follows the shooter's newest match export
  // (a first export starts on the YouTube video).
  useEffect(() => {
    if (settingsContext !== presetContext || hadLastUsed.current) return;
    if (activePresetId !== null || presets.length === 0 || !runsLoaded) return;
    const first = startingPreset(presets, settingsContext, lastMatchFormat(runs));
    if (!first) return;
    hadLastUsed.current = true;
    setSettings((s) => applyBody(s, first.body));
    setActivePresetId(first.preset_id);
  }, [presets, activePresetId, settingsContext, presetContext, runsLoaded, runs]);

  const activePreset = presets.find((p) => p.preset_id === activePresetId) ?? null;
  const dirty = activePreset ? isDirty(settings, activePreset.body) : true;

  // Last-used follows every change, debounced; the id it names may be a
  // preset the form has since diverged from, which the row shows as Custom.
  useEffect(() => {
    const t = window.setTimeout(
      () => saveLastUsed(window.localStorage, settings, activePresetId, settingsContext),
      300,
    );
    return () => window.clearTimeout(t);
  }, [settings, activePresetId, settingsContext]);

  useEffect(() => {
    if (project && !projectName) setProjectName(project.name);
  }, [project, projectName]);
  useEffect(() => {
    if (!audioFrom && shooters.length > 0) setAudioFrom(shooters[0].slug);
  }, [shooters, audioFrom]);

  const trimsOnly = mode === "trims";
  const compare = mode === "compare";
  const multiShooter = shooters.length >= 2;
  const renderedMp4 = mode === "single" && outputFormat === "mp4";
  const musicShown = (renderedMp4 || compare) && deploymentMode === "local";
  // A remembered song goes with the export only once the list has it.
  const musicPending = musicShown && music.choice.track !== null && !music.loaded && !music.failed;
  const track = chosenTrack(music.tracks, music.choice);

  // Stage time lives on the project (overview rows don't carry it).
  const stageTimeByNumber = useMemo(() => {
    const m = new Map<number, number>();
    for (const s of project?.stages ?? []) m.set(s.stage_number, s.time_seconds);
    return m;
  }, [project]);

  const rows = useMemo(
    () => exportRows(overview?.stages ?? [], stageTimeByNumber, mode, hosted, { sourcesElsewhere: onDesktop }),
    [overview, stageTimeByNumber, mode, hosted, onDesktop],
  );
  const eligibleNumbers = useMemo(() => rows.filter((r) => r.eligible).map((r) => r.stage.stage_number), [rows]);
  const eligibleSet = useMemo(() => new Set(eligibleNumbers), [eligibleNumbers]);

  // Pre-select all eligible stages on first load (and after a mode switch
  // empties the selection).
  useEffect(() => {
    if (eligibleNumbers.length > 0 && selection.size === 0) setSelection(new Set(eligibleNumbers));
  }, [eligibleNumbers, selection.size]);

  // Drop any stages that became ineligible.
  useEffect(() => {
    setSelection((prev) => {
      const next = new Set<number>();
      for (const n of prev) if (eligibleSet.has(n)) next.add(n);
      return next.size === prev.size ? prev : next;
    });
  }, [eligibleSet]);

  const toggleStage = useCallback(
    (n: number) => {
      if (!eligibleSet.has(n)) return;
      setSelection((prev) => {
        const next = new Set(prev);
        if (next.has(n)) next.delete(n);
        else next.add(n);
        return next;
      });
    },
    [eligibleSet],
  );

  const orderedSelection = useMemo(
    () => rows.map((r) => r.stage.stage_number).filter((n) => selection.has(n)),
    [rows, selection],
  );
  // The Breakdown switch shows only where it changes something: a selected
  // stage with a confirmed region (#1371 keeps an unbroken-down match free
  // of it), or the grid, whose other shooters may have some.
  const breakdownShown =
    mode === "compare" ||
    orderedSelection.some(
      (n) => (project?.stages.find((s) => s.stage_number === n)?.figures?.regions ?? 0) > 0,
    );
  // A hidden switch is on for every request: off where it cannot be seen
  // would still move overlay records and preview keys for nothing.
  const sentBreakdown = breakdownShown ? useBreakdown : true;
  // The Grade row's tiles, once its lists have answered: a stored choice it
  // no longer lists (a deleted LUT, another machine's) goes out as the Look's.
  const shownGradeTiles = gradeCatalog.loaded
    ? gradeTiles(looksState.looks, settings.look, gradeCatalog.presets, gradeCatalog.user)
    : undefined;
  const previewSettings = useMemo(
    () => (view.useBreakdown === sentBreakdown ? view : { ...view, useBreakdown: sentBreakdown }),
    [view, sentBreakdown],
  );

  // The reel's main camera: it takes every stage, not the selection.
  const reelCameraChoices = useMemo(() => cameraChoices(project?.stages ?? []), [project]);
  // Secondaries with a confirmed beep on the selected stages: what the
  // cam rows offer, and zero is what hides them.
  const camChoices = useMemo(
    () => cameraChoices(project?.stages ?? [], orderedSelection),
    [project, orderedSelection],
  );
  const secondaryCount = useMemo(
    () => syncedSecondaryCount(project?.stages ?? [], orderedSelection),
    [project, orderedSelection],
  );

  // Switching mode changes which stages are exportable, so drop the
  // selection and let the pre-select effect refill it from the new
  // eligible set rather than leaving the previous mode's picks behind.
  const selectMode = useCallback(
    (next: ExportMode) => {
      patch({ mode: next });
      setSelection(new Set());
      setResult(null);
      setGridResult(null);
      setQueuedNote(null);
      setLookFocus(null);
      setLookHover(null);
    },
    [patch],
  );

  // The Overview card's link lands here with ``?mode=reel``: open the reel
  // mode, and drop the parameter only once the page is in it, so the
  // last-used settings restored after mount cannot switch it back (they
  // did), and a later mode switch sticks.
  const [searchParams, setSearchParams] = useSearchParams();
  useEffect(() => {
    if (searchParams.get("mode") !== "reel") return;
    // Arriving for the reel is a choice: the starting preset, applied once
    // presets and history load, must not switch the page back to Timeline.
    hadLastUsed.current = true;
    if (mode !== "reel") {
      selectMode("reel");
      return;
    }
    const next = new URLSearchParams(searchParams);
    next.delete("mode");
    setSearchParams(next, { replace: true });
  }, [searchParams, setSearchParams, mode, selectMode]);

  // A preset the match cannot run is offered greyed, like the mode option
  // itself; applying it would otherwise overwrite every other setting
  // while the mode stayed put.
  const presetUnavailable = useCallback(
    (p: ExportPreset) =>
      onDesktop && !rendersAsDesktopRequest(p.body)
        ? "Your desktop renders the match video only"
        : p.body.mode === "compare" && !multiShooter
          ? "The compare grid needs two or more shooters on the match"
          : null,
    [multiShooter, onDesktop],
  );

  function applyPreset(id: string) {
    const p = presets.find((x) => x.preset_id === id);
    if (!p || presetUnavailable(p) !== null) return;
    if (p.body.mode !== mode) selectMode(p.body.mode);
    setSettings((s) => applyBody(s, p.body));
    setActivePresetId(id);
    setOpenGroups({ output: false, cut: false, look: false, music: false });
    setLookFocus(null);
  }

  async function savePreset(id: string, name: string) {
    try {
      const saved = await api.putExportPreset(id, name, settingsToBody(settings));
      // Re-read rather than splice: the server owns the order (built-ins
      // first, own by casefolded name), and a client-side sort would
      // disagree with it on the next load.
      let list: ExportPreset[];
      try {
        list = (await api.getExportPresets()).presets;
      } catch {
        list = [...presets.filter((p) => p.preset_id !== saved.preset_id), saved];
      }
      setPresets(list);
      setActivePresetId(saved.preset_id);
      setSaveSheet(null);
    } catch (e) {
      setError(errorLine(e, "Could not save the preset."));
    }
  }

  async function deletePreset(id: string) {
    const p = presets.find((x) => x.preset_id === id);
    if (!p) return;
    const answer = await confirm({ title: `Delete preset "${p.name}"?`, confirmLabel: "Delete" });
    if (!answer.confirmed) return;
    try {
      await api.deleteExportPreset(id);
      setPresets((list) => list.filter((x) => x.preset_id !== id));
      if (activePresetId === id) setActivePresetId(null);
    } catch (e) {
      setError(errorLine(e, "Could not delete the preset."));
    }
  }

  // Selectors the server's ``camera_select.validate_camera`` will accept:
  // mounts tagged on this shooter's videos, plus whichever roles are
  // actually present. Offering anything else would just earn a 400.
  const cameraSelectors = useMemo(() => {
    const found = new Set<string>();
    for (const stage of project?.stages ?? []) {
      if (stage.skipped) continue;
      for (const v of stage.videos) {
        if (v.role === "ignored") continue;
        if (v.camera_mount) found.add(v.camera_mount);
        if (v.role === "primary" || v.role === "secondary") found.add(v.role);
      }
    }
    return [...found].sort();
  }, [project]);

  // The persisted ``compare_camera`` can name a selector this project no
  // longer offers; carry the orphan as its own option, labelled, so the
  // picker stays truthful (see #761).
  const cameraOptions = useMemo(() => {
    const current = project?.compare_camera ?? null;
    const options = [{ value: "", label: "Primary (default)" }, ...cameraSelectors.map((s) => ({ value: s, label: s }))];
    if (current !== null && !cameraSelectors.includes(current)) {
      options.push({ value: current, label: `${current} (not on this shooter)` });
    }
    return options;
  }, [cameraSelectors, project]);

  async function changeCamera(value: string) {
    if (editDenied) return;
    const next = value || null;
    if (next === (project?.compare_camera ?? null)) return;
    setError(null);
    try {
      setProject(await api.setCompareCamera(slug, next));
    } catch (e) {
      setError(errorLine(e, "Could not set the Compare camera."));
    }
  }

  // #629: every input to this is persistent -- see ``lib/exportDownloads``.
  const hostedDownloads = useMemo(() => {
    if (!hosted) return [];
    return buildHostedDownloads({
      matchExports: overview?.match_exports ?? [],
      stages: overview?.stages ?? [],
      selection: orderedSelection,
    });
  }, [hosted, overview, orderedSelection]);

  const cardSeconds =
    mode === "trims"
      ? 0
      : renderOptionsSeconds(
          renderOptions,
          orderedSelection.length,
          compare ? "grid" : "single",
          compare ? "mp4" : outputFormat,
        ) + (compare && gridOverlay ? Math.max(0, gridHoldSeconds || 0) * orderedSelection.length : 0);
  const duration = estimateDuration(orderedSelection, stageTimeByNumber, {
    mode,
    head: mode === "single" ? headPad : (project?.trim_pre_buffer_seconds ?? 0),
    tail: mode === "single" ? tailPad : (project?.trim_post_buffer_seconds ?? 0),
    transitionKind: visibleTransitionKind(transitionKind, outputFormat, "single", lookRequest.kinds),
    transitionSeconds,
    format: outputFormat,
    cardSeconds,
  });

  const busy = job?.status === "pending" || job?.status === "running" || queueing || !looksState.loaded || musicPending;
  const canExport = onDesktop
    ? mode === "single" && orderedSelection.length > 0 && !!project && !desktop.busy
    : !busy &&
      !atLimit &&
      orderedSelection.length > 0 &&
      !!project &&
      !editDenied &&
      (!compare || audioFrom !== "");
  const renderRequests = useMemo(
    () => desktop.commands.filter((c) => c.kind === "render_upload" && c.slug === slug),
    [desktop.commands, slug],
  );

  /** Trims only, as one export: one request queues a trim job per selected
   *  stage, so the export limit counts them once (spec 2026-10-25). A stage
   *  already exporting answers with that job, joined rather than replaced.
   *  Progress shows in the panel below the button. */
  async function submitTrims() {
    setQueueing(true);
    try {
      const { jobs } = await api.exportTrims(slug, orderedSelection);
      const joined = jobs.filter((j) => j.kind === "export" && !j.export_id).length;
      setQueuedNote(
        `Queued ${jobs.length} trim ${jobs.length === 1 ? "job" : "jobs"}.` +
          (joined > 0 ? ` ${joined} joined an export already running.` : ""),
      );
      void exportsState.refresh();
      void Promise.allSettled(jobs.map((j) => api.pollJob(j.id, () => {}))).then(() => {
        if (mountedRef.current) void reload();
      });
    } catch (e) {
      setError(startError(e, "Could not queue the trims."));
    } finally {
      setQueueing(false);
    }
  }

  /** A refused start names the export holding the account's slot. */
  function startError(e: unknown, fallback: string): ErrorLine {
    const running = exportLimitRunning(e);
    void exportsState.refresh();
    if (running) {
      return { text: `${running.label} is still running. Start this export when it finishes.`, refusal: false };
    }
    return errorLine(e, fallback);
  }

  /** Upload one finished render from its history row. The job rides the
   *  same rail as an export; the history re-reads once it settles so the
   *  row picks up the sidecar's new record. */
  async function uploadRow(filename: string, again: boolean) {
    setUploadBusy(filename);
    setError(null);
    try {
      const submitted = await api.uploadToYouTube(slug, {
        filename,
        again,
        ...rowUploadOptions(uploadOptions),
      });
      setJob(submitted);
      const final = await api.pollJob(submitted.id, setJob);
      if (final.status === "failed") setError({ text: final.error ?? "Upload failed", refusal: false });
    } catch (e) {
      setError(errorLine(e, "Could not start the upload."));
    } finally {
      setUploadBusy(null);
      if (mountedRef.current) void reload();
    }
  }

  /** Ask the linked desktop to render this form and upload the video.
   *  The upload options travel as if the form's upload toggle were on:
   *  uploading is the request, and with the toggle off the privacy and
   *  playlist the user picked would be dropped. */
  async function submitDesktopRender() {
    if (!project) return;
    await desktop.requestRender(
      slug,
      buildMatchExportPayload({
        stageNumbers: orderedSelection,
        headPad,
        tailPad,
        camOptions,
        outputFormat,
        transitionKind,
        transitionSeconds,
        renderOptions,
        youtube,
        descriptionLead,
        uploadOptions: { ...uploadOptions, enabled: true },
        includeOverlay,
        overlayCodec,
        overlayStyle,
        projectName: projectName || project.name,
        uploadTarget: "desktop",
        look: lookRequest.choice,
        kinds: lookRequest.kinds,
        youtubeConnected: false,
        useBreakdown: sentBreakdown,
        grade: { choice: settings.grade, strength: settings.gradeStrength },
        gradeTiles: shownGradeTiles,
      }),
    );
  }

  /** What this page's export of one shooter sends, for the export itself and
   *  for the plan the music is lined up on. */
  function bundlePayload(name: string) {
    // The cam rows render only with a synced secondary on the selection;
    // without one the server's own default (cams on) changes nothing, so the
    // chosen value travels either way.
    return buildMatchExportPayload({
      stageNumbers: orderedSelection,
      headPad,
      tailPad,
      camOptions,
      outputFormat,
      transitionKind,
      transitionSeconds,
      renderOptions,
      youtube,
      descriptionLead,
      uploadOptions,
      includeOverlay,
      overlayCodec,
      overlayStyle,
      projectName: projectName || name,
      uploadTarget: "desk",
      music: musicBed(track, music.choice, view),
      look: lookRequest.choice,
      kinds: lookRequest.kinds,
      youtubeConnected: !!youtubeSettings?.connected,
      useBreakdown: sentBreakdown,
      grade: { choice: settings.grade, strength: settings.gradeStrength },
      gradeTiles: shownGradeTiles,
    });
  }

  /** The same without its YouTube text, which takes no time in the video and
   *  would ask for a new plan at every key. */
  function planBody() {
    if (!project || orderedSelection.length === 0) return null;
    return { ...bundlePayload(project.name), description_lead: undefined, youtube_upload: false };
  }

  async function submitBundle() {
    if (!project) return;
    try {
      const submitted = await api.exportMatch(slug, bundlePayload(project.name));
      setJob(submitted);
      void exportsState.refresh();
      const final = await api.pollJob(submitted.id, setJob);
      if (final.status === "succeeded" && final.result) {
        setResult(final.result as unknown as MatchExportResult);
        // The overview's match-export rows and the history come from the
        // server and would otherwise stay as they were before the run.
        void reload();
      } else if (final.status === "failed") {
        setError({ text: final.error ?? "Export failed", refusal: false });
      }
    } catch (e) {
      setError(startError(e, "Could not start the export."));
    }
  }

  async function submitGrid() {
    try {
      const payload = buildCompareGridPayload({
        stageNumbers: orderedSelection,
        audioFrom,
        canvas,
        outputName: "compare-grid",
        render: renderOptions,
        overlay: gridOverlay,
        summaryHoldSeconds: gridHoldSeconds,
        transitionKind,
        transitionSeconds,
        cams: camOptions,
        freeCell: gridFreeCells(shooters.length) > 0 ? gridFreeCell : "blank",
        look: lookRequest.choice,
        kinds: lookRequest.kinds,
        youtube,
        descriptionLead,
        uploadOptions,
        youtubeConnected: !!youtubeSettings?.connected,
        useBreakdown: sentBreakdown,
        music: musicBed(track, music.choice, view),
      });
      const submitted = await api.exportCompareGrid(payload);
      setJob(submitted);
      void exportsState.refresh();
      const final = await api.pollJob(submitted.id, setJob);
      if (final.status === "succeeded" && final.result) {
        setGridResult(final.result as unknown as CompareGridResult);
      } else if (final.status === "failed") {
        setError({ text: final.error ?? "Render failed.", refusal: false });
      }
    } catch (e) {
      setError(startError(e, "Could not start the render."));
    }
  }

  async function submitExport() {
    if (!canExport || !project) return;
    setError(null);
    setResult(null);
    setGridResult(null);
    setQueuedNote(null);
    if (onDesktop) await submitDesktopRender();
    else if (trimsOnly) await submitTrims();
    else if (compare) await submitGrid();
    else await submitBundle();
  }

  async function reveal(path: string) {
    try {
      await api.revealFile(path);
    } catch {
      // Reveal is non-critical
    }
  }

  const fixHref = useCallback(
    (to: FixTarget, stageNumber: number): string => {
      if (to === "audit") return href("audit", slug, String(stageNumber));
      if (to === "scores") return href("");
      return href("ingest", slug);
    },
    [href, slug],
  );

  if (!project && !error) {
    return <div className="px-7 py-6 text-md text-muted">Loading project...</div>;
  }

  const shooterName = project?.competitor_name ?? shooters.find((s) => s.slug === slug)?.name ?? null;
  const totalStages = rows.length;
  // Selected bundle stages exporting without audited shots: the rail
  // counts them and the shot-dependent options say what they lose.
  const bareSelected = rows.filter((r) => r.bare && selection.has(r.stage.stage_number)).length;
  const lines = summaryLines({
    mode,
    selected: orderedSelection.length,
    eligible: eligibleNumbers.length,
    head: headPad,
    tail: tailPad,
    transitionKind: visibleTransitionKind(transitionKind, outputFormat, "single", lookRequest.kinds),
    transitionLabel: transitionLabel(transitionKind, looksState.transitions),
    transitionSeconds,
    cards: describeRenderOptions(renderOptions, compare ? "grid" : "single", compare ? "mp4" : outputFormat),
    overlay: compare ? gridOverlay : includeOverlay,
    overlayStyle:
      !compare && overlayStyle.variant !== DEFAULT_OVERLAY_STYLE.variant
        ? overlayStyleLabel(overlayStyle.variant)
        : undefined,
    cams:
      mode === "single" && secondaryCount > 0
        ? camsSummary(camOptions, camChoices, project?.compare_camera ? mountLabel(project.compare_camera) : "Primary")
        : null,
    youtube: renderedMp4 ? youtube : null,
    music: musicShown ? (track?.label ?? null) : undefined,
    gridCamera: project?.compare_camera ?? null,
    reference: shooters.find((s) => s.slug === audioFrom)?.name ?? null,
    canvas: canvas.label,
    bare: bareSelected,
    breakdown: breakdownShown ? useBreakdown : undefined,
  });
  const summaryCtx = {
    secondaryCount,
    kinds: lookRequest.kinds,
    transitionLabel: (kind: string) => transitionLabel(kind, looksState.transitions),
    track: track?.label,
  };
  const primaryLabel = onDesktop
    ? "Render on desktop"
    : trimsOnly
      ? "Export trims"
      : compare
        ? "Render grid"
        : "Export bundle";
  const busyLabel = trimsOnly ? "Queueing..." : compare ? "Rendering..." : "Exporting...";
  const bundleName = projectName || project?.name || "";
  const gridSummary = gridResult ? summarizeGridResult(gridResult) : null;
  // A desktop request's own failure (send, list, cancel) reads as the
  // page's error line.
  const pageError: ErrorLine | null =
    error ?? (onDesktop && desktop.error ? { text: desktop.error, refusal: false } : null);

  const reelOption = { value: "reel" as const, label: "Highlight reel" };
  const modeSwitch = (
    <Segmented<ExportMode>
      label="Output mode"
      value={mode}
      onChange={selectMode}
      options={
        // A desktop mirror renders on the desktop, which does not run the
        // reel job: the mode is not offered there.
        onDesktop
          ? [{ value: "single", label: "Timeline" }]
          : [
              { value: "single", label: "Timeline" },
              { value: "trims", label: "Trims only" },
              {
                value: "compare",
                label: "Compare grid",
                disabled: !multiShooter,
                title: "The compare grid needs two or more shooters on the match",
              },
              reelOption,
            ]
      }
    />
  );

  const history = (
    <ExportHistory
      runs={runs}
      exportFileUrl={(f) => api.exportFileUrl(slug, f)}
      youtube={
        youtubeSettings?.connected
          ? { connected: true, onUpload: (f, again) => void uploadRow(f, again), busyFilename: uploadBusy }
          : undefined
      }
    />
  );

  if (mode === "reel") {
    // The reel has its own job and its own few choices: no stage table, cut,
    // Look or rail, only the mode switch, the reel panel and the history,
    // where the finished reel's download and upload are.
    return (
      <div className="px-7 py-5">
        <PageHeader title="Export" sub={shooterName ?? undefined} />
        {pageError && !pageError.refusal ? (
          <p role="alert" className="mb-4 rounded-md border border-destructive/45 px-3 py-2 text-md text-destructive">
            {pageError.text}
          </p>
        ) : null}
        <div className="flex max-w-3xl flex-col gap-3">
          <Section label="Output" control={modeSwitch}>
            <ReelPanel
              slug={slug}
              href={href}
              youtubeConnected={youtubeSettings?.connected === true}
              onFinished={() => void reload()}
              cameraChoices={reelCameraChoices}
              savedCameraLabel={project?.compare_camera ? mountLabel(project.compare_camera) : "Primary"}
            />
          </Section>
          {history}
        </div>
      </div>
    );
  }

  return (
    <div className="px-7 py-5">
      <PageHeader
        title="Export"
        sub={
          <>
            {shooterName ? `${shooterName} · ` : null}
            <span className="numeral">{eligibleNumbers.length}</span> of{" "}
            <span className="numeral">{totalStages}</span> stages ready
          </>
        }
        actions={
          project?.exports_dir && !hosted ? (
            <Button type="button" onClick={() => void reveal(project.exports_dir!)}>
              Reveal folder <ExternalLink className="size-3.5" />
            </Button>
          ) : null
        }
      />

      {pageError?.refusal ? (
        <p role="status" className="mb-4 text-md text-muted">
          {pageError.text}
        </p>
      ) : pageError ? (
        <p role="alert" className="mb-4 rounded-md border border-destructive/45 px-3 py-2 text-md text-destructive">
          {pageError.text}
        </p>
      ) : null}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div className="flex min-w-0 flex-col gap-3">
          <PresetRow
            presets={presets}
            unavailable={presetUnavailable}
            activeId={activePresetId}
            dirty={dirty}
            busy={busy}
            onApply={applyPreset}
            onSave={(id) => void savePreset(id, activePreset?.name ?? "")}
            onSaveAs={() => setSaveSheet({ mode: "saveAs" })}
            onRename={(id) => setSaveSheet({ mode: "rename", id })}
            onDelete={(id) => void deletePreset(id)}
          />


          {/* Stages */}
          <Section
            label="Stages"
            aside={
              <span className="text-sm text-muted">
                <span className="numeral">{eligibleNumbers.length}</span> of <span className="numeral">{totalStages}</span>{" "}
                exportable {"·"} <span className="numeral">{orderedSelection.length}</span> selected
              </span>
            }
            flush
          >
            {rows.length === 0 ? (
              <p className="px-3.5 py-3 text-md text-muted">No stages on this match yet.</p>
            ) : (
              <StageTable rows={rows} selected={selection} onToggle={toggleStage} fixHref={fixHref} />
            )}
          </Section>


          {/* Output: the mode control stays in the header so switching is
              one click while the group is folded. */}
          <Section
            label="Output"
            control={modeSwitch}
            summary={groupSummary(view, "output", summaryCtx)}
            open={openGroups.output}
            onToggle={() => toggleGroup("output")}
          >
            <OutputGroup
              settings={view}
              patch={patch}
              busy={busy}
              editDenied={editDenied}
              shooters={shooters}
              audioFrom={audioFrom}
              onAudioFrom={setAudioFrom}
              cameraOptions={cameraOptions}
              compareCamera={project?.compare_camera ?? ""}
              onChangeCamera={(v) => void changeCamera(v)}
              secondaryCount={secondaryCount}
              camChoices={camChoices}
              bareSelected={bareSelected}
              onDesktop={onDesktop}
              showBreakdown={breakdownShown}
            />
          </Section>

          {mode === "single" ? (
            <Section
              label="Cut"
              summary={groupSummary(view, "cut", summaryCtx)}
              open={openGroups.cut}
              onToggle={() => toggleGroup("cut")}
            >
              <CutGroup settings={view} patch={patch} busy={busy} />
            </Section>
          ) : null}

          {mode !== "trims" ? (
            <Section
              label="Look"
              summary={groupSummary(view, "look", summaryCtx)}
              open={openGroups.look}
              onToggle={() => toggleGroup("look")}
            >
              <LookGroup
                settings={view}
                patch={patch}
                busy={busy}
                bareSelected={bareSelected}
                onHover={setLookHover}
                onSelect={setLookFocus}
                slug={compare ? audioFrom || slug : slug}
                stageNumber={orderedSelection[0] ?? 0}
                hosted={hosted}
              />
            </Section>
          ) : null}

          {musicShown ? (
            <Section
              label="Music"
              summary={groupSummary(view, "music", summaryCtx)}
              open={openGroups.music}
              onToggle={() => toggleGroup("music")}
            >
              <MusicGroup
                settings={view}
                patch={patch}
                music={music}
                strip={compare ? undefined : { slug, body: planBody() }}
                busy={busy}
              />
            </Section>
          ) : null}

          {/* The grid always renders an MP4, so it publishes like one shooter's. */}
          {mode === "single" || compare ? (
            <Section label="Details">
              <DetailsGroup
                settings={view}
                patch={patch}
                busy={busy}
                projectName={projectName}
                onProjectName={setProjectName}
                exportsDir={project?.exports_dir ?? null}
                descriptionLead={descriptionLead}
                onDescriptionLead={setDescriptionLead}
                youtubeSettings={youtubeSettings}
                onYouTubeSettingsChange={() => void reloadYouTube()}
                matchName={projectName || project?.name || ""}
                onDesktop={onDesktop}
              />
            </Section>
          ) : null}

          {/* Rendered in both deployment modes -- only the reveal
              affordance is desktop-specific; the download link works on
              both (#629). */}
          {onDesktop ? (
            // The desktop's renders of this shooter, newest first. Rows
            // carry only the line's ghost Cancel: the page keeps one
            // primary.
            <Section label="Render requests" flush>
              <div className="divide-y divide-rule">
                {renderRequests.length === 0 ? (
                  <p className="px-3.5 py-3 text-sm text-muted">No render requests yet.</p>
                ) : (
                  renderRequests.map((c) => (
                    <div key={c.id} className="px-3.5 py-2.5">
                      <p className="text-md text-ink">{commandTitle(c)}</p>
                      <DesktopCommandLine
                        command={c}
                        presence={desktop.presence}
                        onCancel={(id) => void desktop.cancel(id)}
                      />
                    </div>
                  ))
                )}
              </div>
            </Section>
          ) : (
            history
          )}
        </div>

        {/* Summary rail */}
        {/* Pinned under the shell's measured header, not the viewport top,
            and capped to the viewport so a long rail scrolls inside itself
            instead of losing its first rows under the bar. */}
        <aside className="lg:sticky lg:top-[calc(var(--shell-header-h,86px)+12px)] lg:max-h-[calc(100dvh-var(--shell-header-h,86px)-24px)] lg:self-start lg:overflow-y-auto">
          <div className="overflow-hidden rounded-[10px] border border-rule-strong bg-surface">
            <div className="flex items-center justify-between border-b border-rule px-3.5 py-2.5">
              <Label>{trimsOnly ? "Trims" : compare ? "Grid" : "Bundle"}</Label>
              <span className="numeral text-sm text-ink-2" title="Estimated duration">
                ~ {formatDuration(duration)}
              </span>
            </div>
            <PreviewPane
              slug={compare ? audioFrom || slug : slug}
              stageNumber={orderedSelection[0] ?? 0}
              stageNumbers={orderedSelection}
              settings={previewSettings}
              projectName={projectName || project?.name || ""}
              focus={lookFocus}
              hover={lookHover}
              enabled={!trimsOnly && orderedSelection.length > 0}
            />
            <LookHealth
              look={view.look}
              looks={looksState.looks}
              hosted={hosted}
              onRefreshed={() => void refreshLooks()}
            />
            <dl>
              {lines.map((l) => (
                <div key={l.label} className="flex justify-between gap-3 border-b border-rule px-3.5 py-1.5 text-md">
                  <dt className="text-muted">{l.label}</dt>
                  <dd className={cn("numeral", l.dim ? "text-muted" : "text-ink")}>{l.value}</dd>
                </div>
              ))}
            </dl>
            <div className="border-b border-rule px-3.5 py-2.5 font-mono text-sm leading-relaxed text-ink-2">
              {trimsOnly ? (
                <span>
                  {orderedSelection.length} lossless {orderedSelection.length === 1 ? "trim" : "trims"} into exports/
                </span>
              ) : compare ? (
                <span>compare-grid.mp4</span>
              ) : (
                <>
                  <div className="truncate">
                    {bundleName}
                    {BUNDLE_EXTENSION[outputFormat]}
                  </div>
                  <div className="truncate text-muted">{bundleName}.csv</div>
                  <div className="truncate text-muted">{bundleName}.txt</div>
                  {renderedMp4 && youtube ? (
                    <>
                      <div className="truncate text-muted">{bundleName}-youtube.txt</div>
                      <div className="truncate text-muted">{bundleName}-youtube.json</div>
                      <div className="truncate text-muted">{bundleName}-thumbnail.jpg</div>
                      <div className="truncate text-muted">{bundleName}.srt</div>
                    </>
                  ) : null}
                </>
              )}
            </div>
            <div className="border-b border-rule px-3.5 py-3">
              <Button
                type="button"
                variant="primary"
                className="w-full"
                onClick={() => void submitExport()}
                disabled={!canExport}
                title={editDenied && !onDesktop ? READ_ONLY_MIRROR_MESSAGE : undefined}
              >
                {onDesktop ? (desktop.busy ? "Sending..." : primaryLabel) : busy ? busyLabel : primaryLabel}
              </Button>
              {onDesktop && desktop.presence ? (
                <p className="mt-2 text-sm text-muted">{renderPresenceLine(desktop.presence, renderRequests)}</p>
              ) : null}
              <RendererLine state={renderer.state} onInstall={renderer.install} />
              {atLimit && !onDesktop ? (
                <p className="mt-2 text-sm text-ink-2">
                  An export is running.{" "}
                  {runningElsewhere ? (
                    <a className="text-led-text underline-offset-4 hover:underline" href={matchHref(runningElsewhere.match_id, "export")}>
                      Open {runningElsewhere.label}
                    </a>
                  ) : (
                    "Its progress is below."
                  )}
                </p>
              ) : null}
              {[...runningHere, ...endedHere].map((view) => (
                <ExportProgress
                  key={view.export_id}
                  view={view}
                  onDismiss={view.status === "running" ? undefined : () => exportsState.dismiss(view.export_id)}
                  onCancel={() => void api.cancelExport(view.export_id).finally(() => void exportsState.refresh())}
                  onRetry={(jobId) =>
                    void api
                      .retryExportPart(view.export_id, jobId)
                      .catch((e) => setError(startError(e, "Could not retry that part.")))
                      .finally(() => void exportsState.refresh())
                  }
                />
              ))}
              {busy && job?.message && runningHere.length === 0 ? (
                <div className="mt-2 text-sm text-muted">
                  {job.message}
                  {job.progress != null ? ` (${Math.round(job.progress * 100)}%)` : ""}
                </div>
              ) : null}
              {queuedNote ? (
                <p className="mt-3 text-sm text-ink-2">
                  <span className="text-done">Queued</span> {"·"} {queuedNote}
                </p>
              ) : null}
              {result ? (
                <ResultPanel
                  result={result}
                  onReveal={reveal}
                  hosted={hosted}
                  downloads={hostedDownloads}
                  exportFileUrl={(filename) => api.exportFileUrl(slug, filename)}
                />
              ) : null}
              {gridResult && gridSummary ? (
                <div className="mt-3 text-sm text-ink-2">
                  <div className={cn("font-medium", gridSummary.partial ? "text-live" : "text-done")}>
                    {gridSummary.headline}
                  </div>
                  {gridSummary.partial ? (
                    <ul className="mt-1 list-disc pl-4 text-muted">
                      {gridSummary.failedStages.map((name) => (
                        <li key={`failed-${name}`}>{name} did not render</li>
                      ))}
                      {gridSummary.skippedStages.map((n) => (
                        <li key={`skipped-${n}`}>Stage {n} had no trim from any shooter -- not rendered</li>
                      ))}
                      {gridSummary.missingTrims.map((line) => (
                        <li key={`missing-${line}`}>{line} -- that cell is black</li>
                      ))}
                    </ul>
                  ) : null}
                  {gridSummary.notes.length > 0 ? (
                    <ul className="mt-1 list-disc pl-4 text-muted">
                      {gridSummary.notes.map((note) => (
                        <li key={`note-${note}`}>{note}</li>
                      ))}
                    </ul>
                  ) : null}
                  {hosted && gridResult.output_name ? (
                    <a
                      href={api.matchExportFileUrl(gridResult.output_name)}
                      download={gridResult.output_name}
                      className="mt-2 inline-flex items-center gap-1.5 text-ink-2 underline underline-offset-4 hover:text-ink"
                    >
                      <Download className="size-3" /> Download grid
                    </a>
                  ) : (
                    <button
                      type="button"
                      onClick={() => void reveal(gridResult.output_path)}
                      className="mt-2 inline-flex items-center gap-1.5 text-ink-2 underline underline-offset-4 hover:text-ink"
                    >
                      Reveal file <ExternalLink className="size-3" />
                    </button>
                  )}
                </div>
              ) : null}
            </div>
            {/* Storage row: the deliverables list above is where "I have
                too many of these" forms, so cleanup lives here. Delete
                moved to the Matches row menu. */}
            <div className="flex items-center px-3.5 py-2">
              <Button type="button" variant="ghost" size="sm" onClick={() => setCleanupOpen(true)}>
                Reclaim space
              </Button>
            </div>
          </div>
        </aside>
      </div>

      {saveSheet ? (
        <SavePresetSheet
          key={saveSheet.mode + (saveSheet.id ?? "")}
          open
          title={saveSheet.mode === "rename" ? (dirty ? "Rename and save preset" : "Rename preset") : "Save preset"}
          initialName={
            saveSheet.mode === "rename" ? (presets.find((p) => p.preset_id === saveSheet.id)?.name ?? "") : ""
          }
          onClose={() => setSaveSheet(null)}
          onSubmit={(name) => void savePreset(saveSheet.mode === "rename" ? (saveSheet.id ?? NEW_PRESET_ID) : NEW_PRESET_ID, name)}
        />
      ) : null}
      <CleanupDialog
        slug={slug}
        open={cleanupOpen}
        onClose={() => {
          setCleanupOpen(false);
          // A cleanup can delete exports/trims this page is currently
          // showing download links and presence badges for; without a
          // reload the page keeps offering downloads that now 404. The
          // history rows are durable -- what moves is each artefact's
          // ``available`` flag.
          void reload();
        }}
      />
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Pieces                                                                     */
/* -------------------------------------------------------------------------- */

function ResultPanel({
  result,
  onReveal,
  hosted,
  downloads,
  exportFileUrl,
}: {
  result: MatchExportResult;
  onReveal: (path: string) => void;
  hosted: boolean;
  downloads: { label: string; filename: string }[];
  exportFileUrl: (filename: string) => string;
}) {
  return (
    <div className="mt-3 text-sm text-ink-2">
      <div className="font-medium text-done">Exported</div>
      <div className="numeral text-muted">
        {result.stage_count} stages {"·"} {formatDuration(result.duration_seconds)} timeline
        {result.anomalies.length > 0 ? <> {"·"} {result.anomalies.length} warnings</> : null}
      </div>
      <ExportWarnings anomalies={result.anomalies} />
      {hosted ? (
        // Hosted: the bundle lives in object storage, not on a local disk to
        // reveal. Download each file (FCPXML + the media it references).
        <div className="mt-2 flex flex-col gap-1">
          {downloads.map((d) => (
            <a
              key={d.filename}
              href={exportFileUrl(d.filename)}
              download={d.filename}
              className="inline-flex items-center gap-1.5 text-ink-2 underline underline-offset-4 hover:text-ink"
            >
              <Download className="size-3" /> {d.label}
            </a>
          ))}
        </div>
      ) : (
        <button
          type="button"
          onClick={() => onReveal(result.fcpxml_path)}
          className="mt-2 inline-flex items-center gap-1.5 text-ink-2 underline underline-offset-4 hover:text-ink"
        >
          Reveal bundle <ExternalLink className="size-3" />
        </button>
      )}
    </div>
  );
}

/** The renderer's line under the export button on a local install: nothing
 *  once it is there, otherwise why overlays and cards need it and the
 *  install, then its progress. */
function RendererLine({ state, onInstall }: { state: RendererState; onInstall: () => void }) {
  if (state.kind === "unknown" || state.kind === "installed") return null;
  if (state.kind === "installing") {
    return (
      <p className="mt-2 text-sm text-muted" role="status">
        Installing the renderer{state.progress != null ? ` (${Math.round(state.progress * 100)}%)` : "..."}
      </p>
    );
  }
  return (
    <div className="mt-2 flex flex-col items-start gap-1.5 text-sm text-ink-2">
      <p>
        {state.kind === "failed"
          ? state.message
          : "Overlays and cards need the renderer, which is not installed yet."}
      </p>
      <Button type="button" size="sm" onClick={onInstall}>
        Install renderer (260 MB)
      </Button>
    </div>
  );
}
