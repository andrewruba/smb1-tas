# E583 · Test the remaining measured 4-2 cap turns

R000 is the timing reference. E579 carries a 10/16-pixel
gain through the final return from its 7660 footing at
X935.5625 and raw −24. Holding Left+B reaches X813.0 on
7711. The real Down from the same grounded start reaches
X813.0625, two sixteenths east of the pipe mouth. E518
enters World 8 on 7711. The frame rule still needs 7710.

E579 tested three 7615 roof starts. The restored E518
control and three unused E564 tapes carry different real
position and force pairs on 7615. E579's best result came
from the usual position rather than the farthest-west
root. Test whether a remaining paired state can leave at
less outward speed, retain the 7659 support with a new
fraction, or improve the later measured support.

## Bounds

1. Authenticate E564's native job, movie hashes, original
   7161 source, X770 locked camera, small Mario and E025
   geometry. Verify E518's archived control and E579's
   two known support lines. Read the actual poses on 7615
   and check ordinary movement through the roof and first
   support of each inherited tape.

   | Root | X | Horizontal force | Vertical fraction |
   | --- | ---: | ---: | ---: |
   | Restored E518 | 929.5625 | 252 | 248 |
   | E564 west by 1/16 | 929.5 | 248 | 248 |
   | E564 west by 2/16 | 929.4375 | 248 | 248 |
   | E564 west by 3/16 | 929.375 | 240 | 248 |

2. Use E579's bitsets and exact collision order from all
   four roots. Compare first dry east run-off on 7630,
   7631, 7632 or 7633, with every ordinary grounded non-A
   effect and all four airborne directions. Exclude a
   second roof landing and the separately bounded east
   wall. Require raw −24 at Y128, with X at most 941.3125
   on 7658, 937.75 on 7659, 935.5625 on 7660, or 933.0625
   on 7661. The last two ceilings preserve E579's same
   favorable return projection. Retain the actual E518
   route as a control for the 7631 branch. Use up to 32
   million represented ground moves, one million ground
   states, 12 million ordered air moves and 350,000 air
   states per cohort. Report incomplete layers. Compare
   support X separately from the stored force residues.
3. A new sixteenth west of the comparable support target
   earns at most one pinned original-start replay. If its
   measured pose can improve the 7711 or 7710 reach, test
   the same bounded return as E579 and verify the lead in
   FCEUX through playable 8-1. A genuine frame-rule gain
   needs the earlier playable 8-1 and calibrated displayed
   axe. Preserve both ports, opposing pads and commands.
   Keep bulk output under ignored local E583.

### Replay the equal-X support with a new force class

The restored E518 root ties E579 at X935.5625 on 7660 with
a new horizontal force class. Recover its force-20 tape
by giving the predecessor replay one extra sixteenth of
eastward allowance and requiring the same best support.
Pin that one physical tape. If its last seven airborne
steps all stay at raw −24, compare the eight reachable
force phases at the same X and Y, in the same E579 return
horizon. Use up to 3.5 million ordered moves and 170,000
states per phase. Retune and pin one return only if it
beats E579 on latch date or X on 7710. Treat a matching
right-pipe position and different force as a local setup.

## Roof turn results

The sixteen comparisons complete **346,768,290**
represented ground moves and **16,022,504** ordered air
moves. The largest layer contains 387,826 ground states
or 82,681 air states. The E518 control matches on all
44 updates through its 7659 support.

| Root | 7658 support | 7659 support | 7660 support | 7661 support |
| --- | ---: | ---: | ---: | ---: |
| Restored E518 | — | 937.75 | **935.5625** | — |
| West by 1/16 | — | — | — | — |
| West by 2/16 | 941.3125 | — | — | — |
| West by 3/16 | 941.3125 | — | — | — |

The restored E518 release ties its usual date and X
with 21 distinct motion states. Its one-update-later
release ties E579's 7660 support at X935.5625 with
forces 20, 52, 84, 116, 148, 180, 212 and 244. Those
values differ from E579's eight forces at the same X.
None of the 7633 run-offs reaches a comparable projected
return pace. Every earlier qualified support ties its
published position threshold.

## Return results

The [pinned force-20 tape](candidates/earlier-offset-support.fm2)
leaves on 7632 at X957.375/Y32 and raw +9 with force 180.
It lands on 7660 at X935.5625/Y128 and raw −24. This
differs from E579's release and landing forces by 12,
with the same measured position and speed. Original-start
FCEUX matches all 45 ordered movement updates through
support.

All eight capped fall tapes match the same X and Y
through support in 7,723 native advances. The ordered
return checks **15,672,359** movements and completes
all eight forces. Its best middle-pipe path ties E579
at X815.5 on 7710 and reaches the correct modeled
7712 mouth at X810.5. The new force class earns no
faster physical return replay. E518 retains the fastest
verified entry at 7711.

[Roof evidence](evidence.json) · [Return evidence](phase-evidence.json) ·
[Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E583-four-two-remaining-roof-turn-origins
python3 -B "$experiment/remaining_turn.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/phase_return.py" | diff -u "$experiment/phase-evidence.json" -
```
