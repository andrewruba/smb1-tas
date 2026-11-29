# E318 · Build rightward acceleration on the last 4-2 wall nudge

The [E311 movie](../E311-four-two-native-remake-start/candidates/remake-from-r000.fm2)
from power-on reaches X563.5 at raw speed 40 and 132 integer pixels
of camera separation on frame 6843. It enters the correct source
pipe on 7161 and reaches playable 8-1 on 7933. The ordinary screen
for an earlier entry is X564.125 with raw speed 40 and at least 132
camera pixels on 6843. The scored objective is a correct source
latch by 7160 that stays area 47/entrance 0 through the descent,
then an earlier playable 8-1. The full-run check uses R000's
17,868-frame displayed axe. [Timing rules](../../docs/FRAME_RULES.md)

## Starting states

Use the E311 power-on prefix through 6632 and the saved 64 E314
acceleration remainders on 6770. The fixed 6773 jump with eleven A
updates reproduces all 3,336,188 E314 movement advances and 62,212
first-foot states in the checked movement calculation. Sixty
left-facing overlaps at camera X361 predict a 6796 floor at
X479.375 or farther with force at most 47. The first foot needs
X473.4375 or farther and force in 200–247. The 6790 Left+Right
response applies only Left with doubled running friction 456, giving
raw −1 before the second correction and storing force minus 200.
The ordinary neutral fall brings Mario to Y128 with that force.
[E314](../E314-four-two-phased-corner-prep/README.md)

The farthest root uses measured force 84 on 6770, with Left and then
neutral on 6771–6772. The directions for 6773–6789 are
`–, –, R, –, L, L, L, L, L, L, L, R, R, R, R, R, R`, with B held
and A held on 6773–6783. This predicts X473.625/Y118/camera 361/raw
37/force 228 before the first correction, then X479.5625/Y128/force
28 on 6796. Recover at most one additional root from the same 60
states. Prefer higher floor force, then farther X, higher cached
speed and the original enumeration order. The first root and this
alternative test position and force separately.

Choose two late comparisons from E317's 6774 takeoff and eleven-A
path. Begin at measured force 176 or 180 on 6770, use
Right, neutral, Left on 6771–6773, then directions
`L, L, L, L, –, L, L, L, –, –, R, R, R, R, R, R, R` on
6774–6790 with B held and A held on 6774–6784. These roots predict
the same first foot at X473.8125/Y118/camera 361/raw 38 on 6790,
with force 244 and 248 respectively. Use the shifted Left+Right
turn on 6791 and neutral fall through 6797. Both predict
X479.75/Y128 on 6797, with force 44 or 48.
[E317](../E317-four-two-variable-corner-jump/README.md)

## Bounded replay

Fresh A leaves the ground before the grounded facing update. If
Mario still faces and moves Left at raw zero and retained running
flag 40, Right adds 208 to the force. Force at most 47 can absorb
the addition without gaining raw speed, allowing another one-pixel
rightward correction and refreshing the camera hold to 16. A second
B-only update can preserve that force and earn a second correction
if the left side probe is still in the brick at Y120.
[Jump and movement order](../../docs/ACCELERATION.md)

1. After confirming the inherited E314 and E317 counts and exact
   controller roots, compare fresh Right+B+A or B+A on 6797 at the
   two earlier floors. Release A on 6798 and use either B alone or
   Right+B, then Right+B through 6818. For each late floor, compare
   Right+B+A and B+A on 6798, then Right+B through 6818. This is at
   most 12 changed schedules. Check exact first and second corrections,
   live Y128 support, the first fresh jump, each late nudge and timer,
   the first open Y112 support, and the last frame of camera hold.
   Trace X and its fraction, Y and its vertical motion, raw and cached
   speed, force, facing, moving direction, collision mask, running
   flags, camera and destination.
2. The earlier two-nudge force-28 path can reach X493.3125 with
   raw 24 under a favorable 6813 shelf calculation. That keeps 132
   pixels if the second nudge holds the camera through 6813. Its
   liberal running bound is X564.8125 on 6843. The corresponding
   late force-44 path with one nudge reaches at most X494.125 on
   6814 at raw 24, below the X495.125 pace needed then under the
   same allowance. Record the actual support dates and separation.
3. Continue at most two measured shelf starts with the best
   favorable pace and separation. Favor a measured first support on
   6813 with at least 132 pixels available by camera release. If none
   reaches both relaxed cuts, select the strongest two-nudge witness
   and optionally the matched single-nudge comparator. Compare the
   E316 shelf release on 6815 and the update after observed support.
   Compare a B-only landing when the preceding airborne state is at
   raw and cached speed 24. This is at most eight carries through
   6843. Apply E200's checked upper-floor recurrence to at most four
   qualifying observed support states within two million movement
   advances. The calculation may freely choose grounded and airborne
   movement and serves as a pace bound. [E316 shelf release](../E316-four-two-low-corner-recovery/README.md)

Use the native V2 runner with original and restored E311 controls,
rechecking all common archive samples. All edits are controller 1
only, and the movie retains both ports and its original commands.
Use at most 19,000 native advances including controls and at most
two original-start pinned FCEUX checks through 6843. Pin the best
timing state or the strongest earlier two-nudge witness. Keep bulk
outputs under ignored `local/experiments/E318/` and selected FM2s
under `candidates/` with cross-emulator RAM comparisons.
[Toolchain and ROM](../../docs/SETUP.md) · [Native harness](../../docs/HARNESS.md)

## Results

All 12 native launches reproduce the predicted foot corrections and
floor force. At the earlier force-28 floor, Right+B+A on 6797 keeps
raw speed zero while raising force to 236. Mario moves one pixel to
X480.5625. B alone on 6798 gives a second full pixel and preserves
force 236. The two corrections keep camera X361 through a grounded
Y112 shelf arrival on 6813 at X493.3125, raw 24, force 124 and
132 pixels of separation. B+A then Right+B earns the same shelf
state by adding the force on the second correction. The earlier
force-44 floor reproduces both responses and reaches the shelf at
X493.25 with raw 24 and 132 pixels.

The 6813 shelf arrives one update before E311's. Raw speed first
reaches 24 on that grounding update. From 6809 through 6812 the
pinned run holds Right+B at raw speeds 17, 19, 21 and 22, with
forces 252, 156, 60 and 220. The single-nudge comparison reaches
raw 24 in the air on 6812 at X492.3125 before the camera moves.
Its 6813 shelf keeps 131 pixels.

The late comparison isolates the launch threshold with identical
floor geometry at X479.75. Right+B+A on 6798 gives raw zero, force
252 and another nudge to X480.75 from the force-44 floor. From
force 48 the same buttons give raw +1, force zero and X479.8125,
with the timer counting down at 15.

The pilot measures ten distinct shelf states. Two meet the
relaxed screens. E200's checked ordinary-movement recurrence uses
80,748 advances on those two states and bounds their pace at
X563.125 and X563.0625 on 6843. The fastest of four carried
variants meets the stronger bound at raw 40 and 132 camera pixels,
**one pixel short of the earlier source-pipe screen** and 3/8 pixel
behind E311's X563.5. The native batches use 17,134 advances,
including controls. Pinned FCEUX from power-on matches all 46
sampled native RAM snapshots for the
[earlier two-nudge movie](candidates/early-wall-jump.fm2).
The 6843 result leaves the earlier pipe and playable 8-1
continuations outside the trial's qualifying scope.
[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
for stage in paths pilot carry; do
  python3 -B experiments/E318-four-two-early-charged-wall-jump/scout.py "$stage"
done
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E318-four-two-early-charged-wall-jump/scout.py pin
python3 -B experiments/E318-four-two-early-charged-wall-jump/scout.py report \
  | diff -u experiments/E318-four-two-early-charged-wall-jump/evidence.json -
```
