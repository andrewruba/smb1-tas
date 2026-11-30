# E569 · Preserve facing at the one-sixteenth 4-2 roof edge

Use R000 for timing and the two matched E564 movies. Both
use the intended 7161 source and the same route from the
early low pipe. On 7631 they differ by 1/16 pixel.
The X957 movie walks off with raw +11 and facing 3.
The X956.9375 movie remains grounded, then uses Left
on 7632, setting facing 2 and losing the fast westward
fall. Its first support is X945.1875/raw −16 on 7660.

Try a different ground input on that extra supported
update. Holding the earlier facing could preserve the
faster leftward acceleration. Also vary the preceding
few rows to see whether the westward preparation can
still leave on 7631 without paying more speed or X than
the matched control.

## Bounds

- Authenticate the E564 native pair, the pinned
  full-speed movie and a fresh original-start replay
  of the one-sixteenth-westward control on 7627–7660.
  Check the intended source, warp control 6, loaded
  lip and stock order of feet and sides. Compare the
  two matching movement states and distinct last
  ground samples.
- From each actual 7627 pose, vary the distinct ground
  non-A effects until the first east dry release on
  7631 or 7632. Then compare all four air directions
  through first right-pipe support, excluding another
  reland or the separately bounded east wall. Require
  raw −24 at X937.75 or farther west on 7659, or
  X936.25 or farther west on 7660. Those thresholds
  compare to E564's pinned active route and E556's
  later support. Follow the fixed single-row
  facing-preserving repair separately to measure its
  real contribution without the earlier steering.
  Allow two million moves and 120,000 states per
  layer per cohort.
- Replay at most two useful paths and their controls
  through 7660, then pin up to two resulting moves
  from original start. Use the fixed verified E564
  or E556 pipe continuation when the resulting
  support admits it, checking actual World 8 and
  playable 8-1. A 7710 latch requires playable 8-1
  on 7912 and calibrated axe timing for a frame-rule
  claim. Preserve both ports, original commands and
  simultaneous directions. Keep bulk output in E569.

## Results

The new westward-control FCEUX replay matches all 34
archived native samples. The matched last-ground poses
on 7630 have the same motion and are 1/16 apart in X.
The stock model groups all non-A inputs by their X,
raw speed, facing and support result on 7631.

| Input on 7631 | Cap control | Westward control |
| --- | --- | --- |
| Neutral | X957, raw +11, facing 3, falls | X956.9375, raw +11, facing 3, grounded |
| Left | X957, raw +11, facing 2, falls | X956.9375, raw +11, facing 2, grounded |
| Left+Right | X957.1875, raw +14, facing 3, falls | X957.125, raw +14, facing 3, falls |
| Right | X957.25, raw +15, facing 1, falls | X957.1875, raw +15, facing 1, falls |

The four complete cohorts use 25,626 ordered moves.
The cap root ties its X937.75 support on 7659. The
westward root can leave on 7631 with more outward
speed but reaches no 7659 support at the comparator.
On 7632 the westward root admits 15 cap-speed landings
at X936.1875 or X936.25 on 7660.

Replacing the delayed grounded Left on 7632 with
neutral preserves facing 3 while keeping X957.5625
and raw +10 at the release. This one-row repair moves
the first right-pipe support from X945.1875/raw −16
to **X936.1875/raw −24** on 7660. Pinned FCEUX
verifies the faster fall and the fixed E556 return.

The [retained movie](candidates/west-7632-support.fm2)
uses Left+Right+Down+B as the equivalent grounded
neutral effect and coasts on 7660. It keeps the repaired
support and changes landing force from 112 to 16.
With the same post-support inputs as E556, the movie
banks the westward sixteenth through the return.

| Verified checkpoint | E556 | E569 |
| --- | ---: | ---: |
| Right-pipe X on 7660 | 936.25 | 936.1875 |
| X on 7710 | 816.1875 | 816.125 |
| World 8 X on 7712 | 811.1875 | 811.125 |
| Playable 8-1 | 7933 | 7933 |

Both changed paths replay from power-on through 7940
in pinned FCEUX. The earlier cap route still reaches
World 8 on 7711, and the best frame-rule result is
unchanged.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E569-four-two-sixteenth-roof-release
python3 -B "$experiment/release.py" --play | diff -u "$experiment/evidence.json" -
```
