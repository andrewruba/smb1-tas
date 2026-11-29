# E304 · Carry a camera-close 1-2 roof approach past the plant

R000 enters the correct World 4 pipe on 3766 and starts playable 4-1 on
3981. The earlier boundary needs the intended entry by 3758 and playable
4-1 by 3960 under the measured loading phase. E302 verifies a full-speed
middle-pipe landing on 3700 at X2923.0625/Y128 and camera X2793, 130
integer pixels behind Mario. E303's initial support relaxation gives
the same landing at separation 128 only 1/16 pixel of return margin.
Its tighter follow-up places that case 2.5 pixels short. Test whether a
stock input approach can create the camera lead and how the actual turn
responds. [E302 crossing](../E302-one-two-delayed-plant-crossing/README.md) · [E303 return bound](../E303-one-two-turn-camera-margin/README.md)

## Archived starting movie

Use `local/experiments/E191/approach-001/candidates/sep128-p1-r2.fm2`
with SHA-256 `6e56ebfcecdef18884e455043079ae205928edc9b99547ba35371b031e934d75`.
This native movie shares the E184 pinned prefix through 3585. Verify the
existing E191 run and trace hashes and the selected episode ID. Reuse
the unchanged movie through 3598, checking all saved baseline RAM
samples in common. Its archived 3661 state is grounded at
X2824.8125/Y64, raw and cached speed 40, horizontal force 204, camera
X2696 and separation 128. Continuous Right+B is still supported on 3662
at X2827.3125, then loses the roof on 3663 at X2829.8125. E184's pinned
prefix reaches camera X2560 on 3569 at game counter 100, matching E302's
middle-plant creation update. On 3661 the E191 movie and E302 both
show the X2920 plant at Y136, speed −1 and timer 19.

Two source-calculated running prefixes keep positive speed through the
seam, the same camera-timer release, and separation 128. From the exact
archived movie replace Right+B with Left+Right and neither A nor B on
3599 and 3609. For the second prefix change 3601 the same way. The
ground movement calculation matches the unchanged archived samples from
3585 through 3661. The two changes project X2825.625/Y64 on 3661. The
three changes project X2825.5625/Y64. Both project raw/cache 40,
horizontal force 100 and camera X2697 on 3661. At the running cap a
fresh jump on 3662 moves 97.5 pixels by 3700. The three-change case
projects E302's exact landing X with camera X2795. The two-change case
projects X2923.125 and the same camera. These are movement projections.
The emulator checks floor support, plant collision, and camera phase.

## Bounded native comparison

From the unchanged 3598 prefix run these 11 changed movies to 3702:

- From the original approach, compare fresh Right+B+A on 3662, 3663
  and 3664, with 1, 2 or 3 consecutive A inputs. The 3664 cases clamp
  with Left+Right on 3662 and use Right+B on 3663. That projects
  X2827.9375/Y64 with cache 26 on 3663, keeping the running jump
  profile. The roof's final left-foot support is X2828.9375.
- From each of the two changed ground prefixes, use fresh Right+B+A
  on 3662–3663. Use Right+B before takeoff once past the specified
  preparation and after the A hold for all movies.

The scout ceiling is 4,950 native advances including the original and
restored comparisons. Preserve both controller ports except the stated
controller 1 changes, all FM2 commands, and the full original start.
Check takeoff eligibility, X/Y, raw and cached speed, horizontal force,
side collision mask and timer, camera and parser state, actual middle
support, game-counter parity, and both player and plant box edges from
3698 through 3702. At 3700 on E302 the odd game counter skips the enemy
check; on 3701 the plant top is 161 and the supported player's bottom is
160. A later launch changes their vertical overlap. Read `ScrollHandler`,
`CheckForJumping`, `X_Physics`, `MovePiranhaPlant`, `PlayerEnemyCollision`
and `ImpedePlayerMove` in the [verified game code](../../docs/GAME_CODE.md).

## Conditional return and scoring

Continue at most two distinct states that remain live and supported on
the middle pipe on 3702, with positive raw/cache at least 36, camera at
least X2799 and integer separation at most 128. Rank by farther camera,
narrower separation, then smaller X. Try Left+B starting on 3703–3708,
either directly or with a first-update Left+Right clamp. Also compare
the 3704 and 3706 clamps with one additional Left+Right input on 3713
or 3715. Use Right+B before the turn and Left+B after the specified
clamps. These 16 changed turns per selected approach reach 3718 with a
combined ceiling of 7,980 native advances including controls.

Require a live correct mapping by 3718. From the actual 3718 pose, grant
an instant stop if still moving east, up to two raw speed units of
westward acceleration per update to the cap, and a minimum one-pixel
westward step while that is faster. Continue only if this favorable
movement bound reaches X2860.9375 by 3758. From at most two prefixes,
compare Left+B with and without a fresh one-update Left+B+A on 3734.
Use Down alone on 3758, then continue through 4010. These timing
comparisons have a combined ceiling of 9,772 native advances including
controls. Record actual pipe height, effective Down, correct destination,
and playable 4-1. An earlier playable split earns calibrated full-run
verification. Pin the strongest useful local movie from power-on in
FCEUX and compare the overlapping full RAM trace. Keep bulk outputs in
`local/experiments/E304/`.

## Verified result

The 11 changed scouts complete in 4,950 native advances. The restored
control matches all 104 post-branch updates and the unchanged replay
matches all 48 overlapping E191 RAM samples. Seven changed movies are
still supported on 3702. Four meet the continuation gate. The two
changed ground prefixes are selected at camera X2800, one pixel farther
east than the other qualifying scouts.

The [retained movie](candidates/camera-close-plant-crossing.fm2) uses all
three Left+Right inputs. On 3700 it matches E302's body pose at
X2923.0625/Y128 and raw/cache 40 while the camera reaches X2795, **two
pixels farther east**. The two-input variant lands at X2923.125 with the
same camera. Both produce the expected plant phase and the following
collision checks.

| Update | Mario X/Y, retained | Camera X | Player box bottom / plant box top |
| ---: | --- | ---: | --- |
| 3699 | 2920.5625 / 126 | 2792 | 158 / 160 |
| 3700 | 2923.0625 / 128 | 2795 | 162 / 160, odd counter skips the check |
| 3701 | 2925.5625 / 128 | 2797 | 160 / 161 |

The original-prefix three-update A hold from 3663 also lands safely on
3700 at X2922.3125 and camera X2794. Its two-update hold hits the plant on
3701. The 3664 clamp preparation reaches the predicted X2827.9375/Y64
and cache 26, and all three jumps survive through 3702 at camera X2790.
Their slower approach misses the continuation camera gate.

The 32 turns use 7,980 native advances. Twenty-four load the correct
warp and stay live through 3718. The earliest mapping is on 3709 at
X2944.375, camera X2816, beyond the middle pipe's support. It precedes
E302's earliest mapping by one update. All 24 mapped states are still
moving east on 3718. The retained 3705 clamp loads the correct mapping
on 3715 at X2944/Y132 with raw speed +8. It reaches 3718 at
X2944.875/Y140 and raw +3. Even a favorable instant stop and 79.75 pixels
of westward travel leave X2865.125 at the deadline, **4.1875 pixels east
of the mouth**. This improves E302's comparable bound by 2.1875 pixels.
No turn qualifies for a 3758 Down trial.

Pinned original-start FCEUX matches all 121 native full-RAM samples for
the retained movie through 3718. E303's tighter support check places
the modeled deficit for this landing and separation at 2.5 pixels even
with idealized input choices. Separation 126 is the widest tested
setting with any modeled deadline margin at this exact landing. No
earlier playable 4-1 was observed. [Compact evidence](evidence.json)

```sh
for stage in check scout turn timing; do
  python3 -B experiments/E304-one-two-camera-close-plant-crossing/close_crossing.py "$stage"
done
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E304-one-two-camera-close-plant-crossing/close_crossing.py verify
python3 -B experiments/E304-one-two-camera-close-plant-crossing/close_crossing.py report \
  | diff -u experiments/E304-one-two-camera-close-plant-crossing/evidence.json -
```
