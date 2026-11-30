# E585 · Steer both sides of the direct 4-2 roof-hop corner

R000 is the timing reference. E579 starts its run-off on
7632 and reaches X935.5625 on 7660 at raw −24. E330's
distinct A3 running hop is still airborne at X957/Y33 on
7634. Its roof side clears on 7638, but its leftward
acceleration is slower with facing 2. E338's A1 jump uses
an earlier Left+Right preparation to keep facing 3 and the
walking-class fall force 96. Its X958.0625/Y54 pose on
7644 has raw −2 and 1/16 pixel of westward room before the
side probe changes columns. The earlier studies varied a
fixed brake and three independent samples. Check whether
coasting or steering across the whole measured corner
preserves another sixteenth or a better westward speed.

## Bounds

1. Authenticate the pinned E330 and E338 power-on movies,
   common 7161 source and 7236 room, camera X770 and warp
   control 6. Verify loaded E025 geometry and ordered dry
   movement through each inherited right-pipe support.
2. From E330's actual airborne pose on 7628 and E338's on
   7635, compare all four dry air direction masks on every
   update through the first descent past the Y56 roof-side
   boundary. Preserve the other pad bits. Keep exact X,
   velocity, friction and collision state. Exclude any
   new Y32 roof reland and the separately bounded east
   wall. After clearance keep the inherited Left input
   through first Y128 right-pipe footing or bypass. Bound
   each comparison to 600,000 movement checks and
   100,000 air states in one layer. Keep both archived
   paths as controls and report any incomplete check.
3. Compare each physical landing against its own dated
   control and the stronger E579 and E518 support/return
   positions. Rank by favorable 7710 X from the measured
   raw speed. A genuine local gain of at least one
   sixteenth on that projection earns one changed and
   restored native comparison within 8,100 advances
   and one original-start FCEUX pin through first support.
   A route near the 7710 mouth needs an actual World 8
   entry, earlier playable 8-1 and calibrated axe before
   a frame-rule claim. Preserve both ports, commands and
   opposing directions. Keep bulk output under ignored
   E585.

### Check steering after clearing the roof side

The independent corner windows tie both pinned controls
with fixed Left afterward. From those same measured
clearance branches, compare every effective horizontal
input through the first right-pipe support instead. Grant
up to two raw units of westward acceleration per update
up to the airborne cap. Once facing matches leftward
motion, grant at most one raw unit while the cached speed
stays below 25. This is a bound on fixed-point air
acceleration in the clear shaft. Verify the relevant
head, side and foot tiles and the dry vertical sample
dates. Keep only projected positions improving the
matched control by at least one sixteenth. Allow 1.5
million checks and 150,000 states per layer per origin.
The same one native and power-on replay allowance applies.

## Results

The pinned E330 and E338 traces match 63 ordered updates
from the two branch points through 7663. Independent
steering through first Y56 clearance takes **82,201**
movement checks. Continuing with Left still gives both
original supports at the same X and raw speed.

| Origin | First clear sample | First Y128 support | Favorable X on 7710 |
| --- | --- | --- | ---: |
| E330 running A3 | 7640, X957.9375/Y57 at raw −2 | 7658, X947.5 at raw −16 | 825.75 |
| E338 walking A1 | 7645, X957.8125/Y58 at raw −4 | 7662, X939.5625 at raw −24 | 823.0625 |

The verified terrain has no head or side obstruction
between Y56 and the first Y128 pipe-height sample in
the retained part of the shaft. The dry vertical walk
allows only frame 7658 for the E330 footprint and 7662
for E338. The independent later-steering check admits
33 and four clearance states, respectively. It finishes
in **1,124** moves. Neither root reaches a support that
improves its own favorable 7710 X by a sixteenth.

The two direct hops remain east of E579's favorable
X814.0625 and E518's X813.75. No new candidate qualifies
for an original-start replay or an earlier warp check.
The best verified World 8 latch remains 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E585-four-two-direct-hop-corner-steering
python3 -B "$experiment/corner_steer.py" --play | diff -u "$experiment/evidence.json" -
```
