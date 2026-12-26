import { useEffect, useMemo, type ReactNode } from "react";
import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
  useLocation,
  useParams,
  useSearchParams,
} from "react-router-dom";

import { AppShell } from "@/components/AppShell";
import { DesktopGate } from "@/components/DesktopOnlyNotice";
import { DeveloperShell } from "@/components/developer/DeveloperShell";
import { DropGuard } from "@/components/DropGuard";
import { RootLayout } from "@/components/layout/RootLayout";
import { MatchShell } from "@/components/match/MatchShell";
import { ShareShell } from "@/components/share/ShareShell";
import { DefaultShooterRedirect } from "@/components/match/DefaultShooterRedirect";
import { ModeProvider } from "@/lib/mode";
import { useIsMobile } from "@/lib/useIsMobile";
import { ConfirmProvider } from "@/components/useConfirm";
import { UploadProvider } from "@/lib/uploads";
import { UploadDock } from "@/components/UploadDock";
import { AuthProvider, useAuth } from "@/lib/auth";
import { useDeploymentMode } from "@/lib/features";
import { peekApproveCode, stashApproveCode, takeApproveCode } from "@/lib/deviceApproveStash";
import { ShooterScopedRoute } from "@/components/ShooterScopedRoute";
import { lazyPage } from "@/lib/lazyPage";
import { walkFitsPhone } from "@/lib/walk";
import { RECHECK_SECONDARIES } from "@/lib/beepQueue";
import { useMatchHref } from "@/lib/matchHref";
import { BeepReviewRedirect } from "@/components/match/BeepReviewRedirect";

// Pages load on first navigation (#894); the shells above stay eager.
const Login = lazyPage(() => import("@/pages/Login"), "Login");
const Audit = lazyPage<{ fixture?: { path: string; videoPath: string | null } | null }>(
  () => import("@/pages/Audit"),
  "Audit",
);
const MobileAudit = lazyPage<{ fixture?: { path: string; videoPath: string | null } | null }>(
  () => import("@/pages/MobileAudit"),
  "MobileAudit",
);
const MobileBeepReview = lazyPage<{ recheck?: boolean; start?: string | null; recheckHref?: string }>(
  () => import("@/pages/MobileBeepReview"),
  "MobileBeepReview",
);
const Coach = lazyPage(() => import("@/pages/Coach"), "Coach");
const Breakdown = lazyPage(() => import("@/pages/Breakdown"), "Breakdown");
const MobileBreakdown = lazyPage(() => import("@/pages/MobileBreakdown"), "MobileBreakdown");
const Compare = lazyPage(() => import("@/pages/Compare"), "Compare");
const CreateMatch = lazyPage(() => import("@/pages/CreateMatch"), "CreateMatch");
const Design = lazyPage(() => import("@/pages/Design"), "Design");
const DesktopApprove = lazyPage(() => import("@/pages/DesktopApprove"), "DesktopApprove");
const DevCorpus = lazyPage(() => import("@/pages/dev/DevCorpus"), "DevCorpus");
const DevFixtureDetail = lazyPage(() => import("@/pages/dev/DevFixtureDetail"), "DevFixtureDetail");
const DevRetrain = lazyPage(() => import("@/pages/dev/DevRetrain"), "DevRetrain");
const DevReviewQueue = lazyPage(() => import("@/pages/dev/DevReviewQueue"), "DevReviewQueue");
const DevValidate = lazyPage(() => import("@/pages/dev/DevValidate"), "DevValidate");
const DevModels = lazyPage(() => import("@/pages/dev/DevModels"), "DevModels");
const ExportRoute = lazyPage(() => import("@/pages/Export"), "ExportRoute");
const Home = lazyPage(() => import("@/pages/Home"), "Home");
const FootageSort = lazyPage(() => import("@/pages/FootageSort"), "FootageSort");
const Ingest = lazyPage(() => import("@/pages/Ingest"), "Ingest");
const MergeMatches = lazyPage(() => import("@/pages/MergeMatches"), "MergeMatches");
const Pick = lazyPage(() => import("@/pages/Pick"), "Pick");
const TakeOverview = lazyPage(() => import("@/pages/TakeOverview"), "TakeOverview");
const PromoteReview = lazyPage(() => import("@/pages/PromoteReview"), "PromoteReview");
const AdminWorkers = lazyPage(() => import("@/pages/AdminWorkers"), "AdminWorkers");
const AdminAccess = lazyPage(() => import("@/pages/AdminAccess"), "AdminAccess");
const Account = lazyPage(() => import("@/pages/Account"), "Account");
const You = lazyPage(() => import("@/pages/You"), "You");
const AcrossMatches = lazyPage(() => import("@/pages/AcrossMatches"), "AcrossMatches");
const Shooters = lazyPage(() => import("@/pages/Shooters"), "Shooters");
const StageDetails = lazyPage(() => import("@/pages/StageDetails"), "StageDetails");
const Results = lazyPage(() => import("@/pages/Results"), "Results");
const ResultsStage = lazyPage(() => import("@/pages/ResultsStage"), "ResultsStage");
const ShareHighlights = lazyPage(() => import("@/pages/share/ShareHighlights"), "ShareHighlights");
const Review = lazyPage(() => import("@/pages/Review"), "Review");

/* The legacy Lab page is deleted (#331 final task). Every legacy Lab URL
 * family redirects to the dev-mode corpus / fixture-detail pages that
 * replaced it, carrying location.search along (a pinned ``?match=`` must
 * survive the bounce -- see Pick.tsx's postBindTarget and
 * DeveloperShell's matchContext, both of which pin the chosen match as
 * a query param). Navigate's ``to`` prop takes the full location object
 * for this reason; a bare path string would drop the search. */
function RedirectLegacyLab() {
  const { search } = useLocation();
  return <Navigate to={{ pathname: "/dev/corpus", search }} replace />;
}

function RedirectLegacyLabSlug() {
  const { slug } = useParams<{ slug: string }>();
  const { search } = useLocation();
  return <Navigate to={{ pathname: `/dev/review/${slug ?? ""}`, search }} replace />;
}

/* The fixture-detail workbench moved from /dev/corpus/:slug to
 * /dev/review/:slug: labeling is review work, and the old home made the
 * stepper snap back to step 01 whenever the queue's "Label" link was
 * followed. Old bookmarks and stale deep-links bounce here, keeping
 * search (?match / ?q / ?filter drive prev/next subset walking). */
export function RedirectCorpusSlug() {
  const { slug } = useParams<{ slug: string }>();
  const { search } = useLocation();
  return <Navigate to={{ pathname: `/dev/review/${slug ?? ""}`, search }} replace />;
}

/* The pre-dev-mode ``/lab(/:slug)`` bookmarks land on the same targets
 * as the ``/dev/legacy/lab(/:slug)`` family above. */
function RedirectLabSlug() {
  return <RedirectLegacyLabSlug />;
}

/* Triage and Jobs left the nav (UX PR 8). Their match-scoped URLs land
 * on Overview, which carries the accept / audit actions and the flag
 * count, and whose progress strip opens the jobs drawer. */
function RedirectToOverview() {
  const { matchId } = useParams<{ matchId?: string }>();
  return <Navigate to={matchId ? `/match/${matchId}/` : "/pick"} replace />;
}

/* Beep review keeps its phone surface (the card-pager MobileBeepReview,
 * slice 3, #326 follow-up). On desktop the queue folded into Audit as its
 * step 1 (UX PR 5), so the route redirects there for one release. */
function BeepReviewRoute() {
  const isMobile = useIsMobile();
  const [params] = useSearchParams();
  const href = useMatchHref();
  // ``?recheck=secondaries&start=<slug::stage::video>``: the recheck pass
  // over secondary beeps (lib/beepQueue.recheckOrder).
  return isMobile ? (
    <MobileBeepReview
      recheck={params.get("recheck") === RECHECK_SECONDARIES}
      start={params.get("start")}
      recheckHref={`${href("beep-review")}?recheck=${RECHECK_SECONDARIES}`}
    />
  ) : (
    <BeepReviewRedirect />
  );
}

/* Audit joins beep review as a match-scoped screen with a real mobile
 * surface (mobile audit design, 2026-08-12). Below 768 px this renders
 * the wrapped-row MobileAudit; the desktop screen stays behind
 * DesktopGate untouched. */
export function AuditRoute() {
  const isMobile = useIsMobile();
  return isMobile ? (
    <MobileAudit />
  ) : (
    <DesktopGate screen="Audit">
      <Audit />
    </DesktopGate>
  );
}

/* Breakdown on a phone (spec 2026-10-17): reviewing proposals. Below
 * 768 px this renders MobileBreakdown; the desktop workspace stays behind
 * DesktopGate. */
export function BreakdownRoute() {
  const isMobile = useIsMobile();
  return isMobile ? (
    <MobileBreakdown />
  ) : (
    <DesktopGate screen="Breakdown">
      <Breakdown />
    </DesktopGate>
  );
}

/** The fixture editor needs a desk; its review walk fits a phone. */
/* A corpus fixture reviewed in the Audit page's workspace (spec
 * 2026-10-14): ``?fixture=<json path>&video=<source path>``, the paths the
 * review queue holds. A phone gets the phone's Audit page. */
function FixtureAuditRoute() {
  const isMobile = useIsMobile();
  const [params] = useSearchParams();
  const path = params.get("fixture");
  const video = params.get("video");
  const target = useMemo(() => (path ? { path, videoPath: video } : null), [path, video]);
  if (!target) return <Navigate to="/dev/review" replace />;
  if (isMobile) return <MobileAudit key={target.path} fixture={target} />;
  return (
    <DesktopGate screen="Fixture review" links={false}>
      <Audit key={target.path} fixture={target} />
    </DesktopGate>
  );
}

function ReviewRoute() {
  const [params] = useSearchParams();
  return (
    <DesktopGate screen="Fixture editor" links={false} allowOnMobile={walkFitsPhone(params)}>
      <Review />
    </DesktopGate>
  );
}

function Standby() {
  return (
    <div
      className="grid min-h-dvh place-items-center bg-bg"
      role="status"
      aria-label="Loading"
    >
      <span className="font-mono text-xs uppercase tracking-[0.16em] text-subtle">
        Standby...
      </span>
    </div>
  );
}

/* Auth gate. Blocks the app on the initial ``/api/me`` resolve so an
 * anonymous hosted visitor never flashes protected chrome, then:
 *  - ``authed`` (hosted, when the session cookie resolves) -> render the app,
 *  - ``anon`` (hosted, signed out) -> redirect to /login, except when
 *    already there.
 * Local mode is NEVER redirected: the login surface is hosted-only, so even
 * if ``/api/me`` fails for a transient reason in local mode (which would set
 * status to ``anon``), the desktop user must not be stranded on /login. The
 * mode check is the hard guarantee; ``/api/me`` returning the loopback user
 * is the normal-case reason status stays ``authed`` there. */
function AuthGate({ children }: { children: ReactNode }) {
  const { status } = useAuth();
  const { mode, resolved } = useDeploymentMode();
  const location = useLocation();

  // Device-flow pickup (#719). Whether to redirect has to be decided
  // synchronously, in THIS render, using the render-safe peek -- not an
  // effect. This used to matter because the ordinary route tree's own
  // catch-all raced the pickup with an async getHealth()-driven redirect
  // to /pick (both wrote history with ``replace``); that race is gone now
  // that the catch-all is a synchronous <Navigate> (#739). The peek stays
  // synchronous regardless, since {children} mounting for even one commit
  // before a pending pickup is handled would still be wrong - it is kept
  // for the reasons that remain: StrictMode stash semantics (see the
  // effect below) and mode-independence (see the comment further down).
  //
  // Consuming the stash (the actual sessionStorage mutation) is a
  // separate, effect-only step below: takeApproveCode() is a
  // read-then-remove side effect, so it cannot run in the render body --
  // StrictMode double-invokes render on mount, and the first (discarded)
  // invocation would consume the stash before the second (committed) one
  // ever saw it, silently defeating the redirect. The effect is gated on
  // the same peeked value, so its own StrictMode double-invoke (mount ->
  // cleanup -> mount) just consumes it once and then no-ops.
  //
  // Deliberately NOT gated on deployment mode. useDeploymentMode()
  // starts at "local" and flips async once /api/server/features lands,
  // so a mode check here is a race against /api/me: if auth resolves
  // first, the local-mode early return below mounts the ordinary tree,
  // the catch-all navigates off "/", and by the time mode flips the
  // pathname no longer matches - the only pickup window this feature
  // gets, missed, with a dead code left to ambush a later visit. The
  // check bought nothing anyway: sessionStorage is
  // origin-scoped and stashApproveCode() only ever runs on the hosted
  // anonymous path, so a local install cannot hold a stash (pinned by a
  // test in App.routes.test.tsx). The unresolved-mode gate below (#734)
  // still applies to everything else: it stops the ordinary tree from
  // mounting on the provisional "local" default, closing the same race
  // for every other mode-dependent feature.
  const pendingPickupCode =
    status === "authed" && location.pathname === "/" ? peekApproveCode() : null;

  useEffect(() => {
    if (pendingPickupCode) takeApproveCode();
  }, [pendingPickupCode]);

  // Public share views are token-authorized server-side; the session
  // gate has no say there. Bypass before the loading branch so a share
  // link renders without waiting on /api/me.
  if (location.pathname.startsWith("/share/")) return <>{children}</>;
  if (status === "loading") return <Standby />;
  // Ahead of the local-mode early return on purpose: see the comment on
  // pendingPickupCode. A pending pickup implies a stash, which only the
  // hosted anonymous path can ever write.
  if (pendingPickupCode) {
    return <Navigate to={`/desktop/approve?code=${pendingPickupCode}`} replace />;
  }
  // Hold the route tree until the deployment mode has genuinely resolved
  // (#734). Mounting on the provisional "local" default lets mode-gated
  // surfaces fire local-only requests against a hosted server and
  // reintroduces the mount-then-navigate races described above for every
  // future mode-dependent feature. The share and pickup branches stay
  // above this line: neither depends on mode, and the pickup must win
  // the first commit regardless of how slow /api/server/features is.
  if (!resolved) return <Standby />;
  // Desktop is never gated -- no login route, no redirect, whatever /api/me did.
  if (mode === "local") return <>{children}</>;
  if (status === "anon" && location.pathname !== "/login") {
    // Device-flow codes have to survive the login round trip (#719): the
    // magic link returns to "/" with no query string, so park the code
    // before we lose it.
    if (location.pathname === "/desktop/approve") {
      const code = new URLSearchParams(location.search).get("code");
      if (code) stashApproveCode(code);
    }
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export function App() {
  return (
    <ModeProvider>
      <AuthProvider>
        <ConfirmProvider>
          <UploadProvider>
            <UploadDock />
            <DropGuard />
          <BrowserRouter>
            <AuthGate>
            <Routes>
              <Route path="login" element={<Login />} />
          {/* Public share surface (#349): token-authorized, read-only,
              mobile-friendly. Mirrors the match results subtree shape so
              useMatchHref("results", ...) round-trips inside the share.
              Deliberately outside RootLayout (#550) -- an anonymous
              share visitor must never see an account menu or mode
              switch. */}
          <Route path="share/:token" element={<ShareShell />}>
            <Route index element={<Navigate to="results" replace />} />
            <Route path="results" element={<Results />} />
            <Route path="results/:slug/:stage" element={<ResultsStage />} />
            <Route path="highlights/:slug" element={<ShareHighlights />} />
            {/* Compare-behind-a-token (#700): read-only, desktop-only.
                isShareView() (lib/shareView) gates the operator-only
                affordances (Audit/Coach tabs, audit CTAs) off this
                mount; api plumbing needs no changes here since
                scopeRequestPath already rewrites Compare's fetches into
                the share prefix. */}
            <Route
              path="compare/:stage"
              element={
                <DesktopGate screen="Compare">
                  <Compare />
                </DesktopGate>
              }
            />
          </Route>

          <Route element={<RootLayout />}>
          {/* Picker: no context sidebar, inherits the global bar. */}
          <Route path="pick" element={<Pick />} />
          <Route path="pick/new" element={<DesktopGate screen="Match creation" links={false}><CreateMatch /></DesktopGate>} />
          <Route path="pick/merge" element={<DesktopGate screen="Match merge" links={false}><MergeMatches /></DesktopGate>} />
          {/* Admin surfaces are server-wide, not project-scoped. They
              used to route through AppShell purely because it was the
              only shell left that would take them, which meant no
              account menu and an empty sidebar. They nest directly
              under RootLayout now (#550). */}
          <Route path="admin/workers" element={<AdminWorkers />} />
          <Route path="admin/access" element={<AdminAccess />} />
          {/* Account settings (#867). Under RootLayout for the same
              reason the admin surfaces are: server-wide, not
              project-scoped. Hosted-only - the page itself redirects to
              /pick in local mode. */}
          <Route path="account" element={<Account />} />
          {/* You (spec 2026-10-08): both modes, not project-scoped. */}
          <Route path="you" element={<You />} />
          {/* Everyone you have filmed (spec 2026-10-09): both modes, account level. */}
          <Route path="shooters" element={<Shooters />} />
          {/* One shooter's time over every match: yours without an id. */}
          <Route path="time" element={<AcrossMatches />} />
          <Route path="time/:shooterId" element={<AcrossMatches />} />
          {/* Device-flow approval screen (#719). Under RootLayout so it
              carries the account chip -- the operator needs to see which
              account they are approving for. */}
          <Route path="desktop/approve" element={<DesktopApprove />} />
          {/* Canonical match-scoped surfaces (#353 Phase 3 PR C). All
              shooter / stage / overview / picker-within-match routes
              live under ``/match/:matchId/...``. Bare match-scoped paths
              fall through to the catch-all below and land on /pick. */}
          <Route path="match/:matchId">
            <Route element={<MatchShell />}>
              <Route index element={<Home />} />
              {/* Footage renders inside the shell like every other page
                  (UX PR 6); the Shooters page folded into it, so its
                  route redirects here for one release. */}
              <Route path="ingest/:slug" element={<ShooterScopedRoute element={<Ingest />} />} />
              <Route path="ingest" element={<Ingest />} />
              <Route path="shooters" element={<Ingest />} />
              <Route path="footage-sort/:scanId" element={<FootageSort />} />
              <Route
                path="stage-details/:slug"
                element={<ShooterScopedRoute element={<StageDetails />} />}
              />
              <Route path="stage-details" element={<DefaultShooterRedirect base="stage-details" />} />
              <Route
                path="audit/:slug"
                element={<ShooterScopedRoute element={<AuditRoute />} />}
              />
              <Route
                path="audit/:slug/:stage"
                element={<ShooterScopedRoute element={<AuditRoute />} />}
              />
              <Route path="audit" element={<DefaultShooterRedirect base="audit" />} />
              <Route path="compare/:stage" element={<DesktopGate screen="Compare"><Compare /></DesktopGate>} />
              <Route
                path="coach/:slug"
                element={<ShooterScopedRoute element={<DesktopGate screen="Coach"><Coach /></DesktopGate>} />}
              />
              <Route
                path="coach/:slug/:stage"
                element={<ShooterScopedRoute element={<DesktopGate screen="Coach"><Coach /></DesktopGate>} />}
              />
              <Route path="coach" element={<DefaultShooterRedirect base="coach" />} />
              {/* Breakdown (#1371): the optional region and interval editor.
                  A phone reviews proposals (BreakdownRoute); Coach stays
                  desktop only. */}
              <Route path="breakdown/:slug" element={<ShooterScopedRoute element={<BreakdownRoute />} />} />
              <Route path="breakdown/:slug/:stage" element={<ShooterScopedRoute element={<BreakdownRoute />} />} />
              <Route path="breakdown" element={<DefaultShooterRedirect base="breakdown" />} />
              <Route path="beep-review" element={<BeepReviewRoute />} />
              {/* Take overview: carve-up review for one multi-stage raw
                  recording. :filename is the raw video's basename. */}
              <Route
                path="take/:slug/:filename"
                element={<ShooterScopedRoute element={<DesktopGate screen="Take review"><TakeOverview /></DesktopGate>} />}
              />
              <Route
                path="export/:slug"
                element={<ShooterScopedRoute element={<ExportRoute />} />}
              />
              <Route
                path="export/:slug/:stage"
                element={<ShooterScopedRoute element={<ExportRoute />} />}
              />
              {/* The compare grid is Export's third mode now (UX PR 8);
                  the slug-less route lands on the lead shooter's export. */}
              <Route path="export" element={<DefaultShooterRedirect base="export" />} />
              <Route path="results" element={<Results />} />
              <Route
                path="results/:slug/:stage"
                element={<ShooterScopedRoute element={<ResultsStage />} />}
              />
              {/* Triage's actions live on the Overview rows and Jobs is the
                  progress strip + drawer (UX PR 8); both routes redirect
                  for one release. */}
              <Route path="triage" element={<RedirectToOverview />} />
              <Route path="jobs" element={<RedirectToOverview />} />
            </Route>
          </Route>
          {/* Developer mode (#331). All four workflow steps sit under the
              cyan-accented DeveloperShell, plus the legacy Lab
              redirects below (the Lab page itself is deleted). */}
          <Route element={<DeveloperShell />}>
            <Route path="dev" element={<Navigate to="/dev/corpus" replace />} />
            <Route path="dev/corpus" element={<DesktopGate screen="Developer tools" links={false}><DevCorpus /></DesktopGate>} />
            <Route path="dev/corpus/:slug" element={<RedirectCorpusSlug />} />
            {/* The review queue fits a phone: Continue and a list (DevReviewQueue). */}
            <Route path="dev/review" element={<DesktopGate screen="Developer tools" links={false} allowOnMobile><DevReviewQueue /></DesktopGate>} />
            <Route path="dev/review/:slug" element={<DesktopGate screen="Developer tools" links={false}><DevFixtureDetail /></DesktopGate>} />
            <Route path="dev/validate" element={<DesktopGate screen="Developer tools" links={false}><DevValidate /></DesktopGate>} />
            <Route path="dev/retrain" element={<DesktopGate screen="Developer tools" links={false}><DevRetrain /></DesktopGate>} />
            <Route path="dev/models" element={<DesktopGate screen="Developer tools" links={false}><DevModels /></DesktopGate>} />
            {/* Legacy Lab redirects (#331 final task) so old dev-mode
                bookmarks/links don't 404. */}
            <Route path="dev/legacy/lab" element={<RedirectLegacyLab />} />
            <Route path="dev/legacy/lab/:slug" element={<RedirectLegacyLabSlug />} />
          </Route>
          {/* Fixture editor + design system stay AppShell-mounted: the
              editor is a single-purpose tool that the dev review queue
              links into via /review?fixture=..., and /_design is the
              token palette browser. */}
          <Route element={<AppShell />}>
            <Route path="review/audit" element={<FixtureAuditRoute />} />
            <Route path="review" element={<ReviewRoute />} />
            <Route path="promote-review" element={<DesktopGate screen="Promote review" links={false}><PromoteReview /></DesktopGate>} />
            <Route path="_design" element={<DesktopGate screen="Design system" links={false}><Design /></DesktopGate>} />
            {/* Legacy redirects so old bookmarks don't 404. */}
            <Route path="lab" element={<RedirectLegacyLab />} />
            <Route path="lab/:slug" element={<RedirectLabSlug />} />
          </Route>
          </Route>
          {/* Catch-all: /api/health retired the bound-state concept, so a
              bare or unknown path has exactly one destination - the
              picker. Synchronous on purpose: an async redirect here is
              what used to race effect-driven navigation (#739). */}
          <Route path="*" element={<Navigate to="/pick" replace />} />
            </Routes>
          </AuthGate>
          </BrowserRouter>
          </UploadProvider>
        </ConfirmProvider>
      </AuthProvider>
    </ModeProvider>
  );
}
