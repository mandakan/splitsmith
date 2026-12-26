"""One shooter's checked stages in every match of the account, read for
``across_matches``. Locally the matches this machine opened recently, hosted
the account's own in one batched docs query, both as the Shooters page reads
them. Writes nothing and does not import ``server``.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from ..across_matches import CheckedMatch, CheckedStage
from ..match_model import Match, is_standard_start
from ..match_project import MatchProject, StageStatus
from .shooter_roster import seen_from_project

logger = logging.getLogger(__name__)


def checked_match(
    project: MatchProject,
    audit_docs: dict[int, dict],
    *,
    match_id: str | None,
    match_name: str,
    match_date: date | None,
    slug: str,
) -> CheckedMatch:
    """The project's stages whose shots a person saved or accepted. Shots
    nobody looked at stay out: one false shot would make two intervals."""
    seen = seen_from_project(project, match_id=match_id, match_name=match_name, slug=slug)
    statuses = project.stage_statuses(audit_docs=audit_docs)
    return CheckedMatch(
        match_id=match_id,
        match_name=match_name,
        match_date=match_date or project.match_date,
        updated_at=seen.updated_at,
        slug=slug,
        shooter_name=seen.name,
        stages=[
            CheckedStage(
                stage_number=s.stage_number,
                stage_name=s.stage_name,
                standard_start=is_standard_start(s.start),
                doc=audit_docs[s.stage_number],
            )
            for s in project.stages
            if statuses[s.stage_number] == StageStatus.audited
        ],
    )


def _once(matches: Iterable[CheckedMatch]) -> list[CheckedMatch]:
    """A match opened from two folders (a copy, a restored backup) counts
    once: the one worked on last."""
    kept: dict[tuple[str, str], CheckedMatch] = {}
    loose: list[CheckedMatch] = []
    for m in matches:
        if m.match_id is None:
            loose.append(m)
            continue
        key = (m.match_id, m.slug)
        if key not in kept or m.updated_at > kept[key].updated_at:
            kept[key] = m
    return [*kept.values(), *loose]


def local_matches(roots: Sequence[Path], shooter_id: int) -> list[CheckedMatch]:
    from ..match_model import load_match_or_legacy

    out: list[CheckedMatch] = []
    for root in roots:
        try:
            match, shooter_roots = load_match_or_legacy(root)
        except Exception as exc:  # noqa: BLE001 -- one unreadable match must not hide the rest
            logger.info("time across matches: skipping %s (%s)", root, exc)
            continue
        for slug, shooter_root in sorted(shooter_roots.items()):
            try:
                project = MatchProject.load(shooter_root)
                if project.selected_shooter_id != shooter_id:
                    continue
                docs = project.audit_docs_from_disk(shooter_root)
                out.append(
                    checked_match(
                        project,
                        docs,
                        match_id=match.match_id,
                        match_name=match.name,
                        match_date=match.match_date,
                        slug=slug,
                    )
                )
            except Exception as exc:  # noqa: BLE001
                logger.info("time across matches: skipping %s (%s)", shooter_root, exc)
    return _once(out)


async def hosted_matches(matches_store: Any, project_state: Any, shooter_id: int) -> list[CheckedMatch]:
    if matches_store is None or project_state is None:
        return []
    names = {row.match_id: row.name for row in await matches_store.list()}
    docs = await project_state.load_docs_for_matches(list(names))
    out: list[CheckedMatch] = []
    for match_id, match_docs in docs.items():
        for slug, doc in match_docs.projects.items():
            if doc.get("selected_shooter_id") != shooter_id:
                continue
            try:
                match_date = Match.model_validate(match_docs.match).match_date if match_docs.match else None
                out.append(
                    checked_match(
                        MatchProject.model_validate(doc),
                        match_docs.audits.get(slug, {}),
                        match_id=match_id,
                        match_name=names.get(match_id, ""),
                        match_date=match_date,
                        slug=slug,
                    )
                )
            except Exception as exc:  # noqa: BLE001 -- one bad doc must not hide the rest
                logger.info("time across matches: skipping %s/%s (%s)", match_id, slug, exc)
    return out


__all__ = ["checked_match", "hosted_matches", "local_matches"]
