"""Your own music tracks (``splitsmith.music``): files on this computer, so
every route is desktop only (``route_scope.LOCAL_ONLY_ROUTES``)."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .. import music
from .. import waveform as waveform_helpers
from ..runtime import runtime

router = APIRouter()


class MusicTracks(BaseModel):
    tracks: list[music.Track]


@router.get("/api/music")
def list_music() -> MusicTracks:
    """Every track kept on this computer."""
    return MusicTracks(tracks=music.list_tracks())


@router.post("/api/music", status_code=201)
def upload_music(file: Annotated[UploadFile, File()]) -> music.Track:
    """Keep a song. 413 past the size cap, 422 for a file with no music."""
    if file.size is not None and file.size > music.MAX_BYTES:
        raise HTTPException(status_code=413, detail=f"The file is larger than {music.MAX_BYTES // 2**20} MB.")
    with tempfile.TemporaryDirectory(prefix="splitsmith-music-") as folder:
        source = Path(folder) / "upload"
        with source.open("wb") as out:
            shutil.copyfileobj(file.file, out, 1024 * 1024)
        try:
            return music.add_track(
                source, Path(file.filename or "Track").stem, ffmpeg_binary=runtime().ffmpeg_binary
            )
        except music.MusicTooLargeError as exc:
            raise HTTPException(status_code=413, detail=str(exc)) from None
        except music.MusicError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None


@router.get("/api/music/{track_id}/audio", response_class=FileResponse)
def music_audio(track_id: str) -> FileResponse:
    """The track, for the page to play (range requests answered)."""
    try:
        return FileResponse(music.track_path(track_id), media_type="audio/flac")
    except music.MusicError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None


@router.get("/api/music/{track_id}/peaks")
def music_peaks(
    track_id: str, bins: Annotated[int, Query(ge=16, le=16_384)] = 4096
) -> waveform_helpers.PeaksResult:
    """The song's waveform, for lining it up with the video."""
    try:
        return waveform_helpers.ensure_peaks(music.track_path(track_id), bins)
    except music.MusicError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None


@router.delete("/api/music/{track_id}", status_code=204)
def delete_music(track_id: str) -> None:
    try:
        music.remove_track(track_id)
    except music.MusicError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except PermissionError:
        # Windows, while an export or the page has it open.
        raise HTTPException(status_code=409, detail="The track is in use. Try again shortly.") from None
