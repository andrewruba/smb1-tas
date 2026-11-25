# TAS research workflow

Before designing, implementing, or running a TAS search, read:

- [Iteration workflow](docs/WORKFLOW.md) and [current progress](PROGRESS.md)
- [Frame rules and scoring](docs/FRAME_RULES.md)
- [Current WR trick setups](docs/WR_TRICKS.md)
- [Verified toolchain and playback](docs/SETUP.md)
- [Verified local game code and search ideas](docs/GAME_CODE.md)
- [Acceleration and collision state reference](docs/ACCELERATION.md)
- [Baseline movement profile and ranked setup hypotheses](experiments/E006-baseline-profile/HYPOTHESES.md)

## Organize each problem

Use the verified disassembly to inspect relevant input filtering, collision,
physics, and timing branches when forming a hypothesis. Separate code facts
from untested ideas; confirm the decisive state in emulator evidence.

Prefer the [bounded input harness](docs/HARNESS.md) for most bounded input
experiments: generate a config, run `scripts/try_inputs.py`, and inspect its
results and exported movies. It is a starting point, not a requirement; use a
custom script when the experiment needs features it lacks and document why. This project permits simultaneous Left+Right and Up+Down;
keep those masks intact in search, export, and replay.

- Allocate a stable `E###` ID under `experiments/E###-problem/` using the experiment
  template. Define the parent record, hypothesis, setup horizon, objective,
  starting state, and search bounds before trials.
- Keep experiment-specific scripts/configuration, selected candidate FM2s, compact
  results, and bounded conclusions together. Keep reusable tools in `scripts/`.
- Update `experiment.json` and the experiment README after meaningful findings,
  including negative results and partial gains. Keep trial dumps and video in
  ignored `local/experiments/E###/`. Do not claim an untested strategy is impossible.
- Commit meaningful milestones with the experiment ID; separate shared tooling
  changes from findings. Use an experiment branch for search work.

## Score and promote honestly

Use comparable next-section start times for pre-final levels. Earlier flag
contact alone is not a run-time gain. Track interval phase and the distance to
an earlier boundary; retain useful partial gains and setup states. For final 8-4,
use the calibrated baseline finish convention, not the later ending-screen check.

- Keep unverified candidates in their experiments. Only promote a new full-run
  project best after replay from the original start in pinned FCEUX and timing
  verification against the same category and calibrated finish event.
- Use the completed [E001 timing calibration](experiments/E001-timing-calibration/README.md)
  and [timing reference](docs/TIMING.md). The published finish is the displayed
  axe endpoint, not last active input or the earlier internal victory trigger.
- Create `records/R###/` from the record template: canonical `movie.fm2`, explanation,
  parent and experiment IDs, independent timing, hashes, toolchain, validation,
  and artifact references. Keep external publication status separate from local
  verification; a locally verified improvement is not automatically an accepted WR.
- Preserve promoted movie/timing/parent/original evidence. Append later media or
  external decisions in explicit commits rather than silently replacing evidence.
- Commit the promotion and updated progress together, then tag that commit
  `record/R###`. Never invent future record points or successful results.

## Keep history current

The source of truth is `records/*/manifest.json` and
`experiments/*/experiment.json`. Do not hand-edit `PROGRESS.md` or
`docs/assets/tas-history.svg`. Run `python3 scripts/update_progress.py` after
catalog changes and `python3 scripts/update_progress.py --check` before committing.
When changing the generator, run `python3 -m unittest discover -s tests`.
Metadata checks do not replace replay and timing evidence.

Commit selected FM2s and small evidence, not ROMs, emulator binaries, videos,
savestates, or exhaustive logs. Link release-hosted video with checksums from the
record bundle; keep local-only evidence clearly labeled.
