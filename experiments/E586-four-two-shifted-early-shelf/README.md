# E586 · Test an earlier takeoff from the shifted gap-133 shelf

R000 is the displayed-axe reference. E582
stands on the dry lower brick on 6945,
keeps camera X680 through 6949 at X813.4375,
and starts its running hop on 6952.
E531's predecessor screen starts its A
comparison after the held update and
requires a running speed cache. A short
walking hop during this shifted hold may
reach a useful second contact earlier.
The first two possible running takeoffs
provide a separate pace comparison.

The fresh A branch chooses its vertical
class from the previous speed cache. The
fully grounded path can change facing,
while land-air motion retains it. Check
the exact stock order at `CheckForJumping`,
`X_Physics`, `OnGroundStateSub`,
`DoFootCheck` and `ScrollHandler`.

## Bounds

1. Authenticate the pinned E582 shore
   and earlier E479 control. Open only
   the measured E582 6945 dry shelf.
   Compare every effective nonnegative
   grounded direction and B choice
   through the later hold and the two
   early running launches, 6950 and 6951.
   Require X813 before the hold expires
   and a running cache of at least 25
   on the previous update for those
   launches. Allow every effective launch
   direction, then Right+B through 6965.
   Keep the farthest cap position per
   date and vertical class, at most four
   recipes. Limit to 250,000 movement
   checks and 20,000 live states.
2. Compare fresh Right+B+A on 6946–6949
   with A held 1–4 updates from the
   same authentic E582 floor. Keep the
   previous inputs and remove the standard
   6952 A. Add A1 and A3 native checks
   for each early running projection.
   Match real launch class, held gap,
   Y112 supports and capped crossing
   through 6984. Allow at most 24 changed
   movies and 8,200 native advances.
3. If a walking hop returns to the first
   brick at X828 or less and preserves
   gap 133, use up to two actual returns.
   Compare a one-update rehop on each
   of their first two observed grounded
   running-cache dates through 6964.
   At most four further native checks
   through 6984. A genuinely faster cap
   or earlier next shelf with equal pace
   and gap 133 earns at most three lift
   edge taps on 6988–6990 through 7055
   and one original-start FCEUX playback.
   A qualifying earlier source needs
   47/0 through descent, World 8 by 7710,
   playable 8-1 by 7912 and the calibrated
   displayed axe before scoring a gain.

Preserve both ports, commands and opposing
directions. Keep bulk observations under
ignored `local/experiments/E586/`.

The native comparison finds an earlier second
brick at the running cap and gap 133. Verify
one such contact from the original start through
6984 as a diagnostic if the position still
trails the shore comparison threshold. Keep its
controller movie and trace under ignored output.

## Results

E582 matches E479 one update later at all
111 compared samples from the lower floor to
the shore. The match includes X, Y, camera,
speed, both movement fractions, facing and
the camera hold. The grounded recurrence
matches another 20 consecutive E582 updates.

The exact early takeoff comparison takes
8,033 movement checks. Both legal running
takeoff dates reach at most **X846** and
raw 39 on 6965 with the fixed Right+B air
suffix. On that update E582 is already at
X848.3125 and raw 40. Both A1 native replays
match the modeled pace. Both A3 checks take
longer to settle onto the next brick.

All 16 short walking jumps keep 133 pixels
of separation on 6949. None returns to
Y112 on the first brick, so no grounded
rehop qualifies. Three reach the next brick
on 6975–6976 and are still below running cap
on 6984. The 20 changed histories use 7,803
native advances including the restored
control.

| Route | First running A | Second-brick Y112 support | X on 6984 | Gap on 6984 |
| --- | ---: | ---: | ---: | ---: |
| E582 | 6952 | 6972 at X865.8125 | 895.8125 | 133 |
| Earlier A1 | 6950 | 6970 at X858.5 | 893.5 | 133 |
| Next A1 | 6951 | 6971 at X861 | 893.5 | 133 |

The 6950 A1 makes the second brick **two
updates earlier** at raw 40, and the
original-start FCEUX replay matches all
40 native samples. It reaches the bridge
**37/16 pixel behind** E582. Even uninterrupted
raw 40 from 6984 reaches only X1333.5 on
7160, 14.5 pixels short of the source mouth.
No route qualifies for a lift-edge, source
or frame-rule improvement.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E586-four-two-shifted-early-shelf
python3 -B "$experiment/shelf.py" | diff -u "$experiment/evidence.json" -
```
