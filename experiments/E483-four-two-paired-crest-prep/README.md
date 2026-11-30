# E483 · Pair pre-crest coasts on the gap-133 4-2 route

R000 is the timing reference. E479's pinned input movie gains
1/16 pixel over E474 at the same gap of 133. The three edits
reach raw 40 on 6958 and X1073.3125 at the shore check on
7054. On E474's normal crest, the last pre-contact running
position is just below the next whole camera pixel. E479's
single B-only edits on 6889 or 6898 reach X772 exactly on
6910 and miss the usual first contact. The earlier single
6888 edit instead returns to the control X771.9375 by 6910.

In the stock movement code, the capped running row adds 228
force units while a grounded B-only row applies 208 units of
deceleration. E479's single-row change preserves +76 modulo 256
after the transition to capped walking. A second B-only row
repeats the phase change with a different positional carry.
Test whether a playable pair can keep the measured camera and
reach a stronger walking crest remainder. One walking-cap coast
then skips the usual 416 force units without lowering raw 24.

## Bounds

1. Start from E479's authenticated pinned 6887 state and E474's
   unchanged FM2. Match the ordinary horizontal recurrence and
   whole-pixel camera movement against E479's saved native
   baseline and the twelve single B-only edits through 6910.
   Confirm the pinned E474 overlap. Compute all 66 pairs of
   B-only rows among 6888–6899 with the unchanged 6900 setup
   and 6902 A launch. Allow at most 2,000 movement checks.
   Keep the X771 integer column at 6910, camera X659, ordinary
   running direction and capped walking speed. Distinguish the
   position, camera and exact movement state before pruning.
2. For at most three distinct viable roots, prefer farther X and
   keep the earliest pair at the same state. Compare zero through
   seven capped coasts ending on 6918 and keep both E474 hops.
   Allow at most 24 native tapes and 11,400 native moves through
   7054 including restoration of the E474 control. Verify the
   modeled crest and measure the collision, gap 133, and actual
   running shore against pinned E479. Preserve both ports,
   simultaneous directions and original FM2 command rows.
3. Pin one new shore lead in FCEUX from power-on. A paced
   candidate still needs the real 47/0 source by 7160, World 8
   by 7710, playable 8-1 by 7912 and an earlier calibrated axe.
   Keep bulk outputs under ignored `local/experiments/E483/`.

The paired approach calculation finds only five viable X states,
all with force 24 at the crest. If none of the three farthest
states improves on E479, replay the remaining two whole-column
matches at all eight coast counts. This adds at most 16 tapes
and 10,000 native moves through the same horizon.

If a pair ties E479 at the shore with a different force, apply
E479's exact ground and first-hop comparison to its measured
6944 floor state and the pinned E479 6944 state. Require the
held X813 column for gap 133 and score real code motion through
6964. Allow one million modeled moves per root. If the model
admits greater X at raw 40, play the strongest actual recipe
with the three shore taps from 6987–6989, at most 3 tapes and
8,000 native moves. Confirm any surviving gain from power-on.

## Results

The movement recurrence matches all 299 archived control and
single-edit updates. The 66 paired schedules use 1,518 model
checks and collapse to five crest states from X771.6875 to
X771.9375. They all have camera X659, raw 24 and force 24 on
6910. The two farthest schedules keep the same X as E479.

The two batches test all eight coast counts on all five states.
All 40 histories reproduce their projected crest and use 21,122
native updates with the restored controls. Eighteen reach the
full-speed shore with gap 133. The best uses B alone on **6889**
and **6891**, then releases Right on **6915–6918** while retaining
B+A. It ties E479's 7024 first shore and X1073.3125 at raw 40 on
7054. Its horizontal force is 12 units higher modulo 256.

| Sample | Pinned E479 X / force | Paired native X / force |
| --- | ---: | ---: |
| First stop, 6924 | 791.9375 / 140 | 791.9375 / 152 |
| Last east correction, 6933 | 800.8125 / 236 | 800.8125 / 248 |
| First floor, 6944 | 807.8125 / 204 | 807.8125 / 216 |
| Last held update, 6948 | 813.4375 / 116 | 813.4375 / 128 |
| Shore checkpoint, 7054 | 1073.3125 / 248 | 1073.3125 / 4 |

The held-floor comparison validates 20 measured movement updates
per root and covers 618,767 checks from E479 plus 643,833 from
the paired floor. The best projection from both still reaches
**X848.3125 at raw 40 on 6964**, using the existing 6951 tap.
The paired floor is 1/16 farther east than E479's best projection
for a 6952 tap, which still trails the measured 6951 line by
5/16. There is no new shore lead to pin. The tied native phase
has the same pace shortfall before the source-pipe deadline.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E483-four-two-paired-crest-prep
python3 -B "$experiment/prep.py" | diff -u "$experiment/evidence.json" -
```
