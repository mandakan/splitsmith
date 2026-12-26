# Development

For working on splitsmith itself. To use it, [download the app](../README.md#download).

`SPEC.md` holds the technical specification and `CLAUDE.md` the code conventions and design priorities.

## Set up

You need `uv`, `ffmpeg`, Node.js 22 and `pnpm`.

```bash
git clone https://github.com/mandakan/splitsmith.git
cd splitsmith
uv sync
(cd src/splitsmith/ui_static && pnpm install && pnpm build)
uv run splitsmith ui
```

For live reload while working on the interface, run `uv run splitsmith ui` and, beside it, `pnpm dev` in `src/splitsmith/ui_static`.

The desktop app is an Electron shell around the same engine, in `desktop/`. `CSC_IDENTITY_AUTO_DISCOVERY=false desktop/build.sh` builds it unsigned.

## Tests

```bash
uv sync --all-groups                             # adds test tools, torch and the model export tools
uv run pytest -q
uv run pytest -q -m integration                  # the tests that run ffmpeg
uv run pytest -q -n0 tests/test_beep_detect.py   # one process, for debugging
```

The suite runs in parallel by default. The interface has its own tests: `pnpm test` in `src/splitsmith/ui_static`, and in `desktop/` for the desktop shell and the website's functions.

## Configuration

Defaults live in `src/splitsmith/config.py`. Give `single`, `detect` or `process` a YAML file with `--config` to change some of them:

```yaml
beep_detect:
  min_amplitude: 0.05       # raise when other noise is taken for the beep
shot_detect:
  onset_delta: 0.07         # lower when shots are missed
  min_gap_ms: 80
video_match:
  tolerance_minutes: 15
output:
  trim_buffer_seconds: 5.0
  trim_mode: lossless       # or audit
```

`trim_mode` decides how a stage is cut:

- `lossless` (the command line's default) copies the video as it is. It is instant and keeps the source's keyframes, often 1 to 4 seconds apart.
- `audit` (what the app uses) re-encodes with a keyframe every 15 frames, so scrubbing in the browser lands close to the pointer. The audio is copied either way, so detection hears the same thing.

Each audit trim also gets a 720p `_web.mp4` beside it, which the hosted app and share links stream.

The command line writes a `.wav` beside each source video so a second run is faster.

## Detection models

Two model sets ship, chosen with `SPLITSMITH_MODEL_SET` or in the app:

| Set | Download | Used by |
|---|---|---|
| `base` | None | The local app, by default |
| `clap` | About 120 MB, from `models.splitsmith.app` into `~/.splitsmith/models/` | The hosted app, and local users who turn on the audio model |

If the `clap` files are missing, detection uses `base`. Everything runs on ONNX Runtime. torch and transformers are only needed to rebuild the models and for the experimental visual voter (`SPLITSMITH_ENABLE_VOTER_E=1`).

The method is in [METHODOLOGY.md](METHODOLOGY.md), and what each camera's audio does in [cameras.md](cameras.md).

## Audited fixtures

The detector is calibrated on real stage audio in `tests/fixtures/`. Each fixture is a WAV from beep to last shot, and a JSON with hand-checked shot times and where the audio came from.

The JSON files are in git. The WAVs are not, apart from one smoke fixture, because they hold other shooters' recordings. `tests/fixtures/audio.lock.json` lists them, and `scripts/fixture_audio.py fetch` downloads them for those with access. Without access, the tests that need them are skipped. Source videos are never in git.

After adding fixtures, rebuild the calibration and the models:

```bash
uv sync --all-groups
uv run python scripts/build_ensemble_artifacts.py
```

`splitsmith ui --lab` opens the Lab for evaluating and tuning the detector. See [LAB.md](../LAB.md).

## Screenshots

The README uses the website's pictures in `site/img/`. `site/README.md` says how each was made. Retake them after a visible change to the interface.

## Releases

[release-please](https://github.com/googleapis/release-please) keeps a release pull request open from the conventional commits on `main`. Merging it tags the release, and the Release workflow then publishes to PyPI (with trusted publishing), pushes the container images, deploys the hosted app and attaches the Linux and Windows apps.

The Mac app is signed on the maintainer's machine with `desktop/release.sh`, so its file appears on the release later. The download links and the app's update check offer a version only once its file is there.
