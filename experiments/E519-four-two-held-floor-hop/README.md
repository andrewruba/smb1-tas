# E519 · Carry the held second-strip sixteenth to the lift

R000 is the timing reference. E516's pinned X862.25 on 6953
is a sixteenth east of E512 while camera X739 is held. It loses
the fraction at cap in the ordinary floor continuations. E492
tested floor hops from the slower gap-122 state on 6954–6961,
but those histories missed the tested lift launches. E480 uses
a fresh A during a different camera release to keep the doubled
horizontal force. Check the actual earlier held-floor updates
6950–6953 and the two newly measured gap-123 force phases.

## Bounds

1. Match the E512 and E516 original-start traces from their shared
   first Y176 support on 6949 at X856.9375, raw 17, left facing and
   camera X739. Their stored forces are 96 and 100 respectively.
   Review `CheckForJumping`, `X_Physics` and `ImposeFriction`
   for the speed class and preserved facing on a fresh jump.
2. From each original prefix compare fresh A1, A2 and A4 on
   6950–6960. Before takeoff inherit that prefix's measured
   inputs, or change the previous update to Left+B,
   Left+Right+B or B alone. Apply Right+B through the first
   observed return to Y176 or to 6982. Keep both controller
   ports and movie commands. Allow up to 264 native histories
   and 25,000 advances. Compare all real held gaps and
   same-frame X against the E512 cap line. Keep rankings
   for camera gap, X and live grounded phase separately.
3. Up to four distinct cap or pace-eligible earlier shelf or
   ground returns earn an actual A15/A17 on the next fresh
   grounded update or one or two later, followed by the
   tested vine continuation if the lift clears. Allow 24 new
   histories and 10,000 advances through 7059. Use E512's
   verified lift and shore as the comparison. Pin a new
   retained pace or gap from power-on. A source qualifier
   needs 47/0 by 7160, World 8 by 7710, playable 8-1 by 7912
   and calibrated displayed axe. Keep raw traces under ignored
   `local/experiments/E519/`.

### Carry an airborne lead onto the lift directly

The short-jump comparison reaches X901.5625 on 6971 at
raw 40, 2.5 pixels ahead of E512, while already descending.
There is no dry support to launch again before the lift.
Use the eight strongest distinct horizontal takeoff
prefixes from the first comparison that preserve gap 123
and a positive cap lead. Keep their measured preparation
and hold A for 5–32 updates on the same launch. Follow with
Right+B through the lift's first support and the dry shore.
Try the existing A18 vine input on 6998 only where the
long jump has reached stable lift support by 6997.
Allow 224 histories and 46,000 advances through 7059.
Check whether the leading real lift contact carries the
cohort's lead to raw 40 at the dry shore. Pin at most one
materially useful original-start route.

## Results

The shorter-jump comparison gives 225 changed histories and
21,455 native advances. Both prefixes reach the full running
speed ahead of E512, but they are still descending when the
last footing for the lift jump passes below them. None of
the measured ground returns meets the pace or camera gate.

The [pinned short jump](candidates/early-airborne-speed.fm2)
uses Left+B on 6955 and fresh A4 on 6956. It reaches
**X901.5625/Y155 at raw 40 on 6971**, 2.5 pixels east of
E512 with the same 123-pixel gap. It still has that
horizontal lead at X929.0625 on 6982, by which time it
has fallen to Y199. FCEUX matches all 34 native samples.

All 224 longer arcs incur a brick head bump before 6971.
The leading A32 tape hits the X880/Y144 brick on 6963 at
X881.5625/Y140 and raw 39. The saved vertical speed changes
from -4 to zero and the tile changes from 0xc1 to 0x23.
Releasing A later cannot keep this trajectory high enough
to clear the gap. These trials use 38,978 native advances
and produce neither lift support nor a capped dry shore.
The gain is confined to the pre-lift approach.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E519-four-two-held-floor-hop
python3 -B "$experiment/hop.py" | diff -u "$experiment/evidence.json" -
```
