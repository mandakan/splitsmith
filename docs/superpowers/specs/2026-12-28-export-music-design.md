# Music on an export (design, 2026-12-28)

Put your own song on the rendered match video. **A** adds the song and mixes
it so the shooting stays in front. **B** shows the song against the video and
lines a moment in it up with a beep. A ships and is used on a real match
before B starts.

Issues: #1248 (parked, this replaces its design), #676 (grid loudness), epic
#1240. Mockup: https://lumet.dev/sgj9irpm9gni (private)

## Why

Music is one of the two things people went to Final Cut for (spec
2026-10-06). We know where every beep and shot is, so the part that is slow
by hand (lowering the music under each stage, landing the drop on a beep) can
be done for the user.

**Goals**: a finished video with music, without leaving splitsmith; no hand
work to keep the shots audible; changing the song does not re-encode video.

**Not goals**: a general editor. One song, no cutting, no keyframes, no
second music track. No music library or starter pack. No music in FCPXML or
FCP7 XML (both frozen, #1240); someone who wants more control edits there. No
music in the highlight reel yet.

## Approaches

1. **Mix in the pass after the render** (`audio_dress`). The pass exists for
   Look sounds: it reads `<stem>-timeline.json`, copies the video and
   re-encodes only the audio. *Chosen.*
2. Mix at the stitch, as #1248 said. It saves one AAC encode, but the stitch
   does not yet know what was really written (a skipped card moves everything
   after it), and it puts sound rules in two renderers.
3. Mix in each segment. It breaks the segment cache: a new song would render
   every stage again.

For placing the song in B:

1. **An anchor**: "0:48 in the song is stage 3's beep". *Chosen.* It is
   resolved against the timeline that was actually written, so it still holds
   when a card is longer, a stage is left out or a transition changes.
2. An offset in seconds from the start. Simple, and wrong after any of those.

# A. Music

## A1. Tracks (`splitsmith/music.py`, `ui/music_api.py`)

A track is a file on this computer, like a LUT (`grade.add_user_lut`).

- Stored as `<user_config_dir>/music/<slug>-<12hex>.flac` (named by the
  source's bytes, so the same file twice is one track) with a `.json` beside
  it: label, duration, integrated loudness, peak.
- Import converts to FLAC, 48 kHz stereo 16 bit, first audio stream only
  (cover art dropped). One format plays in every webview and loses nothing
  before the final AAC. Anything ffmpeg reads is accepted. Limits: 300 MB in,
  30 minutes. The upload streams to a partial file, never into memory.
- Loudness is measured at import (`ebur128`) and the song is brought to
  -16 LUFS before the user's volume, so 0 dB means the same for every song.
- Routes, all in `LOCAL_ONLY_ROUTES`: `GET /api/music`, `POST /api/music`
  (413 too large, 422 not readable as audio), `GET /api/music/{id}/audio`
  (range requests), `DELETE /api/music/{id}`. An id is matched against a
  strict pattern before it becomes a path.

**Desktop only, in A and B.** Hosted would mean keeping copies of other
people's music on our storage, which is a decision of its own. The hosted
Export page and the phone's "render on my desktop" form have no Music group,
and `check_match_export` refuses the field when hosted. The phone's request
does not carry a track.

## A2. The request

`MatchExportRequest.music: MusicBed | None = None`

```python
class MusicBed(BaseModel):
    track: str                                   # the id
    start_at: float = 0.0                        # seconds into the song
    volume_db: float = 0.0                       # -12..6
    during_stages: Literal["low", "silent"] = "low"
```

- `ExportPresetBody` gets `music_volume_db` and `music_during_stages`. The
  track and its start are the match's own, never in a preset.
- The page remembers the match's choice in `localStorage` per match and
  shooter, so exporting again does not lose it. A remembered track that was
  deleted reads as None.
- An unknown track is a 400 before anything renders.

## A3. Where it plays

- From the end of the intro clip to the start of the outro clip. Those clips
  bring their own sound. With neither: the whole video.
- A song shorter than that plays again from 0:00.
- Fade in 0.5 s, fade out 3 s.
- With music on, a Look's `bed` cues are left out (Broadcast has a theme) and
  its `play` cues stay.

**Ducking comes from the timeline, not a compressor.** `TimelineEntry` gets
`action_end: float | None`, the last shot on the video's clock.
`music.envelope(entries, bed) -> tuple[tuple[float, float], ...]` is pure and
returns (time, gain) points:

| | |
|---|---|
| Down | 0.4 s ramp, finished 0.5 s before the beep |
| Held | to 0.5 s after the last shot; -14 dB for Low, silence for Silent |
| Up | 1.2 s ramp |
| No shots on the stage | held to the end of the stage |
| Next stage closer than 2 s | stays down between them |

These are constants in one place, to be tuned by ear before A ships.

ffmpeg draws it as `volume='<piecewise linear>':eval=frame` after
`asetnsamples=n=256`, written as a balanced tree of `if`s. It stays on the
command line: 40 stages is under 12 000 characters and Windows takes 32 000.

## A4. The mix and its level

One ffmpeg pass mixes Look sounds and music, so the audio is encoded once
after the stitch, not twice.

#1248 planned `loudnorm` to -14 LUFS. **That does not work on gunshots.**
Measured 2026-12-28 on ten real stages from the fixture set (5:48, silent
gaps for cards, Broadcast's theme as the music):

| | Loudness | True peak |
|---|---|---|
| Stages alone | -18.7 LUFS | -0.5 dBTP |
| With ducked music | -18.0 | -0.2 |
| Gain aimed at -14, plain limiter | -16.2 | **+1.1** |
| Gain aimed at -14, limiter at 4x rate | -16.3 | -1.5 |
| `loudnorm`, two passes, linear asked for | falls back to dynamic | |

Shots already sit at full scale, so a linear gain has no room, and dynamic
`loudnorm` rides the level up and down between shots. Instead: measure, one
fixed gain aimed at -14 LUFS (at most +12 dB), then `alimiter` at -1.5 dB at
192 kHz. It lands between -14 and -16 depending on how hard the shots hit the
limiter (-14.1 on the four stages of the listening samples, peak -1.2 dBTP
after AAC). The level is measured with the user's volume left out: measured
in, turning the music down raised everything again and undid half of it.

Only an export with music is levelled. One without is byte for byte what it
was. The envelope was checked on a tone: -4.7 dB half way down, -14.0 at the
beep and at the last shot, back to 0 after the release. Nobody has listened
to any of this yet.

**When the mix fails** the render is kept, the export says "Music left out"
and why, and a chained YouTube upload does not run: the user asked for music,
and a published video cannot be swapped.

**Changing the song** re-exports with every segment from the cache, so it
costs the stitch and the mix.

## A5. The page

A Music group between Look and Details, only for a single shooter's MP4 (and
the grid from A6). Folded summary: "Night drive, low during stages", or
"None".

| Row | Control | Help |
|---|---|---|
| Track | select with None, Add track, Remove | Use music you have the rights to. YouTube can mute or block a video that has other music. |
| Start in song | `m:ss`, Listen | |
| Volume | slider, -12 to +6 dB | |
| During stages | Low, Silent | Drops from the beep to the last shot, then comes back. |

Rows after Track show only with a track chosen. Listen plays the song from
the start point in the page; it does not play the mix. Tracks are kept in
blocks of 4096 samples: Safari cannot decode ffmpeg's own 4608. Copy goes through
`conventions/copy.md`.

## A6. The grid

- `compare/mp4_grid` writes the same timeline sidecar: each stage's shared
  beep, and `action_end` as the last shot of any shooter.
- Music goes on track 1 (the mix) only. The shooters' own tracks are copied
  untouched, with names and default flags kept.
- Desktop grids only, for the reason in A1. #676 stays open for grids
  without music.

# B. Line it up

## B1. The anchor

```python
class MusicAnchor(BaseModel):
    song_at: float                                # the moment in the song
    to: Literal["start", "beep", "time"] = "start"
    stage_number: int | None = None               # for "beep"
    video_at: float | None = None                 # for "time": a free drag
```

`MusicBed.anchor: MusicAnchor | None = None` replaces `start_at` when set;
`start_at` is the same as `song_at` on `start`, so nothing saved from A
changes meaning. The song may start after the video does: it is silent
before. A beep on a stage that is not in the export falls back to the start
and says so, on the page before exporting and in the result.
`TimelineEntry` gets `stage_number` for this (`stage_index` counts the
export's stages, not the match's).

## B2. The plan route

`POST /api/shooters/{slug}/export/plan`, the export's own body, answers the
spine without rendering: items (kind, label, stage number, start, end, beep,
action end), total length, and the music's offset and envelope.

`mp4_render.plan_timeline` is already pure, but the composition it needs is
built inside `match_exports.export_match`, about 400 lines with the render in
the same function. That part moves out to `build_composition(...)`, used by
both. **This is the largest risk in B**: it is its own PR and changes no
output. A stage not trimmed yet is planned from stage time plus pads and
marked as an estimate.

The strip may be a few frames off when a card is later skipped. The export is
not, because it resolves the anchor against what was written.

## B3. The strip

Built on `components/timeline/Timeline` (2026-10-09), so zoom, pan, ruler and
playhead behave as in Coach and Audit. It sits in the Music group:

- **Video** track: cards and stages as blocks, each beep as a line, beep to
  last shot shaded.
- **Song** track: the waveform (`waveform_helpers.ensure_peaks`), drawn over
  itself at the level it will play, so the ducking is visible. One marker.
- Dragging the song moves it. The marker snaps to a beep or the start within
  8 px. Arrow keys move it 0.1 s, with Shift 1 s.
- **Move marker here** puts the marker at the playhead.
- Under it, the same thing as fields: Line up `0:48.0` with `Stage 3, the
  beep`. Everything the drag does can be done there, and it replaces Start in
  song.

## B4. Listening

Play runs the stages' existing audit audio and the song together in the page
with the envelope from the plan, so what is heard follows the same points as
the export. Both are decoded and scheduled on one `AudioContext` clock, the
song in 20 s parts. (Planned as two media elements kept in step; measured in
WebKit an element's reported time is up to 0.45 s from what it plays, so they
cannot be. The buffers are sample-exact in both engines.) Cards are silent, and the strip
does not play Look sounds or the limiter. Must be tried in WebKit and in the
packaged Mac app, not only in Chromium.

# Order of work

| PR | What | Ships alone |
|---|---|---|
| A-1 | Tracks: store, import, routes | no UI |
| A-2 | Envelope, mix, level, request field | |
| A-3 | The Music group, presets, what's new | **yes** |
| A-4 | The grid | yes |
| B-1 | `build_composition` moved out, plan route | no change seen |
| B-2 | Anchor and strip | yes |
| B-3 | Listening | yes |

**Between A-2 and A-3**: three real match videos with music for the owner to
hear (Low and Silent, two different songs). The envelope constants and level
are set there.

**Before B-1**: A has been used on a real match. If the start point alone is
enough in practice, B stops here.

# Tests

- `envelope`: ramps, a stage without shots, two stages close together, intro
  and outro, Silent. Pure.
- The mix on a real clip: level at the beep, the last shot and after the
  release; true peak under -1 dBTP; video stream copied; an export without
  music has the argv it had before.
- An anchor resolves to the same beep with a card skipped, a stage removed
  and a transition added (B).
- Plan against written timeline, item by item, for one export of each shape
  (B).
- Routes 404 hosted; ids that are not ids are refused; no music in the phone
  request.
- `api.exportBodies.test.ts` for the new fields; the group in Chromium and
  WebKit.

# Risks

- **Rights.** A user can put any song on a video. The page says so where the
  song is chosen; splitsmith ships none and stores none on our servers.
- **Taste.** -14 dB and the ramps are guesses until heard.
- **Two languages, one envelope** (B): the page plays the server's points and
  never computes its own.
- **Old sidecars** have no `action_end`. Only a mix right after a render uses
  music, so none is read for it.
