# E492 · Retune the first floor after the second-strip reset

R000 is the full-run reference. E489's improved second-strip
route first stands at X856.625/Y176 on 6949, with raw 17,
facing left and moving right, camera X739 and timer 5.
Its last held pose on 6953 is X861.5 at raw 21 and camera
gap 122. The next grounded Right+B switches facing east.
Maintaining the opposite facing for part of the remaining
hold could preserve stronger acceleration before the
camera resumes following. An earlier running hop can
then carry the same motion advantage toward the lift.

## Bounds

1. Authenticate E489's recorded 6949 floor, its open
   Y176 continuation and independently pinned shore movie.
   Check the raw/cached speeds, facing, side timer, force,
   loaded floor and camera order. Use verified
   `OnGroundStateSub`, `X_Physics` and `ScrollHandler`.
   Compare all effective ordinary grounded direction/B
   masks from 6950. At 6953 report the greatest held X
   separately. Continue leaders with at least gap 122.
2. Use the exact ordinary horizontal recurrence through
   6971 and test a fresh A from a grounded running cache
   on 6954–6961. Check all effective launch inputs and
   ordinary Right+B afterward in the movement model.
   Grant uninterrupted dry motion before the lift. Score
   held position, X and raw 40 independently. Keep one
   recipe per identical movement state. Cap this pass
   at one million moves and 100,000 states per layer.
   Separately bound the earliest possible return to the
   Y120–135 second-strip side band from actual 6949
   footing. Give each possible fresh launch its strongest
   class consistent with two raw units of acceleration
   per preceding update, then compare the 6960 restart
   deadline.
3. Select at most four useful on-pace recipes and compare
   short first hops with one, three or six A updates.
   Compare at most three later lift starts on 6973–6975
   with inherited A15, and a Right+B-only lift choice.
   Allow at most 48 changed histories and 13,000 native
   moves through 7055 including a restored control.
   Independently pin one useful fractional lead or a
   real larger gap from power-on. A bridge with gap 132
   and pace, and a viable shore, earns source 47/0 by
   7160, World 8 by 7710, playable 8-1 by 7912 and the
   calibrated displayed axe. Preserve controller 2,
   opposing directions and FM2 commands. Keep bulk
   output under ignored local/experiments/E492.

4. If the projected early hops leave Mario airborne at
   the lift launch, test the model's fastest grounded
   recipe separately. Also try each one-to-four-update
   Left+Right+B hold starting at 6950, followed by
   ordinary Right+B. Deduplicate identical floor input.
   Test fresh lift jumps on 6970–6975 with A15 or A17
   so an earlier arrival can still meet the platform.
   Allow at most 60 changed histories and 16,000 native
   moves through 7055. Apply the same original-start
   confirmation and scoring to any surviving lead.

## Results

The verified floor and camera model matches all 22
unmodified movement updates from 6949 through 6971.
Across 740,553 movement checks, the best held position
is X861.8125, five sixteenths ahead of E489. The whole
camera gap remains 122. From actual 6949 support, even
the fastest freshly launched jump stays at Y138 or lower
on screen through the 6960 second-strip reset deadline.
The side-probe height band ends at Y135.

The 48 immediate-hop trials miss the following lift
launch and yield zero capped dry-shore states. The 48
grounded continuation trials yield 36. Holding Left+Right+B
on 6950–6953 raises raw speed from 21 to 23 on the final
held update. Returning to Right+B from 6954 reaches raw 40
earlier. Fresh Right+B+A on 6973 for 17 updates carries the
increased speed over the lift. The two batches use 24,498
native advances including the restored controls.

| Frame | E489 X | Retuned X | Gain |
| ---: | ---: | ---: | ---: |
| 6953 | 861.5 | 861.8125 | 5/16 |
| 6971 | 894.8125 | 898.4375 | 58/16 |
| 6982 | 922.125 | 925.9375 | 61/16 |
| 7044 | 1077.125 | 1080.9375 | 61/16 |
| 7055 | 1104.625 | 1108.4375 | 61/16 |

Original-start pinned FCEUX matches all 107 native samples
through 7055 for the [retained movie](candidates/second-strip-floor-restart.fm2).
The combined shore gain against E489's matched pre-recovery
control is 65/16 pixels. The integer camera gap is still
122 at the bridge and dry shore. E493 examines whether the
additional pace can fund a later camera hold before the source.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E492-four-two-post-reset-floor-restart/restart.py \
  | diff -u experiments/E492-four-two-post-reset-floor-restart/evidence.json -
```
