"""Global user-config directory (issue #75).

Splitsmith is fundamentally per-project: each match folder is its own
``MatchProject`` with its own scoreboard cache and settings. Anything
cross-project (recent projects, the user's SSI Scoreboard identity, default
preferences) lives here.

On-disk layout::

    <home>/
      config.yaml          # global preferences (theme, default trim mode, ...)
      projects.json        # ordered list of recently-opened MatchProject roots
      scoreboard.json      # SSI Scoreboard identity (shooter_id, display name, base URL)
      cache/               # cross-project caches (reserved; not used yet)

Resolution order for ``<home>``:

1. ``SPLITSMITH_HOME`` env var (any platform): full override.
2. Linux + ``XDG_CONFIG_HOME`` set: ``$XDG_CONFIG_HOME/splitsmith``.
3. Linux fallback: ``~/.config/splitsmith``.
4. macOS / Windows / other: ``~/.splitsmith``.

Set ``SPLITSMITH_DISABLE_USER_CONFIG=1`` to opt out: every read returns an
empty default and every write is a no-op. Same behaviour falls out
naturally when the directory can't be created (permission denied, etc.) --
the module logs a warning once and continues without persisting.

The directory is created lazily on first write. Read paths never create
files. All writes are atomic (tmp file + ``os.replace``) so a crashed
write can't corrupt state.
"""

from __future__ import annotations

import json
import logging
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

import yaml
from pydantic import BaseModel, Field

from . import fs_atomic

logger = logging.getLogger(__name__)

# Bumped when an on-disk schema in this directory changes incompatibly. The
# loader records this on every write so a future migration has a hook.
SCHEMA_VERSION = 1

ENV_HOME = "SPLITSMITH_HOME"
ENV_DISABLE = "SPLITSMITH_DISABLE_USER_CONFIG"
ENV_XDG = "XDG_CONFIG_HOME"

PROJECTS_FILENAME = "projects.json"
SCOREBOARD_FILENAME = "scoreboard.json"
CONFIG_FILENAME = "config.yaml"
CACHE_DIRNAME = "cache"

# Cap recent-projects history. The SPA shows ~5-10; 50 is a comfortable
# ceiling that doesn't grow unbounded for users who churn through projects.
RECENT_PROJECTS_LIMIT = 50


class RecentProject(BaseModel):
    """One entry in ``projects.json``."""

    path: str
    name: str
    last_opened_at: datetime
    # Layout the path resolves to. ``"match"`` = redesign-era match folder
    # (has ``match.json`` at the root, multi-shooter capable). ``"legacy"``
    # = single-shooter project (has ``project.json``). ``None`` covers
    # entries written before this field existed; the picker resolves them
    # at open time. Issue #320.
    kind: str | None = None
    # Stable match id (hosted). When set, the picker/bind resolves the
    # match through Postgres rather than the ephemeral on-disk ``path``,
    # which doesn't survive a redeploy. ``None`` in local mode and for
    # rows written before this field existed.
    match_id: str | None = None


class ProjectsIndex(BaseModel):
    schema_version: int = SCHEMA_VERSION
    projects: list[RecentProject] = Field(default_factory=list)


class ScoreboardIdentity(BaseModel):
    """The user's SSI Scoreboard identity, shared across projects.

    All fields are optional except ``shooter_id`` so the SPA can save a
    partial identity (e.g. user pinned themselves but never set a custom
    base URL). The scoreboard import flow uses this as the default 'me'
    competitor; per-project overrides remain possible (matches where the
    user shoots a different division / club).
    """

    schema_version: int = SCHEMA_VERSION
    shooter_id: int
    display_name: str | None = None
    division: str | None = None
    club: str | None = None
    base_url: str | None = None


class HostedAccountRef(BaseModel):
    """The hosted account this desktop install is linked to (#719).

    Seeded from the device-flow poll and refreshed from
    ``GET /api/sync/whoami`` whenever the SPA reads
    ``GET /api/settings/hosted-sync`` and this desktop process has not
    *attempted* a refresh for ``HOSTED_ACCOUNT_REFRESH_TTL_S`` (#877).
    The timer is on the attempt, not on the age of the stored copy: a
    failed attempt consumes the window too, so a stale copy waits out
    the full TTL before the next try. It lives in memory, so a restart
    refreshes. The refresh goes through the sync surface rather than
    ``/api/me``, which the sync-scoped token this install holds cannot
    reach by design.

    A hosted-side name or email change therefore propagates within one
    TTL window while the app is running, and the stored copy is what the
    chip renders when the host is unreachable.
    """

    id: str
    email: str
    display_name: str | None = None
    device_name: str
    linked_at: datetime


class GlobalPrefs(BaseModel):
    """Global preferences read from ``config.yaml``.

    Tiny on purpose -- only fields that genuinely don't belong on a
    per-project model live here. Add sparingly; per-project state is the
    default and project.json should keep winning ties.
    """

    schema_version: int = SCHEMA_VERSION
    theme: str | None = None
    default_trim_mode: str | None = None
    last_scoreboard_url: str | None = None
    # Desktop-to-hosted sync MVP (#631, Task 9). The hosted server this
    # desktop install pushes matches to, and the bearer token it
    # authenticates with. Both live here rather than in a per-project
    # file - the hosted target is a machine-level setting, not a
    # per-match one. ``hosted_token`` is never echoed back to the SPA
    # verbatim; see ``GET /api/settings/hosted-sync``.
    hosted_base_url: str | None = None
    hosted_token: str | None = None
    # One nested model rather than five flat fields, per this model's own
    # "add sparingly" instruction (#719).
    hosted_account: HostedAccountRef | None = None
    # Desktop auto-sync (spec 2026-09-27). One machine-level off switch;
    # the per-match flag lives in the match's auto_sync.json.
    auto_sync_enabled: bool = True
    # The Audit screen scrubs the trim's 720p rendition (#1192); this
    # machine-level switch brings back the full-resolution trim.
    full_res_scrub: bool = False
    # The What's new entry ids this install has seen (``splitsmith.whats_new``);
    # ``None`` until the first visit after the feature shipped.
    whats_new_seen: list[str] | None = None
    # The shot-detection model set this machine asks for
    # (``ensemble.features.MODEL_SETS``): ``base`` needs no download,
    # ``clap`` adds the 120 MB CLAP model. ``SPLITSMITH_MODEL_SET`` wins.
    detection_model_set: str = "base"
    # The folder the last match was created in (its parent), as_posix: the
    # create page starts there. Local only; hosted owns its own layout.
    last_match_parent_dir: str | None = None


# ---------------------------------------------------------------------------
# Directory resolution
# ---------------------------------------------------------------------------


def is_disabled() -> bool:
    return os.environ.get(ENV_DISABLE, "").strip() not in ("", "0", "false", "False")


def user_config_dir() -> Path:
    """Resolve the user-config directory path. Does not create it."""
    override = os.environ.get(ENV_HOME)
    if override:
        return Path(override).expanduser()
    if sys.platform.startswith("linux"):
        # Per the freedesktop XDG basedir spec, ``XDG_CONFIG_HOME`` MUST
        # be an absolute path. Empty / unset / relative -> fall through
        # to ``~/.config/splitsmith``. A relative value is logged so a
        # mistyped override doesn't fail silently.
        xdg_raw = os.environ.get(ENV_XDG)
        if xdg_raw:
            xdg_path = Path(xdg_raw).expanduser()
            if xdg_path.is_absolute():
                return xdg_path / "splitsmith"
            logger.warning(
                "ignoring %s=%r: XDG basedir values must be absolute paths; falling back to ~/.config",
                ENV_XDG,
                xdg_raw,
            )
        return Path.home() / ".config" / "splitsmith"
    return Path.home() / ".splitsmith"


def _ensure_dir() -> Path | None:
    """Return the directory, creating it if needed. ``None`` if disabled
    or creation failed (permission denied, read-only FS).
    """
    if is_disabled():
        return None
    target = user_config_dir()
    try:
        target.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        logger.warning("Could not create user config dir %s: %s", target, exc)
        return None
    return target


# ---------------------------------------------------------------------------
# Atomic JSON / YAML helpers
# ---------------------------------------------------------------------------


def _atomic_write_text(path: Path, text: str) -> None:
    """Write ``text`` to ``path`` via a temp file + ``os.replace``.

    Mirrors the pattern used by ``MatchProject.save`` so a crashed write
    can never leave a half-written config behind.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        fs_atomic.replace(tmp, path)
    except Exception:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def _read_json(path: Path) -> Any | None:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("Ignoring unreadable user-config file %s: %s", path, exc)
        return None


def _read_yaml(path: Path) -> Any | None:
    try:
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return None
    except (OSError, yaml.YAMLError) as exc:
        logger.warning("Ignoring unreadable user-config file %s: %s", path, exc)
        return None


# ---------------------------------------------------------------------------
# Recent projects
# ---------------------------------------------------------------------------


def _projects_path() -> Path:
    return user_config_dir() / PROJECTS_FILENAME


def _load_projects_index() -> ProjectsIndex:
    if is_disabled():
        return ProjectsIndex()
    raw = _read_json(_projects_path())
    if not isinstance(raw, dict):
        return ProjectsIndex()
    try:
        return ProjectsIndex.model_validate(raw)
    except Exception as exc:
        logger.warning("Discarding malformed %s: %s", PROJECTS_FILENAME, exc)
        return ProjectsIndex()


def _save_projects_index(index: ProjectsIndex) -> None:
    target = _ensure_dir()
    if target is None:
        return
    payload = json.dumps(index.model_dump(mode="json"), indent=2, sort_keys=True)
    try:
        _atomic_write_text(target / PROJECTS_FILENAME, payload)
    except OSError as exc:
        logger.warning("Could not write %s: %s", PROJECTS_FILENAME, exc)


def record_project_open(
    path: Path, name: str, *, kind: str | None = None, match_id: str | None = None
) -> None:
    """Append or refresh a project entry in ``projects.json``.

    Resolves ``path`` so two opens of the same project via different
    relative paths collapse to one entry. Moves the entry to the front
    of the list and trims to ``RECENT_PROJECTS_LIMIT``. No-op if the
    user-config directory is disabled or unwritable.

    ``kind`` records the layout at write time. Today only
    ``"match"`` is written; ``None`` and ``"legacy"`` survive in
    existing on-disk indexes from before Tier 1 step 3 of doc 10
    retired the single-shooter layout, and the picker treats them
    as ``"unknown"`` so the user can prune them.
    """
    if is_disabled():
        return
    resolved = str(Path(path).expanduser().resolve())
    now = datetime.now(UTC)
    index = _load_projects_index()
    remaining = [p for p in index.projects if p.path != resolved]
    updated = [
        RecentProject(path=resolved, name=name, last_opened_at=now, kind=kind, match_id=match_id),
        *remaining,
    ]
    if len(updated) > RECENT_PROJECTS_LIMIT:
        updated = updated[:RECENT_PROJECTS_LIMIT]
    index.projects = updated
    index.schema_version = SCHEMA_VERSION
    _save_projects_index(index)


def get_recent_projects() -> list[RecentProject]:
    """Return the recent-projects list, most-recent first.

    Entries whose ``path`` no longer exists on disk are kept (the issue
    asks us not to auto-prune; the SPA can flag stale entries).
    """
    return list(_load_projects_index().projects)


def remove_recent_project(path: Path) -> bool:
    """Drop one entry from the recent-projects list. Returns ``True`` if
    something was removed. Used by the SPA's "forget this project"
    affordance so users can prune entries the daemon won't auto-delete.
    """
    if is_disabled():
        return False
    resolved = str(Path(path).expanduser().resolve())
    index = _load_projects_index()
    before = len(index.projects)
    index.projects = [p for p in index.projects if p.path != resolved]
    if len(index.projects) == before:
        return False
    _save_projects_index(index)
    return True


# ---------------------------------------------------------------------------
# Scoreboard identity
# ---------------------------------------------------------------------------


def _scoreboard_path() -> Path:
    return user_config_dir() / SCOREBOARD_FILENAME


def load_scoreboard_identity() -> ScoreboardIdentity | None:
    if is_disabled():
        return None
    raw = _read_json(_scoreboard_path())
    if not isinstance(raw, dict):
        return None
    try:
        return ScoreboardIdentity.model_validate(raw)
    except Exception as exc:
        logger.warning("Discarding malformed %s: %s", SCOREBOARD_FILENAME, exc)
        return None


def save_scoreboard_identity(identity: ScoreboardIdentity) -> None:
    target = _ensure_dir()
    if target is None:
        return
    identity = identity.model_copy(update={"schema_version": SCHEMA_VERSION})
    payload = json.dumps(identity.model_dump(mode="json"), indent=2, sort_keys=True)
    try:
        _atomic_write_text(target / SCOREBOARD_FILENAME, payload)
    except OSError as exc:
        logger.warning("Could not write %s: %s", SCOREBOARD_FILENAME, exc)


def clear_scoreboard_identity() -> None:
    if is_disabled():
        return
    path = _scoreboard_path()
    try:
        path.unlink()
    except FileNotFoundError:
        return
    except OSError as exc:
        logger.warning("Could not delete %s: %s", SCOREBOARD_FILENAME, exc)


# ---------------------------------------------------------------------------
# Per-user preference stores (Tier 3 of doc 10)
# ---------------------------------------------------------------------------
#
# The module-level functions above read/write JSON files under
# ``~/.splitsmith/`` -- per-machine state, not per-user-account.
# Hosted SaaS needs these to be per-user Postgres rows; local mode
# keeps the JSON file. The Protocols + JsonStore classes below let
# handlers depend on the abstraction so the hosted-mode backend
# (per-user Postgres rows) can swap in without per-route branching.


class RecentProjectsStore(Protocol):
    """Per-user "recently opened" project index. Powers the picker.

    Methods are async so the hosted-mode backend can run real
    database I/O without the sync-over-async footgun. The local
    JSON impl is trivially async-wrapped -- file I/O is fast enough
    that the cost of awaiting is irrelevant.
    """

    async def list(self) -> list[RecentProject]: ...

    async def record_open(
        self, path: Path, name: str, *, kind: str | None = None, match_id: str | None = None
    ) -> None: ...

    async def remove(self, path: Path) -> bool: ...


class ScoreboardIdentityStore(Protocol):
    """Per-user SSI Scoreboard binding (shooter_id + display name).

    Methods are async for the same reason :class:`RecentProjectsStore`
    is: the hosted-mode backend issues real DB queries and shouldn't
    sync-over-async into the FastAPI event loop. The local JSON impl
    is trivially async-wrapped.
    """

    async def load(self) -> ScoreboardIdentity | None: ...

    async def save(self, identity: ScoreboardIdentity) -> None: ...

    async def clear(self) -> None: ...


class JsonRecentProjectsStore:
    """Local-mode :class:`RecentProjectsStore` -- delegates to the
    module-level functions that read/write
    ``~/.splitsmith/projects.json``. One instance per process
    serves the one operator the local app supports.

    The methods are ``async`` to satisfy the Protocol; the body is
    plain synchronous file I/O (fast enough on local disk that
    offloading to a thread isn't worth the complexity).
    """

    async def list(self) -> list[RecentProject]:
        return get_recent_projects()

    async def record_open(
        self, path: Path, name: str, *, kind: str | None = None, match_id: str | None = None
    ) -> None:
        record_project_open(path, name, kind=kind, match_id=match_id)

    async def remove(self, path: Path) -> bool:
        return remove_recent_project(path)


class JsonScoreboardIdentityStore:
    """Local-mode :class:`ScoreboardIdentityStore` -- delegates to
    the module-level functions that read/write
    ``~/.splitsmith/scoreboard.json``.

    Methods are ``async`` to satisfy the Protocol; bodies are plain
    file I/O.
    """

    async def load(self) -> ScoreboardIdentity | None:
        return load_scoreboard_identity()

    async def save(self, identity: ScoreboardIdentity) -> None:
        save_scoreboard_identity(identity)

    async def clear(self) -> None:
        clear_scoreboard_identity()


# ---------------------------------------------------------------------------
# Global preferences (config.yaml)
# ---------------------------------------------------------------------------


def _config_path() -> Path:
    return user_config_dir() / CONFIG_FILENAME


def load_global_prefs() -> GlobalPrefs:
    if is_disabled():
        return GlobalPrefs()
    raw = _read_yaml(_config_path())
    if not isinstance(raw, dict):
        return GlobalPrefs()
    try:
        return GlobalPrefs.model_validate(raw)
    except Exception as exc:
        logger.warning("Discarding malformed %s: %s", CONFIG_FILENAME, exc)
        return GlobalPrefs()


def save_global_prefs(prefs: GlobalPrefs) -> None:
    target = _ensure_dir()
    if target is None:
        return
    prefs = prefs.model_copy(update={"schema_version": SCHEMA_VERSION})
    payload = yaml.safe_dump(prefs.model_dump(mode="json"), sort_keys=True)
    try:
        _atomic_write_text(target / CONFIG_FILENAME, payload)
    except OSError as exc:
        logger.warning("Could not write %s: %s", CONFIG_FILENAME, exc)
