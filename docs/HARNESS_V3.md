# Bounded context around diagnostic events

`scripts/try_inputs_v3.py` adds event-context capture to the [V2 contract](HARNESS_V2.md).
V1 and V2 files remain unchanged. V3 imports their input validation, byte-exact
movie composition and scoring helpers, and pins those helper hashes in its run
manifest. It uses the same bounded horizons, complete live checkpoints and
independent restoration controls. It never changes game RAM or controller inputs
in response to an event.

Use `schema_version: 3` and add a required `event_context` object:

```json
{
  "before_frames": 8,
  "after_frames": 8,
  "first_failure": true,
  "milestones": ["five_ordinary_slots", "slot5_star"],
  "max_snapshots": 102
}
```

The snapshot budget in this example covers two root episodes and three selected
event types (2 × 3 × 17). Each selected milestone and the existing episode-local
first-failure signal can trigger once per episode. Select at least one event.
Pre/post counts are integers from 0 to120; the aggregate snapshot budget cannot
exceed100,000. Validation derives a conservative bound over every possible root
and child episode, clipped to each episode's inclusive branch-to-end horizon.
The configured budget must cover that bound. `--check` reports it without running
the game. Runtime counters enforce both the declared and derived limits.

A rolling buffer includes the episode's branch snapshot, followed by its regular
post-update RAM samples. Event windows stop at the existing episode horizon;
capture never advances an extra frame or continues a terminated episode. A
trigger on the final frame retains its prehistory and trigger. Missing events
produce no context rows. Terminal RAM remains in `episodes.csv` regardless.

Two additional output files are hashed in `run.json`:

- `context.csv`: one full2KiB RAM snapshot per episode/frame in the union of
  selected event windows, with exact movie command and P1/P2 masks consumed on
  that frame. Overlapping windows share snapshots. Both opposite directions
  remain intact. A frame0 branch has neutral input metadata because no input has
  been consumed; later branches retain their actual input row.
- `context-events.csv`: every selected event reference, trigger frame, clipped
  window and observed failure-history label. Rows sharing RAM retain all their
  separate event references.

The driver independently reconstructs the selected events, window union and
exact input masks, then rejects missing/extra/duplicate snapshots, wrong masks,
invalid counts and disagreement with milestone/terminal RAM. Full candidate
movies retain the original headers, commands, P2 and unaffected rows. V3 scoring
is identical to V2: these remain native diagnostics, never a displayed-finish
verification.

## Failure history and its limits

The existing `first_failure_frame` remains episode-local and unchanged. New
`history_branch_failure_frame` and `history_terminal_failure_frame` fields track
the first observed engine/death signal along the complete movie prefix and the
specific checkpoint lineage. Each saved checkpoint copies its history at that
frame; it does not inherit the parent's later failures. Independent replay
controls check checkpoint and terminal history without duplicating observations.

Context references distinguish `before_first_observed_failure`,
`at_first_observed_failure` and `after_first_observed_failure`. The label describes
an observed signal, not the cause, an exact life/attempt count, proof of a room
reset or an automatic rejection. Full RAM supplies room, camera, position, enemy
slots, internal frame counter and RNG for interpretation. Intentional death
routes remain permitted; histories are never merged or pruned on RAM equality.

## Validation

`python3 -m unittest discover -s tests` exercises strict bounds, input inheritance,
overlap unions, terminal/missed events, corruption detection and inherited
failure history. When the local native Lua host is present, one test runs the
pure context module with synthetic bytes; it loads no ROM and advances no game
frames. An emulator regression requires its own committed experiment definition.

[The E052 regression](../experiments/E052-harness-event-context/README.md) uses the
unchanged E051 failed movie to recover the missing context around frame4292.
