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

## Measured result

All eight edited movies completed the native observation window. The
restored parent agreed across all 2,501 comparison frames. Every earlier
press was accepted, advancing the lives-screen timer write by one to eight
frames. All nine movies still used frame 51 for the first interval decrement
and reached playable 1-1 at 196.

The earlier area initialization shifts the internal frame counter `$0009`.
At 196 it is 152 in R000 and 160 through 153 in the edited histories, with
the same seven RNG bytes. Start on an even row preserved the first Goomba
stomp and tied playable 1-2 at frame 2486. Those four edited histories have
the same full CPU RAM as the control at 2486 and 2505. Start on an odd row
missed the stomp and reached the first failure signal on 323. None reached
playable 1-2 by the observation horizon.

Pinned FCEUX 2.8.0 replays from the original start confirm both outcomes.
With Start on 34, the Goomba is stomped on frame 322 as in R000, and
playable 1-2 starts at 2486. The full CPU RAM matches R000 on every frame
from the bonus-room initialization at 614 through 2505. With Start on 35,
frame 322 has odd counter 29 and skips the contact. FCEUX reaches the
`KillPlayer` handler on 323 with Mario already grounded. The seven RNG
bytes match R000 from 45 through this contact. The
[native evidence](native-evidence.json) and [FCEUX replay evidence](fceux-evidence.json)
pin the exact input histories, logs, and read-only observer.

The title changes establish a separate internal counter phase at the tied
1-1 start. The even phases reconverge after the next area initialization.
The odd phases lose the inherited opening. No tested press crosses an
earlier rule or supplies a full-run timing candidate.

An ordinary recovery starting from the unchanged X313.0625 sample at 322
cannot advance the first bonus-pipe entry. At 2.5 pixels per update through
563 it reaches at most X915.5625, short of the integer X916 pipe condition.
R000 enters on 564, and bonus-room initialization resets the internal
counter on 614. The bound applies to a repair from that exact position
using ordinary capped movement.

Recheck the native evidence against the ignored batch with:

```sh
python3 experiments/E079-earlier-title-entry/catalog_native.py
```
