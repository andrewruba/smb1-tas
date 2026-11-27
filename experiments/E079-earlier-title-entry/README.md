# E079 · Move the title-screen Start press to the first accepted frame

## Hypothesis and objective

R000 presses Start on row 42 and reaches playable 1-1 at 196 and playable
1-2 at 2486. The [E060](../E060-full-flagpole-donor/README.md) pinned
original-start trace already has title task 3 and a nonzero demo timer at
the end of frame 33. `TitleScreenMode` dispatches this task to
`GameMenuRoutine`. That routine reads Start from the controllers and changes
to game mode if the demo timer is nonzero. An earlier accepted press can
start loading sooner. The test checks whether an earlier lives-screen timer
write crosses its previous interval, using actual control-ready frames to
score any change. The R000 trace shows the lives-screen timer set on frame
50 and its first decrement on 51. The previous interval reload is 29.

Source anchors in the pinned `prg.asm` are NMI timer processing (119–154),
`TitleScreenMode` and `GameMenuRoutine` (316–425), `DisplayIntermediate`
(948–982) and `ResetScreenTimer` (1210–1219).

## Starting state and bounds

Replay R000 through its original reset and four consumed rows in pinned
native nesl with the unmodified Japan/USA PRG0 ROM described in
[setup](../../docs/SETUP.md). The [generator](earlier_start.py) pins the
complete start movie. The trial family moves the one-update P1 Start press
from row 42 to each row from 34 through 41, retaining every other row and
both ports' original commands. These eight changed movies run through
2505 with a separate direct/restored parent check, for at most 25,014 total
updates. Record title acceptance, the lives-screen timer load and first
tick, and the matching playable 1-1 and 1-2 events. Compare the internal
frame counter and RNG bytes at both playable events in the read-only RAM
snapshots.

If any earlier playable event is found, replay the best exact movie from
the original start in pinned FCEUX. If all timings tie, replay R000 and the
first accepted changed press through 2505. A later route or full-run
verification would require a measured earlier or useful changed state.

```sh
python3 experiments/E079-earlier-title-entry/earlier_start.py
python3 scripts/try_inputs_v2.py --config local/experiments/E079/generated/earlier-start.json \
  --out local/experiments/E079/start-001
```

The generated config, full observation logs, and trial movies stay under
ignored `local/experiments/E079/`.
