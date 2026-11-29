# E294 · Build acceleration during the low-force 4-2 clip fall

The verified E289 run enters the source pipe on 7161 and starts
playable 8-1 on 7933. Its displayed finish is 17,868. The earlier
ordinary route requires X564.125 with at least 132 integer pixels of
camera separation on 6843. A source latch on 7160 must preserve
the intended 47/0 destination through descent. The actual 8-1
start and calibrated axe are the time scores.

## Starting state and hypothesis

Use the exact E122 `phase3-approach.fm2` from the original start. Its
pinned replay at 6790 has X473.375/Y118, camera X361, raw speed zero,
cached speed one, horizontal force 24, a running-speed flag, leftward
facing and movement, and Left blocked. The remaining six collision
updates normally advance Mario one pixel east each time and end
grounded at X479.375/Y128, with force 24.

In the verified game routines `X_Physics`, `ImposeFriction` and
`ImpedePlayerMove`, a single effective Right in that low-force pose
adds 208 to 24 without increasing raw speed. The left-wall correction
can still give one pixel and reset the side timer. At force 232,
a second Right could spend a correction for a positive raw speed
before the first possible launch. E279 and E265 changed falling
inputs from other force starts. E200 began after the low-force
parent had already landed. Compare when the pulse can change the
acceleration phase while keeping the wall and camera behavior.

## Falling input comparison

Branch after 6790 in the V2 harness. Independently set Right+B
or keep the original controller input on 6791–6796. For rows
without Right on 6791 also compare B alone against the original
Left+B. Preserve both controller ports and all other movie rows.
This is 96 schedules including the unchanged input. Carry the
inherited suffix through 6843, making at most 12,000 advances.
Compare all full-RAM control frames against the original-start
FCEUX archive. Observe whether force can change with a full
correction, the first positive raw speed, the first floor and
shelf supports, and the usable camera separation on 6843.

From measured Y128 floor on 6796 at X478 or farther, choose
up to two distinct nonnegative zero-speed and two positive-speed
poses at camera X361–362. Exclude equivalent stock floor poses.
Prioritize the farthest X and then higher positive speed or
a different force, with the trial identifier breaking ties.
For each, start a fresh A on 6797, 6798 or 6799 and hold for
1, 2, 3 or 5 updates. Compare all four direction masks with B
on the launch and following update. If there is grounded
preparation before A, fill it with neutral, Right+B or
Left+Right+B. After the chosen inputs and A hold, use Right+B
through 6811 and inherit the parent thereafter. Keep any
independent Left+Right input intact. This gives up to 448 distinct
schedules per floor and at most 112,000 advances across four
native batches, including controls and observation through 6843.

Check distinct open upper supports against the E200 ordinary
ground/air acceleration calculation when their generous pace and
camera screen could reach the source gate. Limit that comparison
to two million modeled advances. Independently replay the
earliest verified force pulse and the strongest distinct result
from the original start in pinned FCEUX. A qualifying X and
separation earns a separate bounded source-pipe and timing
continuation. Retain compact evidence and selected movies.
Keep full traces and unselected exports under local/experiments/E294/.

## Verified results

All 96 falling schedules and three 448-schedule launch batches
completed. The native falling controls match every archived full-RAM
sample. The launch controls match the corresponding saved falling
histories, including their different floor states.

The [single Right+B pulse](candidates/force-pulse.fm2) on 6791 gives
force **232 instead of 24** while the one-pixel correction, raw zero
speed, camera X361 and side timer 16 all match the original movement.
It carries force 232 to X479.375/Y128 on 6796. A second pulse on 6796
instead reaches X478.4375/Y128 at raw and cached speed +1, force
184, and camera X361. It gives up 15/16 pixel at the floor to start
moving on that update.

The [fastest changed recovery](candidates/recovery.fm2) takes the
second pulse and then starts a one-update Right+B+A jump on 6797.
It reaches **X564.0** at full running speed on 6843, one eighth of
a pixel short of the pace gate. Its camera is already X435, leaving
**129 pixels** of separation against 132 required. The strongest
held-camera run ends at X562.8125 with separation 132 and matches
the phase-three parent at every RAM byte on 6843.

The ordinary-motion comparison checks five measured shelf states
and completes 145,029 modeled advances. The best projected result
is X562.9375 from the Y112 support at X493.125 on 6813. The new
force pulse occurs on 6791, six updates earlier than E200's.
Both lines match in all 18 full-RAM samples from 6798 to 6815.
Neither the measured paths nor this bounded projection reach both
targets for the earlier source pipe. The two retained movies match
54 and 31 full-RAM samples in independent pinned FCEUX playback
from power-on.

```sh
for stage in check phase carry verify; do
  python3 -B experiments/E294-four-two-low-force-wall-recovery/recover.py "$stage"
done
python3 -B experiments/E294-four-two-low-force-wall-recovery/recover.py report \
  | diff -u experiments/E294-four-two-low-force-wall-recovery/evidence.json -
```
