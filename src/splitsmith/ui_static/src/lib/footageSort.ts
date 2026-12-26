/**
 * Footage sort (spec 2026-10-01): everything the review page derives from
 * the server's ``SortView``. The engine on the server decides; this module
 * only groups its proposals into the page's sections, words them, and
 * builds the next ``SortDecisions`` from a user action. The page maps the
 * results to primitives and owns nothing.
 */
import type {
  SortCamera,
  SortClipView,
  SortDecisions,
  SortReference,
  SortShooterRef,
  SortSummary,
  SortView,
} from "./api";

export interface ShooterSection {
  key: string;
  name: string;
  clips: SortClipView[];
}

export interface SortSections {
  /** Cameras whose clock lines up with nothing: one named clip fixes them. */
  anchorCameras: { camera: SortCamera; clips: SortClipView[] }[];
  /** Clips the engine will not decide (ties, two runs on a stage, no time). */
  needsYou: SortClipView[];
  byShooter: ShooterSection[];
  /** No squad run follows them: warm-ups, other squads, walkthroughs. */
  skipped: SortClipView[];
  /** Already in a shooter's project; never imported twice. */
  imported: SortClipView[];
}

function byStageThenStart(a: SortClipView, b: SortClipView): number {
  return (
    (a.proposal.stage ?? 0) - (b.proposal.stage ?? 0) ||
    (a.start ?? "").localeCompare(b.start ?? "")
  );
}

export function sortSections(view: SortView): SortSections {
  const open = view.clips.filter((c) => c.imported_by === null);
  const anchorKeys = new Set(
    view.cameras
      .filter((c) => c.clock === "needs_anchor" || c.clock === "no_timestamps")
      .map((c) => c.key),
  );
  const anchorCameras = view.cameras
    .filter((c) => anchorKeys.has(c.key))
    .map((camera) => ({
      camera,
      // A clip its run length or file name placed is under its shooter.
      clips: open.filter(
        (c) =>
          c.proposal.camera_key === camera.key &&
          c.proposal.confidence !== "medium" &&
          c.proposal.confidence !== "high",
      ),
    }))
    .filter((group) => group.clips.length > 0);
  const byShooter = view.shooters
    .map((s) => ({
      key: s.key,
      name: s.name,
      clips: open
        .filter(
          (c) =>
            c.proposal.shooter === s.key &&
            (c.proposal.confidence === "high" ||
              c.proposal.confidence === "medium"),
        )
        .sort(byStageThenStart),
    }))
    .filter((s) => s.clips.length > 0);
  return {
    anchorCameras,
    needsYou: open.filter(
      (c) =>
        c.proposal.confidence === "needs_you" &&
        !anchorKeys.has(c.proposal.camera_key),
    ),
    byShooter,
    skipped: open.filter((c) => c.proposal.confidence === "skipped"),
    imported: view.clips.filter((c) => c.imported_by !== null),
  };
}

/** Clip ids in the order the page shows them, for Previous / Next in the
 *  player: unknown-clock cameras, then what needs the user, then each
 *  shooter's table, then the skipped. Already-imported clips are not in
 *  the review. */
export function reviewOrder(view: SortView): string[] {
  const s = sortSections(view);
  return [
    ...s.anchorCameras.flatMap((g) => g.clips),
    ...s.needsYou,
    ...s.byShooter.flatMap((g) => g.clips),
    ...s.skipped,
  ].map((c) => c.clip_id);
}

/** The clip ``step`` places from ``clipId`` in :func:`reviewOrder`, or null
 *  at either end. */
export function neighbour(
  view: SortView,
  clipId: string,
  step: 1 | -1,
): string | null {
  const order = reviewOrder(view);
  const i = order.indexOf(clipId);
  if (i < 0) return null;
  return order[i + step] ?? null;
}

/** Which of ``frames`` stills a pointer at ``x`` over a ``width``-wide
 *  thumbnail shows. */
export function stripFrame(x: number, width: number, frames: number): number {
  if (width <= 0) return 0;
  return Math.min(frames - 1, Math.max(0, Math.floor((x / width) * frames)));
}

/** Check or uncheck several clips at once (a shooter's select-all). */
export function setCheckedMany(
  view: SortView,
  clipIds: string[],
  value: boolean,
): SortDecisions {
  const d = current(view);
  const checked = { ...d.checked };
  for (const id of clipIds) checked[id] = value;
  return { ...d, checked };
}

/** A group's select-all box: every clip checked, none, or some. */
export function checkState(clips: SortClipView[]): "all" | "none" | "some" {
  const n = clips.filter((c) => c.checked).length;
  if (n === 0) return "none";
  return n === clips.length ? "all" : "some";
}

/** The line Footage shows for an unfinished sort. */
export function openSortText(s: SortSummary): string {
  const folder =
    s.source_dir.split(/[/\\]/).filter(Boolean).pop() ?? s.source_dir;
  if (s.status === "scanning") return `Sorting ${folder}: reading the videos`;
  return `Sort of ${folder}: ${s.to_review} ${s.to_review === 1 ? "clip" : "clips"} left to place`;
}

/** The summary Footage shows after a sort is imported; clips that still
 *  need the user keep the sort open on Footage. */
export function importedText(
  view: SortView,
  imported: { shooter: string }[],
  remaining = 0,
): string {
  const per = view.shooters
    .map(
      (s) =>
        [s.name, imported.filter((i) => i.shooter === s.key).length] as const,
    )
    .filter(([, n]) => n > 0)
    .map(([name, n]) => `${name} ${n}`)
    .join(", ");
  const n = imported.length;
  const left = remaining > 0 ? `. ${remaining} still need you` : "";
  return `Imported ${n} ${n === 1 ? "clip" : "clips"}${per ? `: ${per}` : ""}${left}`;
}

export function importCount(view: SortView): number {
  return view.clips.filter((c) => c.checked).length;
}

// --- decisions -----------------------------------------------------------

function current(view: SortView): SortDecisions {
  return {
    anchors: [...view.anchors],
    overrides: [...view.overrides],
    checked: { ...view.user_checked },
    camera_shooters: [...view.camera_shooters],
  };
}

function without(d: SortDecisions, clipId: string): SortDecisions {
  return {
    anchors: d.anchors.filter((a) => a.clip_id !== clipId),
    overrides: d.overrides.filter((o) => o.clip_id !== clipId),
    checked: d.checked,
    camera_shooters: d.camera_shooters,
  };
}

/** The user says whose clips a camera holds; null clears the choice. No
 *  stage is committed: with the shooter's order known, the clips line up
 *  as suggestions. */
export function setCameraShooter(view: SortView, cameraKey: string, shooter: string | null): SortDecisions {
  const d = current(view);
  const rest = d.camera_shooters.filter((c) => c.camera_key !== cameraKey);
  return { ...d, camera_shooters: shooter ? [...rest, { camera_key: cameraKey, shooter }] : rest };
}

/** Where a camera's shooter came from, when the user did not choose. */
export function cameraShooterHint(camera: SortCamera): string | null {
  switch (camera.shooter_source) {
    case "folder":
      return "from the folder name";
    case "name":
      return "from the file names";
    case "clip":
      return "from a clip you placed";
    default:
      return null;
  }
}

const EVIDENCE: Record<string, string> = {
  clock: "recording time",
  name_time: "the time in its file name",
  name_number: "file number",
  recorded: "recorded time",
  modified: "file date",
};

function ordinal(n: number): string {
  const tail = n % 100 >= 11 && n % 100 <= 13 ? "th" : (["th", "st", "nd", "rd"][n % 10] ?? "th");
  return `${n}${tail}`;
}

function cameraOf(view: SortView, clipId: string): SortCamera | undefined {
  const clip = view.clips.find((c) => c.clip_id === clipId);
  return view.cameras.find((c) => c.key === clip?.proposal.camera_key);
}

/** Whether naming this clip's run also sets its camera's clock. */
export function setsClock(view: SortView, clipId: string): boolean {
  const clock = cameraOf(view, clipId)?.clock;
  return clock === "needs_anchor" || clock === "anchored";
}

/** The user names a clip's run. On a camera whose clock is unknown (or was
 *  set by an earlier answer) that answer is the camera's one anchor, and
 *  the anchor it replaces stays its own clip's answer as an override: with
 *  no scorecard time an anchor sets no clock, so every clip is named by
 *  hand and none may undo the one before. */
export function assignClip(
  view: SortView,
  clipId: string,
  shooter: string,
  stage: number,
): SortDecisions {
  const d = without(current(view), clipId);
  if (setsClock(view, clipId)) {
    const camera = cameraOf(view, clipId);
    const sameCamera = new Set(camera?.clip_ids ?? []);
    for (const a of d.anchors) {
      if (sameCamera.has(a.clip_id)) d.overrides.push({ ...a, skip: false });
    }
    d.anchors = d.anchors.filter((a) => !sameCamera.has(a.clip_id));
    d.anchors.push({ clip_id: clipId, shooter, stage });
  } else {
    d.overrides.push({ clip_id: clipId, shooter, stage, skip: false });
  }
  d.checked = { ...d.checked, [clipId]: true };
  return d;
}

export function skipClip(view: SortView, clipId: string): SortDecisions {
  const d = without(current(view), clipId);
  d.overrides.push({ clip_id: clipId, skip: true });
  d.checked = { ...d.checked, [clipId]: false };
  return d;
}

/** Back to what the engine proposes. */
export function resetClip(view: SortView, clipId: string): SortDecisions {
  const d = without(current(view), clipId);
  const checked = { ...d.checked };
  delete checked[clipId];
  return { ...d, checked };
}

export function setChecked(
  view: SortView,
  clipId: string,
  value: boolean,
): SortDecisions {
  const d = current(view);
  return { ...d, checked: { ...d.checked, [clipId]: value } };
}

// --- wording -------------------------------------------------------------

/** ``Stage 03``, or ``Stage 03 · Lucky Seven`` when the view names it. */
export function stageLabel(stage: number, view?: SortView): string {
  const label = `Stage ${String(stage).padStart(2, "0")}`;
  const name = view?.stages.find((s) => s.stage_number === stage)?.stage_name;
  return name ? `${label} · ${name}` : label;
}

/** ``42 s``, ``1:42``, ``2 h 05 min``, ``76 days``. */
export function formatSpan(seconds: number): string {
  const s = Math.round(Math.abs(seconds));
  if (s < 60) return `${s} s`;
  if (s < 3600)
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  if (s < 2 * 86400)
    return `${Math.floor(s / 3600)} h ${String(Math.floor((s % 3600) / 60)).padStart(2, "0")} min`;
  return `${Math.round(s / 86400)} days`;
}

export function shooterName(view: SortView, key: string | null): string {
  return view.shooters.find((s) => s.key === key)?.name ?? key ?? "";
}

/** Why the clip landed where it did, or why it did not. */
export function reasonText(view: SortView, clip: SortClipView): string {
  const p = clip.proposal;
  const r = p.reason;
  if (p.decided_by === "user")
    return p.confidence === "skipped" ? "Skipped by you" : "Your choice";
  if (r.stage_from_name) return "Stage number in the file name";
  if (r.stage_time != null && p.stage !== null)
    return `The run is as long as ${shooterName(view, p.shooter)}'s stage time, ${r.stage_time.toFixed(2)} s. Check the clip.`;
  if (r.order_rank !== null && r.order_position !== null && p.stage !== null) {
    const by = EVIDENCE[r.order_evidence ?? ""] ?? "recording order";
    return `${ordinal(r.order_rank)} clip from this camera by ${by}, and stage ${String(p.stage).padStart(2, "0")} is the ${ordinal(r.order_position)} stage ${shooterName(view, p.shooter)} shot. A suggestion: the clock does not say.`;
  }
  switch (r.issue) {
    case "needs_order": {
      const owner = view.cameras.find((c) => c.key === p.camera_key)?.shooter ?? null;
      return `Set the order ${shooterName(view, owner)} shot the stages to place this clip`;
    }
    case "no_timestamp":
      return "No recording time in the file";
    case "needs_anchor":
      return "Camera clock unknown";
    case "outside_match":
      return "Recorded away from the match days";
    case "no_candidate":
      return "No squad score follows it";
    case "ambiguous":
      return `${shooterName(view, p.shooter)} ${stageLabel(p.stage ?? 0)} and ${shooterName(view, r.rival)} ${stageLabel(r.rival_stage ?? 0)} were scored seconds apart`;
    case "conflict":
      return "Another run is on this stage too";
    default:
      break;
  }
  const scored =
    r.lead_seconds !== null
      ? `Scored ${formatSpan(r.lead_seconds)} after the clip started`
      : "";
  return r.run_size > 1
    ? `${scored} · ${r.run_size} cameras on this run`
    : scored;
}

/** Where the file already sits, when it was imported unplaced. */
export function whereNow(view: SortView, clip: SortClipView): string | null {
  const owner = clip.unassigned_in;
  if (owner === null) return null;
  if (clip.proposal.shooter !== null && clip.proposal.shooter !== owner) {
    return `Moves from ${shooterName(view, owner)}`;
  }
  return `Unassigned under ${shooterName(view, owner)}`;
}

/** The camera's clock state for its chip, or null when it needs none. */
export function clockText(camera: SortCamera): string | null {
  switch (camera.clock) {
    case "trusted":
      return null;
    case "needs_anchor":
      return "Clock unknown";
    case "no_timestamps":
      return "No recording times";
    case "fitted":
    case "anchored": {
      // The offset is added to the recorded times: negative means the
      // camera's clock ran ahead.
      const way = camera.offset_seconds < 0 ? "fast" : "slow";
      return `Clock ${formatSpan(camera.offset_seconds)} ${way}`;
    }
  }
}

const SCHEME_NAMES: Record<string, string> = {
  IMG: "Phone",
  PXL: "Pixel",
  VID_datetime: "Action cam",
  datetime: "Phone",
  meta: "Glasses",
  GoPro: "GoPro",
};

export function cameraLabel(camera: SortCamera): string {
  const device =
    camera.model ?? SCHEME_NAMES[camera.scheme] ?? camera.scheme.toUpperCase();
  return camera.folder ? `${device} · ${camera.folder}` : device;
}

// --- reference footage (spec 2026-10-21) ----------------------------------

/** One stage of the match as the compare panel shows it. */
export interface ReferenceTile {
  stage: number;
  name: string;
  /** Footage of the reference shooter on this stage, or none. */
  reference: SortReference | null;
  /** The tile's frame exists. */
  frame: boolean;
  /** The shooter being assigned already has this stage. */
  has: boolean;
}

/** Shooters with reference footage, the most stages first, then by name. */
export function referenceShooters(view: SortView): SortShooterRef[] {
  const count = new Map<string, number>();
  for (const r of view.references)
    count.set(r.shooter, (count.get(r.shooter) ?? 0) + 1);
  return view.shooters
    .filter((s) => (count.get(s.key) ?? 0) > 0)
    .sort(
      (a, b) =>
        (count.get(b.key) ?? 0) - (count.get(a.key) ?? 0) ||
        a.name.localeCompare(b.name),
    );
}

/** The shooter to compare with first: the best other one, else the
 *  assigned shooter's own footage (it shows the stages already covered). */
export function defaultReferenceShooter(
  view: SortView,
  assigning: string,
): string | null {
  const ranked = referenceShooters(view);
  return (ranked.find((s) => s.key !== assigning) ?? ranked[0])?.key ?? null;
}

/** Whether ``shooter`` already has ``stage``: a video in their project, or
 *  a checked clip in this sort other than the one being assigned. */
function hasStage(
  view: SortView,
  shooter: string,
  stage: number,
  clipId: string,
): boolean {
  if (
    view.shooters
      .find((s) => s.key === shooter)
      ?.stages_with_footage.includes(stage)
  )
    return true;
  return view.clips.some(
    (c) =>
      c.clip_id !== clipId &&
      c.checked &&
      c.imported_by === null &&
      c.proposal.shooter === shooter &&
      c.proposal.stage === stage,
  );
}

export function referenceTiles(
  view: SortView,
  referenceShooter: string,
  assigning: string,
  clipId: string,
): ReferenceTile[] {
  return view.stages.map((s) => {
    const reference =
      view.references.find(
        (r) => r.shooter === referenceShooter && r.stage === s.stage_number,
      ) ?? null;
    return {
      stage: s.stage_number,
      name: s.stage_name,
      reference,
      frame: reference?.frame ?? false,
      has: hasStage(view, assigning, s.stage_number, clipId),
    };
  });
}

export function missingCount(tiles: ReferenceTile[]): number {
  return tiles.filter((t) => !t.has).length;
}
