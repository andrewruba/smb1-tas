# E496 · Compare adjacent 4-2 second-strip floor restarts

R000 is the timing reference. E492's four Left+Right+B updates
on 6950–6953 carry X1108.4375/raw 40 to the far shore on 7055
with a 122-pixel camera gap. The E489 archives record neighboring
west-side resets at camera X739 and X740 from the same first-brick
bump. A different horizontal force when Mario lands at Y176 can
turn the same opposite-facing acceleration into one more sixteenth
of a pixel or one additional held camera column.

The verified `X_Physics` computes its friction multiplier before
`OnGroundStateSub` updates facing. `ScrollHandler` blocks camera
motion while the side timer runs. On the first released update it
resumes with the whole integer part of the movement if the player
is at least 112 pixels right of the camera. These are stock NES
PRG0 movement rules. Check the actual floor and side timer from
the native control before comparing other controller inputs.

## Bounds

1. Authenticate the existing E489 opening and restart receipts and
   candidate FM2s. Select the actual west-side resets on 6938 at
   camera X739 or X740, raw zero, Y132 and timer 16. Require the
   archived continuation to be grounded on Y176 at 6949 and
   remain on collision-free Y176 through 6971. Verify each dry
   movement and camera sample against the movement model. Match
   the E492 original-start witness on the corresponding window.
2. Project Left+Right+B on 6950–6953 and Right+B through 6971
   from each verified floor phase. Compare the exact dry grounded
   input classes on 6950–6971 with no jumps or westward advances.
   Before the last held sample at 6953 retain the farthest X for
   each exact motion state and held camera. From 6953 keep the
   farthest X for each exact state and resulting integer gap.
   Record each camera column's best held position before pruning
   gaps below 122. Allow 125,000 states per layer and 12 million
   movement checks. Score the earliest full running pace, the last
   held X and the capped 6971 or 6975 projection separately.
3. Only a stock grounded projection with at least a 1/16 lead or
   an extra held camera pixel at comparable X qualifies for a lift
   replay. Keep at most three distinct recipe roots. Use Right+B
   with a fresh jump on 6971–6975 held for 15 or 17 updates.
   If the modeled floor preparation reaches the chosen launch
   date early, stop the grounded edits before the new A.
   Allow at most 30 changed histories and 25,000 native advances
   through 7055, including restored controls. Check the actual
   bridge and dry shore at cap. Confirm one useful difference
   from original start in pinned FCEUX. Preserve controller 2,
   FM2 command rows and simultaneous directions. Keep bulk output
   under ignored `local/experiments/E496/`.
4. A faster shore with adequate camera separation warrants a
   separate check for 47/0 by 7160, World 8 by 7710, playable 8-1
   on 7912 and the original-start calibrated axe timing.

## Results

The two E489 receipts supply 71 qualifying histories including
both archived controls. They collapse to 27 distinct floor
phases, 17 at camera X739 and 10 at X740. The dry-motion and
camera calculation matches all 1,562 archived updates and
the 22 original-start E492 updates. The recorded foot columns
have floor at Y208 under the compared X range, with empty side
probe rows at Y176 and Y192.

Applying E492's four simultaneous-direction inputs to every
phase takes 594 movement checks. The fastest X739 phase ties
E492 at X861.8125 on 6953 and X898.4375 at raw 40 on 6971.
The fastest X740 phase reaches X897.6875 at raw 40, 12/16 pixel
short. Its camera gap is 121 throughout the released floor.

The broader dry input comparison takes **9,629,205 movement
checks** and keeps at most 75,407 states in a layer. The best
held X for column X739 still ties 861.8125, or a 122-pixel gap.
At X740 the best is 861.625, or 121 pixels. With gap 122 the
earliest raw-40 update is 6971, and the farthest raw-40 X on
that update still ties 898.4375. No grounded result reaches
another camera column or another sixteenth at cap, so the
conditional lift replay did not run. The comparison covers
the recorded dry restarts and their grounded continuations.

[Compact evidence](evidence.json) · [Measured and modeled results](results.csv)

The comparison reads the E489 `opening` and `recover` local
archives and the E492 original-start `fceux-restart` trace.

```sh
set -o pipefail
experiment=experiments/E496-four-two-adjacent-floor-restarts
python3 -B "$experiment/restart.py" | diff -u "$experiment/evidence.json" -
```
