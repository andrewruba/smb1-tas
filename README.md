# smb1-tas

Scripts and experiments to improve **Super Mario Bros. NES, NTSC any% with warps**.
Original project code is MIT licensed; this repository is private.

## TAS improvement history

![Frames saved against the published baseline over project checkpoint dates](docs/assets/tas-history.svg)

The graph tracks the adopted baseline and verified project improvements. Dates
mean adoption or promotion in this project, not the original publication date.
Candidates and local-only gains stay in the experiment catalog until verified.

**[Progress and record lineage](PROGRESS.md)** · **[Next research plan](docs/NEXT_RESEARCH.md)** · **[Iteration workflow](docs/WORKFLOW.md)**

The starting benchmark is [R000: HappyLee's published run](records/R000-happylee-baseline/README.md):
**17,868 frames / 4:57.310 TAS timing** (4:54.032 RTA). Its
[TASVideos publication](https://tasvideos.org/1715M) dates to 2011-01-06; this
project adopted it on 2026-11-25. [E001](experiments/E001-timing-calibration/README.md)
calibrates the displayed axe endpoint and the 8-4 underwater arrival; see the
[timing reference](docs/TIMING.md).

## Repository structure

```text
PROGRESS.md                   generated record and experiment index
experiments/E###-problem/      hypotheses, search code, results, candidates
records/R###/                 verified improvement bundles and provenance
records/R000-happylee-baseline/ published reference and existing evidence
templates/experiment/         starting files for a new research question
templates/record/             promotion bundle template
docs/                         workflow, mechanics, timing, setup, history graph
scripts/                      shared replay, verification, and catalog tools
movies/reference/             ignored downloaded reference inputs
local/                        ignored traces, video, savestates, scratch output
roms/, external/, .venv/       ignored ROMs, third-party tools, build environment
```

## Begin an iteration

Read [frame rules and scoring](docs/FRAME_RULES.md), the
[WR trick reference](docs/WR_TRICKS.md), [verified game-code guide](docs/GAME_CODE.md),
[baseline profile and setup hypotheses](experiments/E006-baseline-profile/README.md),
and [agent instructions](AGENTS.md).
Allocate an experiment ID, copy `templates/experiment/`, and define its baseline,
setup horizon, success criterion, and search bounds before running trials.

Commit meaningful hypotheses, tooling changes, and bounded findings. Promote a
verified full-run gain into a new record bundle with its canonical `movie.fm2`,
plain-language explanation, validation, and media references. The
[workflow](docs/WORKFLOW.md) defines promotion checks and `record/R###` tags.

After catalog changes, regenerate the index and graph in the same commit:

```sh
python3 scripts/update_progress.py
python3 scripts/update_progress.py --check
```

The generator validates catalog consistency and movie integrity; it does not perform a
TAS replay or independently establish the truth of a timing claim.

## Try an input idea

The [small headless harness](docs/HARNESS.md) reuses a branch savestate, tries
explicit input edits, logs RAM and optional target-event observations, and exports
full candidate FM2s. Opposite directions are allowed. Run its demonstration with:

```sh
python3 scripts/try_inputs.py --config templates/experiment/search.json --out local/harness-smoke-001
```

Use a new output directory each time. Results are exploratory; calibrated finish
measurement and full FCEUX verification are required before claiming a record gain.

## Local tools

FCEUX **2.8.0** is installed through Homebrew; the native **nesl** headless runner
is built under `external/nesl/`. See the [setup guide](docs/SETUP.md) and
[toolchain metadata](toolchain.json) for exact versions and checksums.

```sh
./scripts/fceux.sh
./scripts/replay_baseline.sh "$PWD/roms/Super Mario Bros. (Japan, USA).nes"
python3 scripts/smoke_nesl.py
```

Use nesl for candidate searches and FCEUX for complete-run verification. Earlier
flag contact alone does not establish a gain; measure the next section and the
calibrated finish. Keep useful negative results and partial setups cataloged.

## Assets and license

Commit original scripts, selected FM2 inputs, small evidence, and manifests.
Keep videos under ignored `local/` while working, then attach them to the record's
GitHub release and store links/checksums in `artifacts.json`. ROMs, downloaded
reference inputs, emulator binaries, and exhaustive trial output stay local.

Original project code is [MIT licensed](LICENSE). External tools, reference movies,
and game assets retain their own terms and attribution.
