# Milestones and bounded continuations

`scripts/try_inputs_v2.py` is a separate, versioned runner. The original
`try_inputs.py` and its pinned Lua worker remain unchanged. V2 uses controller
inputs and complete in-memory native savestates; it neither changes game memory
nor treats RAM equality as complete machine-state equivalence. Original-start
FCEUX and the calibrated displayed endpoint remain the promotion authority.

## Configuration contract

All frame numbers are one-based FM2 rows; `branch_frame` rows have already been
consumed. Root trials use the existing nonoverlapping, whole-mask edit format.
Reset/power commands are forbidden anywhere in an evaluated suffix. Both
controllers are assigned on every update, including replay controls.

Required top-level fields:

- `schema_version`: exactly 2.
- `branch_frame`, `end_frame`, `trials`: root batch as in v1. An automatic
  `baseline` episode is included; explicit no-op trials remain distinct entries.
- `milestones`: named first-match events. Each has `id`, `kind`, `start_frame`,
  `end_frame`, and `when`; optional `previous` tests the preceding frame's RAM.
  Kinds are `diagnostic`, `section`, and `internal_finish`. Conditions map RAM
  addresses to a byte or `{ "min": byte, "max": byte }`. All conditions must
  match. A milestone records the first qualifying after-frame sample within its
  window for each episode. A condition already true at the branch is allowed
  only if a later window or a `previous` condition deliberately identifies it;
  events are sampled only after advancing a frame.
- `references`: milestone ID to `{ "label", "frame", "kind", "movie_sha256",
  "evidence_path", "evidence_sha256" }`. Evidence paths are repository-relative
  regular files, checked against their hashes. The reference is independent of
  the edited parent. Its kind must match the milestone. These are native
  diagnostic deltas, never certified time savings. A displayed-finish kind is
  intentionally unavailable.
- `continuations`: a finite list, each containing `id`, `from_trial`,
  `at_milestone`, `end_frame`, and `trials`. The source is one named root trial
  or `baseline`; nested continuations are not supported. If that root never
  reaches the milestone, the family is reported as skipped. Every child edit
  must start after the milestone's latest possible frame. Children inherit
  the selected root's complete movie, with their own edits taking precedence.
- `limits`: `max_episodes` and `max_emulated_frames`. Validation calculates a
  conservative bound including the original prefix, all root/child evaluations,
  repeated baseline, and independent child-prefix replay checks. The configured
  limits must cover that bound and cannot exceed 10,000 episodes / 50,000,000
  updates. Episodes count logical root/child histories; replay controls have a
  separate derived `max_control_replays` bound. Every control update is included
  in the frame budget. Runtime counters enforce the limits as well.

Optional `watches` maps additional field names to RAM addresses. Standard
movement, room and timing fields are included automatically. Optional
`trace_windows` is a list of `{ "start_frame", "end_frame" }` intervals;
only these diagnostic frames produce full-RAM trace rows. Milestone and
terminal snapshots are always written. Trace windows must be nonoverlapping.
Configuration fields are strict; unknown keys and invalid scalar types fail.

## Execution and evidence

The runner captures a complete live savestate when a continuation checkpoint
matches. It evaluates all root episodes, then restores each selected checkpoint
for its predeclared children. It exports a full FM2 for every evaluated episode.
After every child evaluation it replays that exact composed history from the
original branch and compares every post-checkpoint RAM sample and frame counter,
event sequence, and terminal result. These checks validate the saved-state path
and exported input construction; RAM checks are not a claim of cross-core or
complete-machine equality. The original baseline is also repeated frame by
frame after all evaluations.

There is no on-disk savestate persistence or RAM-based pruning in this version.
An exported movie plus the pinned original prefix reconstructs a checkpoint.
Native instruction hooks are not used until their bindings receive separate
conformance testing.

Outputs in a fresh directory:

- `run.json`: complete input/tool hashes, source provenance, bounds, counters,
  references, candidate hashes and status, including failures.
- `episodes.csv`: source, checkpoint, terminal state and first failure signal.
- `milestones.csv`: first event frame, full RAM snapshot, reference/parent
  deltas and watched values at the event, rather than at the eventual horizon.
- `trace.csv`: optional full-RAM samples in the configured windows.
- `families.csv`: checkpoint hit/skipped status and actual child count.
- `candidates/`: original-start full FM2s, preserving headers, controller 2,
  reset commands and every unaffected input row.

`first_failure` is an observed engine/death signal, not proof that a prefix
cannot be repaired. A missed horizon is reported separately. Earlier contacts,
same-room ties, internal finish events, and verified displayed finishes remain
different measurements.

Root parent deltas compare the automatic baseline; child parent deltas compare
the selected root. A parent event at or before the child's checkpoint is not a
comparable later event and gives a blank parent delta. Independent references
remain available even when the selected parent misses its milestone entirely.
An event label alone does not establish comparability: a broad ground/contact
predicate may match different terrain in two histories. Such diagnostic deltas
must not be reported as route savings. Define destination and control-state
conditions precisely for a scored section milestone.

## Development API

### Offline observation index

`scripts/index_contact_states.py` reads completed V2 runs without launching an
emulator. It checks the recorded CSV and candidate-movie hashes, requires the
verified SMB1 ROM identity, and emits deterministic JSONL with run/movie
provenance, source row locations, RAM hashes and decoded movement, room and clock
state. X positions use exact 1/256-pixel integers; signed speed and the original
byte remain available separately. Recorded milestone scores remain distinct
from decoded state.

The decoded state also exposes `internal_frame_counter` (`$0009`) and all seven
`rng_bytes` (`$07a7–$07ad`) separately from the movie frame and interval timer.
E042's tied 8-1 entries motivated this distinction: equal arrival time and RNG
can conceal a different counter parity, which the enemy-collision code reads.
These fields describe recorded bytes, not a prediction that a collision occurs.

```sh
python3 scripts/index_contact_states.py \
  local/experiments/E045/regression-001 \
  local/experiments/E046/pilot-001 \
  local/experiments/E047/pilot-001 \
  --out local/contact-states.jsonl
```

Omit `--out` to write only to stdout. An output file must be new and outside the
input run directories. Multiple observations of the same episode/frame share
one index row only when their RAM agrees; all source locations are retained.
Different episodes and runs remain separate, including identical movies or RAM.
This is observation indexing, not search pruning or full-machine equivalence.

The helper reports recorded bytes, not inferred terrain, collision causes or
unobserved contacts. File hashes establish internal integrity; they do not
independently validate the original run. The first offline check recovers 1,292
distinct episode/frame snapshots from 1,411 observations across E045–E047,
including the failed parent's useful landing and E047's differing flag states.
No new input histories or emulator updates are needed to build this index.

### Runner interface

The Python module exports `validate_config(config, inputs)`, returning a
normalized Lua-ready job with `bounds`; `export_episode(lines, row_indices,
root_trial, child_trial=None)`, returning byte-exact composed FM2 contents;
and `score_event(frame, reference, parent_frame=None)`, returning separate
`reference_frames_earlier` and `parent_frames_earlier` values (None if absent).
Reference files are verified during execution, not by the pure config validator.

New gameplay families must still be defined and committed before execution.
E045 initially exercises only already retained E044 histories and evidence.

For a read-only validation of that example configuration:

```sh
python3 scripts/try_inputs_v2.py --config experiments/E045-harness-milestones/config.json --check
```

For a defined family, use `--out` with a fresh local directory instead of
`--check`; optional `--movie`, `--rom`, `--runner` and `--timeout` select the
input and pinned runtime. See [E045](../experiments/E045-harness-milestones/README.md)
for the exact historical replay and independent verification commands.
