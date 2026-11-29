# E302 · Delay the 1-2 middle-pipe landing past the plant check

R000 enters the intended World 4 pipe on 3766 and reaches playable
4-1 on 3981. The earlier ordinary pipe cutoff is 3758, with playable
4-1 on 3960. The intended pipe needs warp mapping 4 and correct Down
input at pipe height and X2860.9375 or farther west. A gained split
earns an original-start replay through the calibrated displayed axe.

The E227 fast route lands on the middle pipe at X2924.1875/Y128 on
3698 with raw/cache +40 and camera X2794. It dies on 3699 when the
player's bottom and the plant's top are both Y160. E231's immediate
bounce stays alive but carries Mario too far east to return in time.
Its roof comparison launches on 3659–3660 with three to five A
updates. Those jumps can hit the ceiling, shortening the descent.
This test shifts the ceiling-clear, two-update A jump two updates
later by staying on the roof long enough for a fresh A on 3662.

## Exact parent and smallest comparison

Use the tracked E227 `faster-lower-roof.fm2` through 3657 and pin the
saved FCEUX trace. At that point Mario is at X2821.6875/Y64, camera
X2691, raw/cache +40, horizontal force 244 and Left masked. The
unchanged 3658 state is X2824.1875 with camera X2694 and force 216.
On 3659, press Left+Right to clamp grounded speed to raw +24. Use
Right+B on 3660 and Left+B on 3661. The checked movement calculation
predicts X2828.875/Y64 at raw/cache +25, still west of integer X2829
where the left foot loses the last roof tile. Use fresh Right+B+A on
3662–3663 and Right+B thereafter. The low-ceiling arc is the same
running jump profile as E227's earlier two-update A launch. It
predicts raw +40 again by 3670, X2920.5625/Y126 on 3699 and middle-pipe
support at X2923.0625/Y128 on 3700. An optional neutral 3658 changes
only the preparation phase at that update and predicts X2828.9375
with raw/cache +26 at takeoff, the last supported sixteenth.

The middle plant at X2920 is created by the first pipe column when
camera X reaches 2560 on the parent route, on 3569. It descends every
other game update. Its Y146 on 3699 makes box top 160, so the proposed
Y126 has a two-pixel clearance. On 3700 the game frame counter is odd
and player-enemy collision is skipped. The plant reaches Y147 on the
same update. On 3701 a Y128 player has bottom 160 and the plant top is
161. Read `ScrollHandler`, `VerticalPipe`, `MovePiranhaPlant`,
`CheckForJumping`, `X_Physics` and `PlayerEnemyCollision` in the verified
`prg.asm` at 4165, 3417, 9717, 4910, 4991 and 10468. Check the actual
frame counter, middle-plant state and both collision-box edges.

## Bounded native checks and conditional timing

From 3657 compare Right+B or neutral on 3658, then the specified
Left+Right and Right+B on 3659–3660. Use Left+B or neutral on 3661,
followed by fresh Right+B+A on 3662 for one, two or three updates.
Add the two earlier controls that start the two-update A hold on
3661 instead. Use Right+B otherwise through 3702. This is 14 edits,
plus the unchanged and restored comparison, and no more than 4,377
native advances. Check the roof extent and cache on 3661, the real
takeoff, the pre-contact Y and plant phase through 3701, and live
Y128 ground at 3700–3702. Keep commands and controller 2 identical.

Continue only from up to two measured survivors that remain in engine
8 on 3702 after actual Y128 middle support by 3701, with raw/cache at
least +38 and camera X2792 or farther east. From each 3702 frame test
turn starts on 3703–3706, with either immediate Left+B or one
Left+Right update before holding Left+B. Maintain Right+B before the
turn and stop on 3718. These eight fixed checks per root allow at most
7,724 further native advances with controls. Log the first warp mapping
4 and the first westward pose, including support, X, signed raw speed
and camera. Preserve both original controller ports before the branch,
plus all command rows and unedited controller 2.

The current route's integer separation is 130. With that width, camera
X2816 requires Mario X2946 or farther east, beyond the X2940.9375 support
edge. At X2946 with zero speed on 3715, even starting ordinary westward
acceleration at two raw units per update falls 1.3125 pixels short of
the 3758 mouth. From any observed correctly mapped westward state,
grant two raw units per update to raw −40 and unobstructed floor motion
through 3758. Keep at most two observed return prefixes that can reach
X2860.9375 under that allowance. From each compare uninterrupted Left+B
with a one-update Left+B+A hop on 3734, then Down only on 3758 and the
original later rows through 4010. These four timing comparisons have a
separate ceiling of 9,772 native advances with controls. Score the
actual intended pipe and playable 4-1. If only a useful local survivor
qualifies, retain one original-start pinned FCEUX comparison of the
survival. A timing candidate earns independent pinned comparison of the
correct playable split; pin the calibrated finish if it advances.
Keep bulk data in ignored `local/experiments/E302/`.

## Verified result

The 14 scouts complete with the direct and restored controls. All four
3662 two-update A histories land on the middle pipe on 3700 and
remain live at raw +40 through 3702. Both 3661 launch controls enter
the injury engine on 3699. In the [retained later landing](candidates/delayed-middle-landing.fm2),
the 3661 preparation stops at X2828.875/Y64 and raw/cache 25, and the
next update jumps. The optional neutral 3658 reaches the predicted
X2828.9375 and raw/cache 26, then lands 3/16 pixel farther east.

| Frame | Retained Mario X/Y | Camera X | Player box bottom / plant box top | Result |
| ---: | --- | ---: | --- | --- |
| 3699 | 2920.5625 / 126 | 2790 | 158 / 160 | Two vertical pixels clear on the checked update |
| 3700 | 2923.0625 / 128 | 2793 | 162 / 160 | Foot lands at Y128 and the odd counter skips the enemy check |
| 3701 | 2925.5625 / 128 | 2795 | 160 / 161 | Plant is one pixel below the box on the next checked update |

The 16 turn checks yield 10 correct mappings. The earliest loads on
3710 with Mario falling beyond the middle support and still moving
east. The retained route uses the 3706 Left+Right clamp. It loads the
mapping on 3716 at X2946.4375/Y137 and raw +8. All 10 mapped Mario states
still move east on 3718. The farthest west is the retained pose at
X2947.0625/Y144 and raw +4.

Even an immediate zero-speed reset on 3718, two raw units of acceleration
west per update to the running cap and a free one-pixel west step whenever
that is faster grant at most 79.75 pixels in the remaining 40 updates.
The most favorable resulting X2867.3125 is **6.375 pixels east** of the
X2860.9375 mouth. This is a favorable movement bound for the measured
mapped states. No return qualified for Down-entry timing. The retained
movie matches all 62 native full-RAM samples in pinned power-on FCEUX
through 3718.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
for stage in check scout turn timing; do
  python3 -B experiments/E302-one-two-delayed-plant-crossing/crossing.py "$stage"
done
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E302-one-two-delayed-plant-crossing/crossing.py verify
python3 -B experiments/E302-one-two-delayed-plant-crossing/crossing.py report \
  | diff -u experiments/E302-one-two-delayed-plant-crossing/evidence.json -
```
