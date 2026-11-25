# TAS experiment and record workflow

Use an **experiment** for a question and a **record** for a verified full-run improvement. Read [frame rules](FRAME_RULES.md), [trick setups](WR_TRICKS.md), and [toolchain setup](SETUP.md) before designing a search.

## Start a problem

1. Allocate the next unused `E###` ID and a short folder name, such as `experiments/E002-4-2-camera-offset/`. IDs stay stable even if the hypothesis changes.
2. Copy `templates/experiment/` into that folder. Fill `experiment.json` and `README.md`: baseline record, hypothesis, setup horizon, success metric, search limits, and reproducible starting state.
3. Use a branch such as `experiment/E002-4-2-camera-offset` when doing search work. Keep reusable tool changes separate from experiment-specific changes.
4. Run `python3 scripts/update_progress.py` and commit the defined problem before searching.

An earlier flag touch is a diagnostic. Measure the intended next-section start and, eventually, the full-run finish. Preserve partial gains and useful camera, subpixel, enemy, or timer states that can enable later gains.

## Catalog attempts

Keep search code/configuration and compact useful results in the experiment. `results.csv` separates local, next-section, and full-run savings; leave unmeasured values empty. Keep only selected input movies under `candidates/`. Put exhaustive trial output, generated binaries, large logs, savestates, and videos under ignored `local/experiments/E###/`.

Update the README with the tested bounds and conclusion. “No gain within these inputs and this horizon” is a useful result; it does not prove the strategy impossible. Set the metadata status to `planned`, `active`, `paused`, `no_gain`, `partial_gain`, `candidate`, `promoted`, `completed`, or `inconclusive`, and regenerate progress.

Commit meaningful research steps, for example:

```text
E002: define 4-2 camera-offset hypothesis
E002: add bounded search and candidate logging
E002: document local gains without crossing the boundary
```

## Promote a full-run improvement

1. Compare against the current best record using the same category and calibrated finish event. Replay the complete candidate from the original start in the pinned FCEUX setup. An ending screen or shorter FM2 file alone is insufficient timing evidence.
2. Prepare the next `R###` bundle using `templates/record/`, initially under ignored `local/staging/`. Add the full `movie.fm2`, explanation, exact validation commands/results, hashes, toolchain settings, and artifact metadata.
3. Fill `manifest.json`. `movie.input_frames` describes the file; `timing.frames` is the independently validated score. Set `verification_status` to `verified`, both validation booleans to `true`, and `timing.calibration.status` to `verified` only when evidence supports them. Report paths are relative to the bundle.
4. Move the completed bundle to `records/R###/`. Link its experiment IDs and parent record; update each experiment's `record_ids` and status. Run the progress generator and its check mode.
5. Commit the complete promotion together with the updated index and graph, then tag that commit `record/R###`. Describe the actual verified saving, for example `R001: verify 1-frame improvement from E002`.

Keep promoted evidence immutable: preserve the canonical movie, measured timing, parent, and original validation/toolchain. Append follow-up reports or media transparently in later commits, retaining the original evidence. External `publication_status` may be updated with a cited decision and an explicit commit; regenerate progress afterward. Never silently rewrite a result or invent a record directory for an unverified candidate. A project best is a WR candidate until independently recognized.

`R000` is the frozen adoption snapshot. [E001](../experiments/E001-timing-calibration/README.md) subsequently calibrated the pinned setup's finish convention and the 8-4 underwater arrival. Follow [TIMING.md](TIMING.md) when verifying candidates. Use `completed` for finished measurement tasks such as E001; use `no_gain` for bounded searches that found no improvement.

## Evidence and progress

Commit FM2 inputs, small scripts/configs, summaries, manifests, and small relevant evidence. Keep ROMs, emulator binaries, trial dumps, and videos out of ordinary Git. Attach a record's video to its tagged GitHub release when available; record its URL and checksum in `artifacts.json`. Each artifact item has `kind`, a bundle-relative `path` or external `url`, `sha256`, and `description`. Mark ignored local files as local-only. An empty `items` array means no artifacts have been registered; do not add fake example assets. Append later media entries in documented commits without replacing prior evidence.

The machine-readable sources are `experiments/*/experiment.json` and `records/*/manifest.json`. Do not hand-edit generated `PROGRESS.md` or `docs/assets/tas-history.svg`:

```sh
python3 scripts/update_progress.py
python3 scripts/update_progress.py --check
```

The README graph tracks the adopted baseline and verified project improvements by `recorded_at`; it is not a reconstruction of all historical TAS records. Keep publication dates separate. A record promotion must update the graph in the same commit.
