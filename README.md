# splitsmith

Your camera already heard every shot. Splitsmith finds the start beep and each shot in your IPSC stage videos, so you can check your splits, see where the time went, compare with your squad and cut the match into a finished video.

It runs on your own machine: macOS, Windows or Linux. Nothing is uploaded unless you choose to sync, share or publish.

## Download

| Your computer | | Then |
|---|---|---|
| **Mac** with Apple silicon (M1 or later), macOS 13 or later | **[Download for Mac](https://splitsmith.app/download/mac)** | Open the file and drag Splitsmith to Applications. |
| **Windows** 10 or 11, 64-bit | **[Download for Windows](https://splitsmith.app/download/windows)** | Run the file. If Windows warns you, choose More info, then Run anyway: the installer is not signed yet. |
| **Ubuntu** 22.04 or later, **Debian** 12 or later | **[Download for Ubuntu and Debian](https://splitsmith.app/download/ubuntu)** | Run `sudo apt install ./splitsmith-desktop_*_amd64.deb` in the download folder. |
| **Other Linux**, 64-bit Intel or AMD | **[Download for Linux](https://splitsmith.app/download/linux)** | Make the file executable and run it. |

That is all you need. The app tells you when there is a new version.

[Watch the 90 second tour](https://youtu.be/WRlgT0Bkggo) or see more at [splitsmith.app](https://splitsmith.app).

![Match overview: every stage with its footage, beep, shots, audit state, draw, average split and time](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/hero-overview.png)

## Your first match

1. **Create a match.** Find it on SSI Scoreboard, or choose Manual setup and import the results PDF from Shoot'n Score It. Stages, times and scores are filled in.
2. **Add footage.** Point it at a folder of videos from any number of cameras.
3. **Confirm the beeps.** Shot detection then runs on each stage.
4. **Audit the shots.** The splits are ready to analyse and export.

## Your squad on one screen

Film the same stage with your squad and watch the runs side by side, all starting on the beep. Four shooters make a 2 x 2 grid.

**Live, in the app and on [my.splitsmith.app](#hosted-app).** Play, scrub and jump to the beep with everyone in sync. Mute or hide a shooter, switch layout, and see every shot, the stage times and the gaps.

![Compare: four shooters in a 2 x 2 grid with a leaderboard, and every shot on one time axis](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/compare-live.webp)

**Shared with a link.** Your squad opens the same view in a browser on a computer, with no account and nothing to install.

![The shared view: the same four runs, leaderboard and shot lanes, without the editing tools](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/compare-shared.webp)

**As a finished video.** Export one stage or the whole match as an MP4 with each shooter's shot count and splits, and a summary after each stage. It takes up to 16 shooters.

![Two frames of the exported video: four runs with shot count and split, then each shooter's stage summary](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/compare-video.webp)

*Names in the pictures are made up, and each run is shown as a still.*

## What it does

### Prepare

**Create a match** from SSI Scoreboard, from a results PDF, or by typing the stages in. If Scoreboard is down or cannot show a match, New match shows how to get the PDF. Stage times, scores and shooting order can also be typed or pasted under Stage details.

**Sort footage** by scorecard times. Each video goes to the shooter and stage whose scorecard was entered right after it, and you check the list before importing. If a camera's clock is wrong, name one of its clips and the rest follow. The sort needs a match with scorecard times and runs in the local app. More in [Adding footage](#adding-footage).

![Footage sort: clips proposed for each shooter and stage, with the reason for each](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/footage-sort.png)

### Review

**Confirm the beep.** Splitsmith places it on the start of your timer's tone. A spectrogram and a filter for the tone help when a shot or a voice covers it. Once the primary camera's beep is confirmed, the other cameras' beeps are found from it.

![Beep step: the timer's tone in a spectrogram above the audio](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/beep.webp)

**Audit the shots** on the stage audio. Reject an echo, add a missed shot or move a marker, which snaps to the start of the shot. Flags point at what looks wrong. A second camera plays in a corner of the video on the same clock.

![Audit: thirty shot markers on the stage audio, two of them flagged](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/waveform.webp)

### Analyse

- **Splits:** time, split and type for every shot, in step with the video.
- **Breakdown:** draw, movement, reloads and activations as regions on a timeline. Splitsmith proposes draw, movement and reloads. You keep them, drag an edge or draw your own.
- **Coach:** where the time went on each stage, set against your own match, with notes on stages and shots.
- **Your time:** the same across every match you have checked: the seconds each kind of interval costs you against your own best quarter, and the slowest ones to look at.
- **Compare:** [your squad on one screen](#your-squad-on-one-screen), playing in sync.

![Breakdown: draw, movement and reload proposals under the shots](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/breakdown.webp)

![Coach: a stage's time split into draw, movement, transitions and fire](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/budget.webp)

### Deliver

Start from a preset (Final Cut bundle, YouTube match video, Quick trims or Compare grid) or save your own.

| Output | What you get |
|---|---|
| **MP4** | One stage or the whole match, with an animated clock, shot count and splits, cards, summaries, transitions and a colour grade |
| **Compare grid** | [Your squad](#your-squad-on-one-screen) in one video, up to 16 shooters, each starting on the beep |
| **Highlight reel** | A trailer of your best moments, once every stage is audited and broken down |
| **Final Cut Pro** | An FCPXML timeline with a marker per shot and the other cameras synced |
| **Premiere and Resolve** | The timeline as FCP 7 XML |
| **Trims, CSV and report** | Lossless cuts around each run, the splits as a table, and what looked odd |

Videos can be wide, or upright for Shorts and Reels. An MP4 can go straight to YouTube with chapters, captions and a thumbnail.

A **Look** sets the style of the video. Splitsmith, Broadcast and Clean are included, and you can make your own with your colours, fonts and logos. In the desktop app you can also edit the card templates and add your own sounds and colour LUTs: see [Making a Look](https://github.com/mandakan/splitsmith/blob/main/docs/looks/authoring.md).

![Export: choosing a Look and cards, with a preview beside them](https://raw.githubusercontent.com/mandakan/splitsmith/main/site/img/export.webp)

## Adding footage

Choose **Add footage** on the Footage page.

1. **Pick a folder or files.** Subfolders are included. A file you already imported is recognised and skipped.
2. **Check the proposals.** Clips of the same run from several cameras are grouped, the head cam first. Confident proposals are ticked, and every row gives its reason.
3. **Answer what is under Needs you.** This is where a camera with an unknown clock, or a clip that fits two runs, ends up. You can name a clip's run, say whose camera it is, or compare the clip with a shooter who is already sorted.
4. **Import** everything, or one shooter at a time. An existing primary camera is never replaced.

You can leave a sort and continue it later from the Footage page. A match without scorecard times uses a plain import per shooter, as does the hosted app.

## Hosted app

[my.splitsmith.app](https://my.splitsmith.app) is the same app in your browser. It is by invitation: [request an invite](https://splitsmith.app/#hosted).

- **Sync** a match from your computer to your account. Breakdown edits travel both ways.
- **Use your phone** to confirm beeps, audit shots and review Breakdown proposals.
- **Share** a match or a stage with a link. Viewers need no account, and on a computer they can play the squad grid too. You can revoke the link at any time.
- **Get comments** from a coach or squadmate.

## How detection works

The beep is chosen by a trained ranker and placed on the start of the timer's tone. For shots, every sharp onset after the beep is a candidate. A trained classifier, one for head cams and one for handheld cameras, scores each candidate, and the stage's shots are then chosen together, using the rhythm of real splits and the stage time. Each shot is timed where its sound starts to rise.

The detector is trained on match audio with every shot checked by hand, from the maintainer's stages and a few squadmates'. It still makes mistakes, which is why every stage has an audit step.

Read more: [method](https://github.com/mandakan/splitsmith/blob/main/docs/METHODOLOGY.md), [what each camera's audio does](https://github.com/mandakan/splitsmith/blob/main/docs/cameras.md) and [architecture diagrams](https://github.com/mandakan/splitsmith/blob/main/docs/architecture/DIAGRAMS.md).

## What is downloaded later

- **The renderer** (Chromium, about 260 MB) is fetched on first start. It draws the overlay and cards in exported videos.
- **Shot detection needs no download** and works offline. An optional audio model (about 120 MB) improves it a little on head cameras. Turn it on under Settings on a match's Overview.

## Where your data is

Settings and downloads live in `~/.splitsmith` (`%USERPROFILE%\.splitsmith` on Windows), shared with the command line version. Each match is a folder where you choose to put it. Your original videos are never changed.

## Troubleshooting

- **The overlay or cards are missing:** choose Install renderer on the Export page.
- **Too many shots, or one after the stage time:** often an echo or another bay. Reject them in Audit.
- **No markers in Final Cut Pro:** the timeline is FCPXML 1.10. Update Final Cut Pro.

Something else? [Open an issue](https://github.com/mandakan/splitsmith/issues).

## For developers

**Just want to use splitsmith? [Download the app](#download).** You need nothing from here on.

[![PyPI version](https://img.shields.io/pypi/v/splitsmith.svg)](https://pypi.org/project/splitsmith/)
[![Python versions](https://img.shields.io/pypi/pyversions/splitsmith.svg)](https://pypi.org/project/splitsmith/)
[![License](https://img.shields.io/pypi/l/splitsmith.svg)](https://github.com/mandakan/splitsmith/blob/main/LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/mandakan/splitsmith/ci.yml?branch=main&label=ci)](https://github.com/mandakan/splitsmith/actions/workflows/ci.yml)

### Install with uv

This is the same app without the desktop window: it opens in your browser. You need [uv](https://docs.astral.sh/uv/getting-started/installation/), and `ffmpeg` and `ffprobe` on PATH:

| | uv | ffmpeg |
|---|---|---|
| macOS | `brew install uv` | `brew install ffmpeg` |
| Linux | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `sudo apt install ffmpeg` |
| Windows | `winget install --id=astral-sh.uv -e` | `winget install --id=Gyan.FFmpeg -e` |

```bash
uv tool install splitsmith
splitsmith ui                # opens the app in your browser
```

Upgrade with `uv tool upgrade splitsmith`.

The desktop app can also give you the `splitsmith` command: choose Splitsmith > Install command line tool on a Mac. The Ubuntu and Debian package installs it for you.

### Commands

The command line covers scripting and single clips:

```bash
splitsmith single --video stage3.mp4 --time 14.74 \
    --stage-name "Per told me to do it" --stage-number 3 --output ./analysis
```

This writes a lossless trim, a splits CSV, an FCPXML timeline and a report:

```
analysis/
  stage3_per-told-me-to-do-it_trimmed.mp4
  stage3_per-told-me-to-do-it_splits.csv
  stage3_per-told-me-to-do-it.fcpxml
  stage3_per-told-me-to-do-it_report.txt
```

`single`, `detect` and `process` use a simpler detector than the app, so expect more false positives. Delete those rows in the CSV and run `splitsmith fcpxml` to rebuild the timeline.

| Command | What it does |
|---|---|
| `ui` | Start the app in your browser |
| `detect` | Print the beep and shots of one video, writing nothing |
| `single` | Trim, splits, timeline and report for one video |
| `process` | The same for a folder of videos and a stage JSON |
| `fcpxml` | Rebuild a timeline from an edited splits CSV |
| `overlay` | Render a transparent overlay for an audited stage |
| `match` | Export a match video or highlight reel, write trims, merge projects |
| `compare` | Export a multi-shooter grid timeline |
| `looks` | Make, check and preview Looks |
| `youtube` | Connect a channel and upload |
| `project` | Back up a project or move it to another machine |
| `clean` | Free disk space. Shows the plan first |
| `fetch-models` | Download the optional audio model ahead of time |
| `mcp` | Let an AI assistant drive a match over the Model Context Protocol |
| `serve`, `worker`, `agent` | Server roles, see [Run your own server](#run-your-own-server) |
| `lab`, `review`, `audit-prep`, `audit-apply` | Detector development |

Add `--help` to any command, or see the [command reference](https://github.com/mandakan/splitsmith/blob/main/docs/COMMANDS.md). Detection and trim settings can be changed with `--config file.yaml`: see [Configuration](https://github.com/mandakan/splitsmith/blob/main/docs/DEVELOPMENT.md#configuration).

If `process` stops with "Ambiguous stages", two videos fit the same stage. Use `single` for those stages.

### Run your own server

One container image, for amd64 and arm64, runs every server role:

```bash
docker pull ghcr.io/mandakan/splitsmith:latest     # :X.Y.Z pins a release, :edge follows main
```

- `serve` runs the hosted web app and API on Postgres and S3 storage.
- `worker` runs its jobs.
- `agent` lends a machine at home, with or without a GPU, to a hosted server. See [Self-hosted workers](https://github.com/mandakan/splitsmith/blob/main/docs/self-hosted-workers.md).

To try the whole stack on your own machine, with Postgres and MinIO included:

```bash
git clone https://github.com/mandakan/splitsmith.git
cd splitsmith
docker compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d
```

It answers on http://localhost:5174. This compose file has fixed passwords and is for trying things out, not for production.

### Contributing

Splitsmith is built for IPSC shooters, by one, and is actively developed. Pull requests that fit that use are welcome. [Development](https://github.com/mandakan/splitsmith/blob/main/docs/DEVELOPMENT.md) covers setup, tests, the detector's training data and releases.

## Licence

[MIT](https://github.com/mandakan/splitsmith/blob/main/LICENSE). Splitsmith is not affiliated with Shoot'n Score It.
