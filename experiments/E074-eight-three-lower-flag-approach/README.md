# E074 · Approach the 8-3 flag below the final floating step

## Hypothesis and objective

Parent R000 reaches playable 8-4 on 15223. On the ordinary
ending path the previous boundary requires the six-interval
timer by 14929, ten updates earlier than the observed 14939.
The next section and the calibrated displayed finish are the
scores. A faster flag contact is an intermediate result.

The ordinary flag grab at 14489 preserves clock 244. The E028
base clip skips the slide, but triggers three fireworks on
clock 243 and starts 8-4 on 15265. The public comparison also
identifies high 242 with the familiar base clip as a tie of
the 244 route. A same-frame short slide at clock 244 could
pay for the earlier boundary if the actual castle walk
preserves the improvement.
[Existing route comparison](https://www.speedrun.com/smb1/forums/det45)

Instead of jumping from the penultimate Y80 support to the
top Y48 platform, run under the final floating step at X3264–
3295. The underside is Y96, and small Mario's head samples
Y+18. Walking off the previous support keeps the head beneath
that corner while gravity begins taking Mario toward the
floor starting at X3328. This should permit a new approach
from normal grounded Y176 well before the flag. The direct
ascending contact is a different use of the flag geometry.
An upward foot sample can bypass the base landing branch,
and a same-frame shaft grab at Y162–167 should allow the
engine-5 transition without waiting for the flag to descend.
The target poses and their timing remain to be measured.

The source routines are `BlockBufferCollision`,
`PlayerBGCollision`, `HandleClimbing`, `FlagpoleRoutine`,
`RunGameTimer` and `RunStarFlagObj`. At relevant height the right
side checks X+13/Y+24. Shaft contact is horizontally at integer
Mario X3414–3417. A sample at Y168 or lower on screen can
instead touch the base. The exact NMI/logic order matters:
the game runs the background/player and flag handling before
`RunGameTimer`, which skips engines below 8. Therefore a
qualifying grab on 14490 could preserve clock 244. This is a
source prediction. E028's existing trace stays in normal
control on that update and rolls to 243.

## Fixed search and verification

Branch from the full original-start R000 movie after 14414 at
X3227.9375/Y80, grounded, speed 40, coming onto the lower
support. Replace the previous climb with Right+B through
14498, except for the following alternatives near the flag:

- One uninterrupted run as the lowered-path comparison.
- A fresh jump on 14483–14489 for 1, 2, 4 or 8 updates.
- For each jump, the uninterrupted steering control or one
  Left+B or Left+Right+B interval beginning 14484–14487 and
  lasting one or two updates. Keep A across that interval
  where the selected A hold overlaps it.

There are 477 changed histories and two controls, at most
438,808 native updates and 14,340 context snapshots. Play the
original later rows through 15300. Record lower-floor support,
first flag grab, an immediate engine-5 grab with clock244,
castle timer setup and first correct playable 8-4. Verify every
candidate for an earlier section in pinned FCEUX from the
original start. A revised route must still complete the full
game with an earlier calibrated display before any promotion.

```sh
python3 experiments/E074-eight-three-lower-flag-approach/lower.py
python3 scripts/try_inputs_v3.py --config local/experiments/E074/generated/lower-route.json \
  --out local/experiments/E074/lower-route-001
```

The [definition](definition.json) pins the original movie, prior
observations, source, generated input set and toolchain.
Large traces and unselected movies remain in ignored local output.

## Observed lower route and selected replay

All 478 native episodes completed and the restoration check
passed. Every changed history reached the final floor on 14456
at X3332.9375/Y176 and full speed. Of the entire set, 249 reached
playable 8-4 at 15223, 44 at 15244 and 27 at 15286. The remaining
histories missed the horizon. No member obtained engine 5 on the
initial flag contact at clock 244.

The highest qualifying lower approach at the early deadline
grabbed on 14489 at Y161, with raw speed 40 before attachment and
clock 244 retained. On 14490 the Y161 route settles on the flag base
at Y160 and waits for the flag. Its six-interval timer is set on
14951, twelve frames after the baseline, and its 8-4 start moves to
15244. A one-update earlier jump from the same approach grabs at
Y158 and ties 15223 in the native replay.

The lower floor lets the rising jump avoid the descending
clip's horizontal ejections. The stock running jump still
goes Y171, Y166, then Y161 from the Y176 floor. Starting it
one frame later meets the lower collision face before the
shaft; the measured contact clears speed at X3411.9375. A
walking-speed jump goes Y172, Y168, then Y164, but its Y168
update hits the base if X≥3411. Staying at X≤3410.9375 on
that update leaves too little horizontal travel to reach
the shaft's integer X3414 on the next update at walking
air cap 24. These limits apply to that direct left-floor
approach. They leave different supports or contact
sequences open.

Replay both selected movies from power-on in the pinned FCEUX
timing worker. Measure the rising-Y161 movie through 15300.
Measure the native tie through 19000 so its unchanged
8-4 inputs can be compared at the displayed axe endpoint.
For both, compare the shared player, input and timing fields
across all nine samples in the native contact window.

```sh
python3 scripts/measure_timing.py --limit 15300 \
  --movie experiments/E074-eight-three-lower-flag-approach/candidates/rising-y161.fm2 \
  --out local/experiments/E074/rising-y161-fceux-001
python3 scripts/measure_timing.py --limit 19000 \
  --movie experiments/E074-eight-three-lower-flag-approach/candidates/lower-tie.fm2 \
  --out local/experiments/E074/lower-tie-fceux-001
```

Both original-start FCEUX observations match all 342 compared native
values across the two contact windows. The Y161 movie starts playable
8-4 on 15244. The lower-route tie starts it on 15223, executes the
axe handler on 17867 and first loses the playfield sprites on 17868.
The sprites return on 17869 as in the timing calibration. Compared
with E001's R000 captures, all pixel differences on these three
frames are confined to the score digits in the HUD. The changed
score reflects the different flag height.

The [catalog](catalog.py) validates the selected original-start
movie hashes, native episode counts, FCEUX contact comparisons and
completed timing. [Compact evidence](evidence.json) records the
selected positions, split histogram, screenshot hashes and finish.
The lower corridor is verified. The tested contacts did not
produce an earlier split or displayed finish.
