# E524 · Clear the last upper tread and test the latest first 4-2 roof

R000 is the displayed-axe reference. E518's force-matched
high-pipe chain uses the actual 7161 source, reaches warp
lock on 7596 and enters World 8 on 7711. The desired latch
is 7710. E162 tests A holds of 1–12 updates from the upper
Y48 tread. E513's long jumps start on Y64 and measure first
roof supports through 7586. E421 grants later Y48 launches
for the ordinary no-jump roof return. A long high-tread
jump can provide a later first roof support unavailable to
the Y64 launch or the shorter high-tread comparisons.

At cap, the last standing launch on 7545 moves to X754.5625.
The small right-side probe first hits solid at X755 while
the body sample is still in the roof row. The next update
moves farther east with the probe above that row. Check
this clearance directly before using its later roof support.

## Bounds

1. Authenticate the E518 repaired full-speed chain and its
   original-start trace. Match the intended source and the
   measured Y48 tread on 7540. Verify the stock head, feet,
   and side checks and the loaded X768/Y64 roof edge.
   Compare fresh Right+B+A on 7541–7545 held for 13–32 updates,
   with Right+B on other changed rows. Allow 100 native
   tapes and 15,000 advances through 7600 with a restored
   control. Preserve both ports, FM2 commands and opposing
   directions. Check the real 7545–7546 probe and first
   capped Y32 roof support.
2. Keep distinct first Y32 supports of 7587 or later at the
   full running cap position. Try a fresh running jump one,
   two or three updates later. Compare every effective
   grounded direction and B before A, then every admitted
   dry jump class/hold from E356's favorable gate for the
   running-speed launch. Use E469's exact ordered descent
   and the actual World 8 X812.9375 mouth deadline. Allow
   eight million relaxed and backward checks, eight
   million exact moves, 150,000 states per layer and 120
   seconds. Report any incomplete cohort and distinguish
   granted positions from exact motion maxima.
3. Original-start FCEUX pins the last useful late root and
   verifies warp control 6. Any projected earlier return
   needs the real World 8 Down and playable 8-1 on 7912,
   then the calibrated displayed axe. Keep bulk output
   under ignored `local/experiments/E524/`.

### Finish the remaining direct drops

The first pass completes 79 cohorts and reaches the eight-million
exact move bound during the descent from a 7598 launch. Preserve
that receipt. Rebuild the same launch states and relaxed geometry,
checking the same completed launch, hold and downward-sample
identifiers. Run only the remaining 7598–7600 cohorts under a new
four-million exact-move allowance and the same width and time
limits. Report any interruption separately.

## Results

All 100 native histories reach their first Y32 roof. The
native grid takes **13,660** advances and matches 6,000 changed
movement updates to the ordered model. It measures **51**
distinct cap-speed first roof phases on 7587–7597. Each
preserves warp control 6 and camera X770 on 7596.

The [last-tread movie](candidates/last-upper-tread.fm2) uses
A32 on 7545. Original-start FCEUX matches all **61** native
RAM samples through 7600. On 7545 the right side samples
integer X767 at Y67, one pixel west of the solid roof. The
next sample at X770/Y62 is above the solid Y64 row. Both
updates retain full speed and clear side bits.

| Frame | X | Y | Support or event |
| ---: | ---: | ---: | --- |
| 7544 | 752.0625 | 48 | Upper tread |
| 7545 | 754.5625 | 43 | Last cap-speed launch |
| 7546 | 757.0625 | 38 | Clear of the roof side |
| 7596 | 882.0625 | 29 | Warp lock while airborne |
| 7597 | 884.5625 | 32 | First roof support |

The two rehop passes finish all **97** eligible launch and
hold cohorts on 7588–7600. The first 79 use the eight-million
move allowance including the interrupted next cohort. The
remaining 18 use 1,820,138 exact updates. The two passes
admit 92,667 downward position and movement pairs, 3,671
of which reach their exact motion maximum. The smaller
positions are favorable grants. None reaches a first support
or bypass consistent with the 7710 mouth. No later pipe or
full-run replay qualifies. The result covers immediate
running jumps or one or two grounded preparation updates
from the measured late first roof contacts.

[Compact evidence](evidence.json) · [Measured roof phases](results.csv)

```sh
set -o pipefail
experiment=experiments/E524-four-two-last-upper-tread-launch
mkdir -p local/experiments/E524
python3 -B "$experiment/upper_tread.py" --pin > local/experiments/E524/initial.json
python3 -B "$experiment/upper_tread.py" --finish --pin > local/experiments/E524/finish.json
python3 -B "$experiment/upper_tread.py" --report | diff -u "$experiment/evidence.json" -
```
