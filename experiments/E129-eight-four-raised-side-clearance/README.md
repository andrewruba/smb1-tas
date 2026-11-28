# E129 · Change the last side contacts at the raised 8-4 pipe

R000 latches the raised pipe on 16184, starts the fish room on
16354 and finishes at 17,868 displayed frames. The best earlier
Down ends at X2435.9375/Y64 on 16183. The mouth begins at X2436.
Score actual fish-room readiness and a calibrated original-start
finish for any earlier pipe latch.

## Starting observations

Use two exact original-start movies. The first is
[E017's near miss](../E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2).
The second is E088's local `wall-e044-001/candidates/j16134p64h25-b16157-near.fm2`,
which also reaches X2435.9375 with effective Down. Both have
small Mario grounded on the left pipe edge on 16163. In the
E088 observation Mario is X2419.1875/Y96, raw speed zero,
cached speed 38, force 252, facing left, moving right and
collision mask 254. The held-A script briefly moves him west.
On 16168 he is X2418.9375/Y73 at raw speed 6 and force 4.
Right on 16169 clears the probe at Y70 and reaches X2419.375.

`JumpSwimSub`, `DoPlayerSideCheck` and `ImpedePlayerMove`
explain the position constraint. For small Mario the right
probe uses integer X+13/Y+24. While Y is at least 72, X2419
can reach the X2432 brick face. Once Y is below 72, Right
can move Mario east without that side stop. A different
hold, brief coast or masked Left+Right can change force or
movement direction at the clearance. E119 fixed the later
direction to Right from 16168 on its western starts. E018
varied hold and final Down while keeping the earlier
horizontal sequence. This test varies the last four rising
direction inputs independently on the two closest movies.

An earlier Y96 wall support would also change the geometry.
Existing E089 and E088 observations reach X2296.0625 with
raw speed 40 on 16113. At uninterrupted cap this gives
X2418.5625 on 16162, while the right foot needs X2420.
A true 16162 ground with running cache could move the
six-update walljump's landing into the earlier pipe frame.
The fixed screen uses the measured 16163 support.

## Fixed controller test

Replay each movie from power-on through 16163. Press fresh
A on 16164 and hold it for one through six updates. Keep
the parent horizontal inputs through 16166. Independently
select neutral, Left, Right or Left+Right on 16167–16170,
preserving other parent bits except the specified A hold.
Use the parent inputs on 16171–16182. On 16183 test either
Down alone or Right+B+Down, then Down alone through 16185.
Preserve reset commands and controller 2. Each seed and
hold has 512 configured schedules, deduplicated against the
automatic parent. Each batch has a separate restore check.
The total native advance ceiling is 329,652 through 16185.

Record the rising Y and side mask, actual Y64 support,
effective Down, position on 16183 and actual engine-3 latch.
A new early latch or stronger viable support earns a separate
replay and continuation. Local raw positions are diagnostics.
The controller test and later timing use the original NES
game with read-only observations.

```sh
for seed in e017 e088; do
  for hold in 1 2 3 4 5 6; do
    python3 experiments/E129-eight-four-raised-side-clearance/scout.py "$seed" "$hold"
  done
done
```

Generated configs, unselected movies and exhaustive traces
stay under ignored `local/experiments/E129/`.

## Results on the two wall footholds

The 12 batches completed 6,143 changed histories and 12
restoration checks. The earliest side clearance is 16169.
The strongest such clearance ties X2419.375 at raw speed 7.
There are 304 top supports on 16173. The most advanced of
these, X2420.9375 at raw 10, trails E119's X2421.5625 at
raw 13. With effective Down on 16183, the best X at Y64
is still 2435.9375. Six-update holds remain above the pipe,
with the furthest effective Down at X2435.4375/Y62. Of the
changed inputs, 511 latch on 16184 and 688 latch on 16185.
None latches early.

The existing grounded movement model matches 19,087 observed
updates. Of 836 distinct flat starting states, 18 reach the
optimistic position cut. Across 6,090 model updates, 14 starts
match the old near miss and none reach the mouth at 16183.
This model covers the ground above the pipe. The controller
screen separately evaluates the airborne pulse.

Pinned FCEUX confirms the [three-update arc](candidates/three-update-arc.fm2)
from power-on. It grounds on 16178 and misses the 16183
entry by one sixteenth of a pixel, then reaches the pipe on
16184 and the fish room on 16354. All 17 overlapping full
RAM observations agree with the native replay. No earlier
fish-room control or displayed finish was verified.

## Earlier-footing prerequisite

The [entrance calculation](entrance_bound.py) verifies 32
measured FCEUX movement updates from the fixed 15917 room-two
arrival. The arithmetic permits ground or air movement on
each update, including impossible support schedules. It also
checks a larger relaxation allowing any collision mask, and
separately grants an artificial early correction with speed
reset. The largest X at 15949 is 1887.3125, 1.25 pixels ahead
of R000. Granting cap thereafter puts Mario at X2419.8125 on
16162, still three sixteenths short of the raised pipe foot
check. The ordinary actor and terrain evidence supplies no
forward boost along this line. An altered arrival or a different
contact geometry needs its own measurement.

```sh
python3 experiments/E129-eight-four-raised-side-clearance/entrance_bound.py --check
python3 experiments/E129-eight-four-raised-side-clearance/catalog.py
```

[Controller evidence](evidence.json) · [Entrance evidence](entrance-evidence.json)
