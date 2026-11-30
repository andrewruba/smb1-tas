# E468 — Carry the gap-132 shore landing to the source pipe

R000 is the time benchmark. The unchanged E466 6987-tap movie stands
on the far shore at X1096.9375/Y176 raw 40 on 7063, with camera left
X964 and destination 47/0. It retains the 132-pixel separation from
the walking route. Use the existing pinned E466 power-on observations
through 7063 as the exact start. The experiment leaves the bridge,
lift, vine bypass, and prior camera adjustments fixed.

## Trial definition

1. Translate E445/E460's measured near-pipe and tall-pipe running
   jumps by their X coordinates. The cap line expects X1106.9375
   on 7067 and X1206.9375 on 7107. The tall jump needs grounded pipe
   support on the prior update, so compare the two consecutive
   7107–7108 edges. Compare the inherited E466 suffix with three
   near/tall schedules. Near A30 on 7067 and near A29 on 7068 each
   get a tall A20 on 7108. Near A30 on 7067 gets a separate tall A20
   on 7107. From 7064 to 7174 hold Right+B elsewhere on the three
   changed schedules. Use pinned original-start FCEUX and confirm
   every sampled observation shared with the E466 archive.
2. Bound ordinary horizontal movement from the measured 7063
   state using the stock raw-40 cap and `MovePlayerHorizontally`.
   This cap line applies to dry running/jumping with only ordinary
   horizontal movement, without a separate positive displacement
   from terrain, enemies, lift movement, or a state transition.
   Compare in sixteenths with X1348 required before the pipe foot
   test on 7160 and with the earliest cap-line mouth reach. Log
   any measured update above the cap line or an individual step
   above 40, every pipe side stop, the near and tall jump support,
   source-pipe approach, plant allocation, camera, actual 47/0
   eligibility, and interval phase.
3. If a measured movie has source-mouth support while the
   destination remains 47/0 and camera left is X1216 or earlier,
   test at most two Down-only choices through 7245. This condition
   also requires a measured zero-scroll entry pose or an exact
   grounded braking schedule reaching it by 7174, based on that
   observed state. Record actual descent and room control. A verified
   correct latch by 7160 earns timing checks through the World 8
   pipe, playable 8-1, and the calibrated displayed axe. Retain at
   most one movie demonstrating the best measured carry; keep all
   bulk traces under ignored `local/experiments/E468/`.

In-scope maximum is four original-start tapes through 7174 plus
two actual entry replays if they qualify. Use only stock original
NES gameplay and the controller 1 fields of the FM2 input rows.

## Results

Four power-on FCEUX plays match all 42 overlapping E466 RAM
observations. Near A30 on 7067 and A29 on 7068 both stand on the
pipe at X1204.4375/Y112 on 7106. With tall A20 on 7108, both
maintain raw speed 40 and gap 132 every update through 7160.
They stand on the source top from 7158 and reach the same visible
pose on 7160. The inherited suffix hits the tall pipe on 7119.
Starting the second jump one update earlier instead puts Mario
too low at first source contact, causing a west-side stop
at X1333.4375/Y136 on 7158.

| Controller history | X on 7152 | Source top | X on 7160 |
|---|---:|---|---:|
| Inherited E466 | 1234.3125 | None through 7174 | 1234.0 |
| Near 7067 A30, tall 7107 A20 | 1319.4375 | Side stop at Y136 on 7158 | 1331.4375 |
| Near 7067 A30, tall 7108 A20 | 1319.4375 | Y128 on 7158 | 1339.4375 |
| Near 7068 A29, tall 7108 A20 | 1319.4375 | Y128 on 7158 | 1339.4375 |

The [retained FM2](candidates/shallow-source-top.fm2) takes the
7067 and 7108 jumps. On 7160 it is at X1339.4375/Y128, camera
X1207, destination 47/0, and interval phase 16. The X1352 plant
enters on 7074 and stops both flat pipe-top approaches on 7163,
at X1346.9375/Y128 with interval phase 13. No replay reached the
mouth with live 47/0 support.

The conditional bound uses 40 sixteenths per update from X1096.9375
over the 97 updates to 7160. That gives X1339.4375, **137/16 pixel
short** of the earliest foot-test position X1348. The first
cap-line update at or beyond X1348 is 7164 at X1349.4375, before
any additional allowance for pipe-entry braking. None of the
four controller histories had a single positive step above 40
sixteenths. The cap-reaching play uses all the available ordinary
horizontal motion, and jumping changes which pipe surface it
reaches. A route with a faster starting X or a distinct source of
eastward displacement would need its own measurement.

The new movie carries the true gap-132 path onto the source top.
No Down replay qualified, and no 4-2 frame rule or finish-time
gain was verified.

```sh
python3 -B experiments/E468-four-two-gap-132-shore-source/shore_source.py \
  | diff -u experiments/E468-four-two-gap-132-shore-source/evidence.json -
```
