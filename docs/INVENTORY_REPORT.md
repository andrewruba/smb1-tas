# Offline inventory-event reports

`scripts/report_inventory_events.py` reads saved full-RAM observations and their
movie/run provenance. It does not launch an emulator, change controller inputs,
score a candidate, or prune a continuation. Use it before branching on an enemy
count, a timer change or an apparently useful collision state.

```sh
python3 scripts/report_inventory_events.py local/experiments/E056/stair-pass-001 --out local/experiments/E058/stair-inventory.jsonl
```

The output parent directory must already exist. Output is deterministic JSONL;
omit `--out` to write to stdout. An output file must be new and outside all input
run directories. Pass several run directories to compare histories while keeping
their identities separate.

## Accepted archives

- Complete V2/V3 bounded-harness runs: episodes, traces, milestones and terminal
  RAM. V3 context observations participate in event reconstruction, with their
  event references preserved on emitted endpoints.
- E056-style completed-frame FCEUX observations: `run.json`, `start.json`, trace,
  complete marker and original-start movie.
- E043-style native observations: `observation.json`, full-RAM trace and pinned
  parent movie.

The adapters validate the files and movie hashes they consume. This establishes
archive integrity, not independent replay validity. A native diagnostic remains
a native diagnostic. Original-start FCEUX validation and displayed-finish
measurement are still required by the record workflow.

## Read the events with their context

Each run and episode retains provenance and sample coverage. Transition rows
include both endpoint snapshots and their source rows, the exact frame gap,
all six slots, selected destination, loaded pointer bytes, camera, player state,
internal counter and timers. Equal RAM in different histories is kept separate.
Identical observations for the same episode/frame share a row and retain every
source reference; contradictory observations stop the report.

The report emits selected transitions and the last sample rather than every
ordinary movement update. Episode sample counts and coverage describe all
consumed observations; emitted transition counts are separate. Use the original
trace or V3 context archive when the surrounding movement itself matters.

The event names describe what the observations establish:

| Event | Meaning and limitation |
| --- | --- |
| `slot_activation_observed` | A sampled consecutive update changes the flag from zero to nonzero. It does not identify the initializer or every lifetime within that update. |
| `slot_retirement_observed` | A sampled consecutive update changes the flag from nonzero to zero. The cause remains unknown. |
| `active_descriptor_change` | Flag or ID changes while occupied. Transformation, overwrite and duplicate/link changes are not automatically new births. |
| `timer_reload_observed` | A timer's stored value increases. This alone does not prove a spawn attempt or activation. |
| `timer_reset_observed` | A timer drops from more than one to zero. Ordinary expiry1→0 is not this event. |
| `observation_gap` | Unobserved updates separate the endpoints. Endpoint differences do not receive invented exact transition times. |
| `death_signal_started` | A retained failure signal begins. It does not determine the cause or count room resets/lives. |

Observed active-segment tokens describe continuity in these samples. They are
not stable game-object IDs: a same-update erase/rebirth may remain invisible.
An already occupied first sample has unknown birth time, and a sample gap breaks
observed continuity. Inactive slots can retain IDs and coordinates. High-bit
flags represent linked/duplicate slots, so occupied-buffer count is not always
the number of independent actors.

Offscreen masks and bounding boxes are raw observed bytes. Some handlers leave
them stale or use different collision paths; all255 is a prepared sentinel,
not a giant world-space rectangle. `$03d1` is shared scratch, whereas
`$03d8+slot` is the per-slot masked byte. Neither a zero mask nor overlapping
boxes alone certify a collision. Post-update position and prepared box values
can also come from different phases of the update.

`AreaPointer`/`EntrancePage` select a prospective destination. Loaded
`AreaData`/`EnemyData` pointer bytes provide different context, but still do not
identify a unique visit or prove an `InitializeArea` call. This report adds no
instruction hooks and does not implement the separate loaded-room observer
proposed in [the testing review](HARNESS_REVIEW.md).

## Use in a new experiment

Inspect the last living candidate state and the events that produced its
inventory. Check object position/direction and observed replacements before
scheduling descendants. A timer reload without activation is a separate lead;
a five-slot count after a failure is a different setup. If a new contact could
change the current limitation, retain it as an explicitly defined child rather
than automatically rejecting it.

[E058](../experiments/E058-harness-inventory-report/README.md) pins the regression
archives and acceptance cases. Unit tests use synthetic RAM and archives, with
no gameplay. This report does not establish a new timing gain.
