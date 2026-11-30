# E447 · Carry the early 4-2 vine state into the faster source approach

Use the [E445 source approach](../E445-four-two-fast-shore-carry/candidates/fast-shore-source-approach.fm2),
with R000 as the record reference. Pinned E445 reaches X1342.75/Y128
on 7152 at raw speed 40 and gap 131, then the X1352 plant ends the
route on 7153. The separate E446 controller movie adds A on
7005–7028. It contacts the vine on 7027, keeps the same capped
horizontal motion and is grounded again on 7055. Native playback
shows no X1352 plant through 7085. Combine these measured inputs
and check whether that actor history survives into an earlier pipe
entry. The position score keeps individual sixteenths at 7152 and
the earlier timing target is a real 47/0 pipe by 7160, World 8 by
7710 and playable 8-1 by 7912.

In stock `VerticalPipeEntry`, saved scroll can continue to move the
camera during descent. `ProcessEnemyData` can still select 66/8
when the camera reaches X1217. Zero saved scroll and the 47/0 latch
therefore both need actual destination observations. E128 already
verified a plant-free earlier entry that changed to 66/8. This new
vine timing can change allocation again. Measure the complete actor
flags and enemy record offset before scoring the new composition.

## Bounded controller checks

1. Authenticate the E441 and E445 original-start observations.
   Restore E445 after 7004, using a matched control from E441
   through 7044 and from E445 afterward. Apply only A on 7005–7028
   before the inherited E445 jumps on 7061 and 7100. Capture the
   actual vine activation, X and ground on 7055, X1352 allocation,
   pace, side timer, source top, camera and route on 7148–7163.
   Keep both ports and commands outside the changes.
2. If the combined route has a grounded running root on the pipe
   top by 7152, use the existing exact E289 ordinary ground input
   classes, including Down-only classes, to rank zero-whole-scroll
   source mouth poses through 7160. Use the earliest measured top
   from 7145 onward, discard nonmonotone ground states in this
   arm and allow a camera up to X1224. Require integer X1348–1356
   and test exact Y and actor interactions in normal playback.
   Allow at most 1.5 million arithmetic checks and 160,000 states
   per frame. Replay up to 16 deterministic leaders covering the
   earliest frame, tightest camera and distinct X/force. Use at
   most 19,000 native advances for both batches through 7163.
3. If the new inputs carry a plant-free lead to the source, pin one
   representative from power-on in FCEUX. Prefer the earliest
   correct source latch if present and otherwise the earliest
   completed comparison with a new position or actor state. A
   latch still carrying 47/0 at 7163 earns actual replay through
   warp-room control and World 8, then the comparable playable
   start and calibrated displayed axe. Keep raw output in
   `local/experiments/E447/`.

If the selected verified latch already carries 66/8 at 7163, do one
additional original-start replay through 7240. Compare all overlapping
RAM with the short replay and record which room loads after descent.
Use this check to score the actual destination of the faster approach.

## Results

The combined controller movie activates the vine on **7027** and
keeps the X1352 plant absent through the source mouth. With inherited
E445 running inputs, native playback reaches the first pipe-top
support at X1332.75/Y128 on 7148 and hits **X1342.75/Y128, raw 40**
on 7152 without injury. Both checkpoints keep a 131-pixel camera gap.
The unbraked movie continues at cap and the destination changes to
66/8 on 7156.

The grounded recurrence checks 901,887 input effects and finds 313
distinct zero-scroll latch states in the selected geometry. All 16
sampled states latch in regular gameplay and match the modeled frame,
X, camera and zero saved scroll. They enter on 7158, 7159 or 7160.
Every sampled movie has 66/8 by frame 7163. It takes only integer
X1348 to use the mouth, but the retained 131-pixel gap puts the camera
at X1217 or farther east at that column. At X1217 the stock area
record for 66/8 is already in the camera's parsing range.

The selected [movie](candidates/vine-source-approach.fm2) triggers
the pipe at **X1348.9375/Y128 on 7158**, with camera X1217 and
saved scroll zero. The destination changes on 7157. Pinned
original-start FCEUX matches all 160 native snapshots. An independent
original-start replay matches all 16 overlapping snapshots and
confirms the **66/8 bonus room loads on 7232**. No tested latch
reaches the intended warp room or advances playable 8-1. The vine
contact and plant-free speed survive the source approach and can
be reused if an earlier setup supplies one more camera pixel.

[Compact evidence](evidence.json) · [Result rows](results.csv)

The first command reproduces the additional room observation in a
fresh local `fceux-room` directory. With that observation available,
the second comparison regenerates the compact report.

```sh
set -o pipefail
experiment=experiments/E447-four-two-vine-source-composition
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/vine-source-approach.fm2" \
  --out local/experiments/E447/fceux-room --start 7148 --end 7240
python3 -B "$experiment/compose.py" | diff -u "$experiment/evidence.json" -
```
