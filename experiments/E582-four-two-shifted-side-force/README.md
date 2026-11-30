# E582 · Recover camera separation from the shifted brick contact

R000 is the displayed-axe reference. The E578
walk and one-update position offset stop on
6924 at camera X679 with A16 and 6925 at
camera X680 with A17. E578 leaves A16's
X790.4375 stop outside its restart screen.
Its A17 movie gives an inward correction
at X800.875 and runs four sixteenths short
of the next camera pixel when the hold expires.

Both paths reach raw 24 at 6918. Holding
Right at that cap changes the fractional
acceleration without moving Mario farther.
The side correction preserves that force
while clearing raw speed. A different
remainder at the first reverse can preserve
greater acceleration to the lower landing.
The lower camera of the A16 contact also
requires one pixel less X for the same gap.

## Bounds

1. Authenticate E578's original-start A17
   witness, native offset batch and the
   E479 FCEUX reference. Open from the
   unchanged A16 and A17 raw-24 phase on
   6918. Add Right while preserving B and
   the existing A hold for zero through
   six updates ending on 6924 for A16, and
   zero through seven ending on 6925 for
   A17. These cover the seven and eight
   remainders of the respective ordinary
   coast windows. Match the observed X,
   camera and descent at the first stop.
2. After each stop use one Left+B and
   then B until the first Y72-or-lower
   descent the offset batch observed, or
   one update earlier. Use Right+B through
   the first open descent, then the E479
   lower-strip pad pattern starting in the
   date corresponding to the release.
   Compare 30 controller histories,
   including the two E578-root comparisons,
   with at most 10,000 native advances
   through 6965. Verify the inward contact,
   dry Y112 footing, last held integer gap
   and X at cap on both 6964 and 6965.
3. If one route reaches gap 133, test up
   to three lift-edge timings with the
   strongest raw-40 phase through 7055.
   A raw-40 hold with a new fractional
   phase or gap earns one original-start
   FCEUX verification, through the shore
   if the edge tap succeeds. An earlier
   shore at gap 133 earns a compatible
   correct 47/0 source continuation.
   Score a boundary gain only with World
   8 by 7710, playable 8-1 by 7912 and
   calibrated displayed axe. Preserve
   commands, controller 2 and opposing
   inputs. Keep bulk work under ignored
   `local/experiments/E582/`.

## Results

All 30 histories match the known position,
height and camera at their first stops.
The A16 branch gets its last inward correction
on 6931 and holds at most X806.375 at camera
X679, for 127 pixels of separation. A17 with
the earlier release reaches gap 132. Four
A17 phases using the 6935 release reach
gap 133 with raw 40 by 6965.

The best phase holds **Right+B on 6920–6925**.
On 6925 it reaches the same X791.9375/Y53
stop with force 140. Left+B on 6926 reverses
with force 236 after the inward correction.
With E578's fixed coast the corresponding
force was 44. The larger remainder costs
1/16 pixel during the first inward step and
earns a stronger acceleration after the
side probe clears.

| Update | E578 X | E582 X | E582 raw speed | E582 gap |
| --- | ---: | ---: | ---: | ---: |
| Final inward correction, 6934 | 800.875 | 800.8125 | 0 | 120 |
| Lower footing, 6945 | 807.375 | 807.8125 | 18 | 127 |
| Last held update, 6949 | 812.75 | 813.4375 | 25 | 133 |
| Cap checkpoint, 6965 | | 848.3125 | 40 | 133 |
| First dry shore, 7025 | | 998.3125 | 40 | 133 |
| Shore checkpoint, 7055 | | 1073.3125 | 40 | 133 |

The shifted route gains **11/16 pixel** and
one integer camera pixel at the last held
update compared with E578. Two of the three
lift-edge taps carry gap 133 through the
shore. The earlier tap that succeeds occurs
on **6989**. Pinned original-start FCEUX
matches all **169** native RAM samples through
7055 for the [selected FM2](candidates/shifted-gap133-shore.fm2).
Both native batches use 17,110 advances.

E479 reaches the same held and cap positions,
then the same dry shore and X1073.3125,
one update earlier. E582 establishes
the wider hold on the shifted approach.
The pace does not qualify for a source or
frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E582-four-two-shifted-side-force
python3 -B "$experiment/force.py" | diff -u "$experiment/evidence.json" -
```
