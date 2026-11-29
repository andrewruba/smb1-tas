# E309 · Check the exact approach to the first 4-2 brick corner

E122 enters the correct 4-2 source pipe on 7161 and the World 8 pipe
on 7711. The earlier interval needs a correct World 8 entry by 7710.
The ordinary 4-2 source approach needs X564.125 with running pace and
132 integer camera pixels on 6843. Before the first inward correction,
the pinned wider E122 route reaches X473.6875 and camera X361 on 6789.
A deeper contact at the same camera could improve its lower floor and
upper-shelf approach.

## Starting states

Use the original-start E122 [phase-three movie](../E122-four-two-facing-clip-exit/candidates/phase3-approach.fm2)
after 6770. Pinned FCEUX measures X433.0625/Y176, raw and cached speed
40, horizontal force 4, camera X321, rightward facing and motion, and
running timer 10. Independently choose all eight combinations of
Left, Right and B on each of 6771 and 6772. Keep both Left and Right
when held together. The comparison has 64 exact two-update histories
plus a direct and restored control. Use the existing native replay
worker and require full-RAM agreement with the pinned parent at the
root and on the two unaltered updates. Budget 7,000 native advances
including the original start and controls.

Keep each distinct observed 6772 movement and camera state with Y176
ground, positive movement, cached speed at least 25, open side bits,
and ordinary 4-2 state. Confirm that a fresh jump from each retained
state uses the measured running profile. B alone on both preparation
updates predicts a right-facing pose at X437.875 with raw and cached
speed 38 and force 100. The two-Right+B control should give X438.0625,
raw 40 and rightward facing. Both predictions require replay.

## Bounded movement comparison

Start a fresh A on 6773 and hold it eleven updates, through 6783.
Compare all four direction combinations independently through 6789.
Keep B held in the air. Require positive horizontal movement, the
measured vertical arc, and no head or foot contact or side ejection
before the first descending foot check on 6789. A left-side sample
can mask Left without moving Mario. Use the measured metatiles and
ordinary small Mario probe order, and model the camera scroll before
the foot correction. Check motion and camera against the saved
original-start phase-three and wider E122 traces. Confirm that the
collision tiles the model reads are loaded in the common room.

Deduplicate exact modeled movement and camera states at the same
update, saving one real controller history per state. Limit the
comparison to 500,000 retained states per layer and 15 million
movement advances. If the comparison reaches a limit, report which
states and updates completed. E137 fixed raw 40 and leftward facing
at X438.0625 and E254 kept the compensated approach corridor. E309
varies the two grounded preparations and covers every positive,
uninterrupted approach in the fixed A11 vertical phase from those
actual roots. Different launch dates and heights are outside its
scope. E308 compares those more broadly with a capped native beam.

Record the deepest pre-correction X at camera X361 or farther west.
An approach at X473.75 or farther on 6789 with camera at or west of
X361 earns verification. Carry at most two distinct qualifying paths,
ranked by deeper X, westward camera and different motion states, with
the inherited wider E122 controller rows from 6790 through 6796. Pin
the exact selected controller movie from power-on in FCEUX. Observe
the true correction, camera hold and lower Y128 floor. Coordinate a
separate continuation if a qualifying approach survives. Projected
position, a deeper floor, and a verified earlier source latch each
precede any actual 8-1 split or displayed finish claim.

Keep bulk observations and unselected movies in ignored
`local/experiments/E309/`.

## Result

All 64 input combinations and the direct and restored controls complete.
The unchanged native trace matches all four pinned root and launch
samples. Forty-one logged histories retain the running jump, giving
16 distinct movement and camera roots. The B-only
pair reaches X437.875/camera X325 with raw speed 38, force 100, and
rightward facing. Two Right+B updates reach X438.0625/camera X326 at
raw 40, force 204, and rightward facing.

The motion, collision mask and camera recurrence match all 17 airborne
updates in each pinned control. The phase-three control samples the
preceding brick's left side on 6782–6783. It masks Left while Mario
continues right with no ejection or camera hold. The same collision
tiles are loaded from 6772 in all retained preparations and controls.

The exact screen completes 174,424 advances. After 6785, 503 right-facing
states still have positive motion, the required camera and no stopping
contact. All 2,012 next direction choices contact the right side on
6786 at Y121, one update before it clears. The 4,749 modeled first-foot
states all face left. One ties the pinned wider control's X473.6875 at
camera X361 and force 80. None reaches X473.75. No changed floor replay
or downstream timing attempt qualifies within the tested A11 phase.

The [compact evidence](evidence.json) retains the observed starts,
control checks, layer counts and best corner inputs.

```sh
python3 -B experiments/E309-four-two-fast-corner-gate/corner.py prepare
python3 -B scripts/try_inputs_v2.py \
  --movie experiments/E122-four-two-facing-clip-exit/candidates/phase3-approach.fm2 \
  --config local/experiments/E309/roots.json --out local/experiments/E309/roots-001
python3 -B experiments/E309-four-two-fast-corner-gate/corner.py screen \
  | diff -u experiments/E309-four-two-fast-corner-gate/evidence.json -
```
