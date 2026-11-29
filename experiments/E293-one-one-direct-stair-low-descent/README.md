# E293 · Test two missing running descents from the direct 1-1 stair

R000 reaches playable 1-2 on 2486 and finishes at the displayed axe on
17,868. E235 and E258 start the castle task on 1414 after missing the
X3267 probe on 1413 by a quarter pixel. The six-interval timer must write
by 1816 for the preceding playable 1-2 boundary at 2465 under the observed
ending. Use the actual next playable section to score any change.

E290 lands directly on the Y64 stair at X2981.5625 on 1211 with raw and
cached speed 40. Its right-facing Y152 descent reaches Y168 and Y172 on
1282 and 1283, then Y176 on 1284. A slightly higher descent at the same
horizontal pace could give three deep foot checks before the floor,
as in E235's Y165, Y169 and Y173 samples. `DoFootCheck` distinguishes
the deep ejection from a grounded landing, `HandleClimbing` checks the
shaft, and `FlagpoleRoutine` gates immediate engine 5 at Y162 or lower
on screen (`prg.asm` lines 11180–11233, 11371–11455, 5466–5506).

## Fixed native comparison

Use each exact saved E290 pilot movie `j1175-32-coast` and `j1175-32-run`
through 1211. Their forces are 4 and 248. Use Right+B from 1212 through
1278, adding A on either 1215–1231 or 1216–1231. These two holds were
absent from E290 and the source calculation predicts Y149 and Y150 on
1278, respectively. Check actual first A, Y48 support, face and movement
direction, X, Y, speeds and fractions. Run two trials for each starting
movie, plus the default and restoration comparisons, for at most 2,958
native updates. Require actual f1278 X3149.0625, expected height, positive
vertical speed and right-facing movement at raw and cached speed 40 before
the conditional comparison.

For each qualified new movie, compare Left+B and Right+B independently
on each of 1273–1278, with A released. This is at most 64 schedules per
movie, including the unchanged sequence, or 256 overall. The branch
after 1272 keeps all earlier movie rows. Preserve command rows and
controller 2 in both stages. Match the saved approach and the full
small-Mario movement tuple at each update using the E127 movement model.
The native ceiling for four completed approach jobs is 6,672 updates
including controls. This varies only the six final running updates of
the new Y149/Y150 arcs. E291 covers the inherited E290 poses and Y152
force preparation. E248 tested eight right-facing Y150 poses from its
two later stair jumps.

## Bounded contact and timing comparison

Group the measured states by Y on 1278 and keep one witness per distinct
movement tuple, marking overlaps with the E248 archives. Use E127 and
E167's checked dry contact calculation and permissive reachability cut
through 1289, including simultaneous controller directions. Limit each
height to six million advances and 500,000 live poses. Report an arm
as incomplete if it reaches a limit. Keep ranks by grab frame, height,
moving direction and projected timer, using the normal Y164 ending as
the timing projection. Keep the projection separate from playback.

Replay up to three modeled leaders through 2520 and always replay the
unchanged approach of one qualified Y150 route as a geometry comparator
(Y149 if the Y150 route fails to reach the expected pose). Use the common
R000 prefix through 1048, preserve the E290 comparator's input through
1289, then use the stock suffix. Use stock and restored controls and at most 11,352
native updates. Observe first shaft attachment, immediate engine 5,
castle task 2, six-interval timer write and actual playable 1-2. Replay
the strongest contact qualifier from power-on in pinned FCEUX. If there
is no new timing qualifier, pin the approach comparator. Any earlier
playable split earns a retimed full movie check through the E001
calibrated displayed axe and ending. The ROM, native core and pinned
FCEUX come from `toolchain.json`. Keep raw observations in ignored
`local/experiments/E293/`.

## Results

All four takeoffs reach their expected running pose and skip the Y48
landing. Both heights reach X3149.0625 at raw and cached speed 40 on
1278. The f1215 jump has Y149/fraction168 and the f1216 jump has
Y150/fraction32. The original staircase roots produce horizontal
forces 176 and 164 respectively. All 256 steering schedules match the
movement model across 1,536 updates. They cover X3147.75–3149.0625
and raw speeds 34–40 at 1278, leaving 78 distinct poses per height and
zero exact overlaps with E248's checked approaches.

Both height groups finish the contact screen through 1289 after
1,115,330 advances per height. Each has 13 direct contact classes,
all at Y164. The best rightward grab for each is X3161.375 on 1288
and projects the timer on 1817. The [Y149 direct grab](candidates/direct-grab-01.fm2)
uses `coast-y149 / RRRLLL`. It reaches X3148.6875 on 1278 at raw and
cached speed 37, still facing and moving right. Both native playback
and pinned FCEUX from power-on reach X3266.6875 on 1413, 5/16 pixel
short of the castle probe. The castle starts on 1414, the timer writes
on 1817 and playable 1-2 starts on 2486. All 89 native full-RAM samples
match the pinned replay through 2520.

The unsteered [Y150 witness](candidates/right-facing-y150.fm2) uses
`j1175-32-coast` and Right+B+A on 1216–1231. It reaches the predicted
Y150 on 1278, lands on the flag base at Y160 on 1281 and enters
ordinary flag lowering on 1282. The timer writes on 1850 and playable
1-2 starts on 2507. Pinned FCEUX from power-on matches all 92 native
full-RAM samples through 2520. The preparation supplies distinct approaches
within the required three-check descent band. The tested continuations
do not improve the playable split.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
for stage in check pilot approach model timing; do
  python3 -B experiments/E293-one-one-direct-stair-low-descent/descents.py "$stage"
done
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E293-one-one-direct-stair-low-descent/descents.py verify
python3 -B experiments/E293-one-one-direct-stair-low-descent/descents.py report \
  | diff -u experiments/E293-one-one-direct-stair-low-descent/evidence.json -
```
