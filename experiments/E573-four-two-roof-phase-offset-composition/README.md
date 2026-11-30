# E573 · Compose the roof phase with the westward sixteenth

Use R000 for timing. E568's pinned Y96 jump reaches the
roof with vertical carry 64. Its fixed cap turn ties the
7711 World 8 route. E569 carries one sixteenth less
eastward pace to the lip, preserves facing 3 on its
delayed release and lands at X936.1875/raw −24 on 7660.
Compare the actual composition and one earlier roof
phase on the other side of the dry collision threshold.

The E568 archive has a separate A14 on 7524 that reaches
the main roof on 7546 with vertical carry 40. E206 groups
ordinary drops into the two signatures represented by
0 and 248. The pinned carry 64 is on the 248 side of that
boundary. The observed carry 40 may expose the other
ordered fall geometry at the same horizontal pace.

## Bounds

- Authenticate the E568 and E569 original-start tapes,
  E568's actual native A14 archive, the common 7161
  source and the loaded roof and right-pipe geometry.
  Compare the complete dry collision signatures of 64,
  248, 40 and 0 against E206.
- Apply E569's earlier 1/16-pixel position shift and
  facing-preserving release to E568's pinned A32.
  Also tune E568's actual early A14 using only
  Right+B or B-only while retaining its original A,
  horizontal cap and exact X pace. Keep one schedule
  per complete motion tuple for the cap lock match.
  Allow at most 100,000 movement checks. Require
  the exact E568 motion at 7596 with the observed
  carry 40. Try that new cap route and its matched
  one-sixteenth-west variant, with the corresponding
  E568 or E569 inputs after the lock. Allow three
  changed tapes and a restored control in at most
  9,000 native advances through 7661.
- From each actual carry-40 position on 7627, compare
  all distinct non-A ground inputs through a first east
  release on 7630 or 7631. Use all four airborne
  effects through first right-pipe support, excluding
  a second roof reland or the independently bounded
  east wall. Require raw −24 and compare X937.75
  on 7659 or X936.1875 on 7660. Allow two million
  exact moves and 120,000 states per layer per cohort.
  Keep timing, same-date X, and force distinct.
- Replay at most one useful earlier or farther-west
  support and one matched vertical-phase diagnostic
  in original-start FCEUX. End at first support.
  Compare the 7710 projection without changing the
  already verified post-support returns. Preserve
  both controller ports, commands and simultaneous
  directions. Keep bulk results in ignored E573.

### Check the low-phase side sample at Y55

The shifted carry-40 tape alone hits the roof side on
7642 at Y55 and loses raw speed. The carry-64 sample
is already at Y56. Start from the actual carry-40 pose
on 7641 and compare all four horizontal input effects
on 7642. Hold Left afterward through 7661. This includes
a one-update coast that should keep the left side probe
east of the roof until vertical clearance. Allow four
change schedules and one restored control in at most
8,000 native advances. Pin the strongest first support
from original start as the one useful support test.

## Results

The carry-64 and carry-248 dry fall signatures agree. The
carry-40 and carry-0 signatures agree and form a different
group. The earlier A14 retains carry 40 while nine Right
omissions recover the cap turn's exact horizontal motion at
7596. All three composed paths retained the room-entry history
and reached grounded Y128 on the right pipe.

| Composition | First Y32 roof | Departure | First Y128 support X | Raw speed | Force |
| --- | ---: | ---: | --- | ---: | ---: |
| Carry 64 with west offset | 7565 | 7632 | 7660 at 936.1875 | −24 | 16 |
| Carry 40 at usual cap X | 7546 | 7631 | 7660 at 936.25 | −24 | 112 |
| Carry 40 with west offset | 7546 | 7632 | 7661 at 943.5 | −19 | 80 |

The carry-64 composition matches E569's X on all 65 updates
from 7596 through 7660 and its horizontal movement state at
7660. It reaches support with vertical fraction 0 compared
with E569's 184. Original-start FCEUX matched all 206 native
RAM samples for the composition. Four bounded checks starting
at the measured carry-40 roots on 7627 used 18,912 modeled
moves. Each ran out of states that could meet the specified
7659 or 7660 X and cap-speed target.

On the carry-40 west path at 7641, Mario is at X958.375
with raw speed −5. Sampling Left at Y55 on 7642 puts the
left-side point under the roof. Collision pushes him back to
X958.9375 and resets his speed to 0. One coast update keeps
the left-side point clear at X958.0625, with raw speed −5
through the sample. At Y56 the carry-64 path already clears
this side check.

| Pad at 7642, then hold Left | X at 7642 | Raw speed at 7642 | First support X at 7661 | Raw speed at 7661 |
| --- | ---: | ---: | ---: | ---: |
| Neutral | 958.0625 | −5 | 935.875 | −24 |
| Right | 958.1875 | −3 | 937.1875 | −24 |
| Left | 958.9375 | 0 | 942.5625 | −24 |
| Right+Left | 958.1875 | −3 | 937.1875 | −24 |

The neutral movie lands 6.6875 pixels west of the matched
Left control on 7661 with the same horizontal force 144.
Original-start FCEUX matched all 21 native RAM samples from
the branch through first support. Its optimistic 7710 X is
816.875 even with uninterrupted movement at the cap, east
of the 812.9375 target. The experiment verified through
first support and found no frame-rule gain.

The selected movie, hashes, native poses, and movement check
counts are in [candidates/low-phase-side-coast.fm2](candidates/low-phase-side-coast.fm2)
and [evidence.json](evidence.json).

## Reproduce

```sh
set -o pipefail
experiment=experiments/E573-four-two-roof-phase-offset-composition
python3 -B "$experiment/compose.py" --play | diff -u "$experiment/evidence.json" -
```

The replay uses the local native and FCEUX archives from
E564, E568, and E569, authenticated by the script.
