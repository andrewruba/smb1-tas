# E414 · Check later full-speed first roof supports in 4-2

Parent record R000. The best verified 4-2 continuation enters the
intended World 8 pipe on 7711. It starts playable 8-1 on 7933.
A correct 7710 entry can catch playable 8-1 on 7912.

E407 and E412 compare the full-speed position range at the first
Y32 support date, 7546. E397 adds later observed states. E364 and
E362 also vary force at the cap position of specific east-facing
arrivals on 7558 and 7560. A later first ascent has more room to
lose position before landing. In the air it can also change facing
while carrying positive raw speed. A joint X, facing and force on
a later support can therefore lie outside both the earliest
envelope and the later archived samples.

## Starting state and bounds

Allow a first ordinary feet landing on Y32 from frames 7547
through 7569, the early staircase window through the two verified
relands in E405 and E406. Use the E025 roof, with west support at
X756, and E400's pinned cap line, X757.0625 on 7546 plus 2.5 per
update. Grant every sixteenth-pixel position in that interval up
to the cap line for that date. The cap starts at E400's verified
arrival into the intended warp room. Earlier room arrival or any
movement reset that exceeds the ordinary cap is outside the bound.

At each position grant raw and cached horizontal speed 40,
rightward movement, east or west facing, the running flag with
timer zero, and all 64 four-aligned horizontal force residues.
Use the verified zero and 248 fall signatures of E407 and E412.
Treat the modeled roots as allowances conditional on first ascent.
The authenticated E364 pinned support on 7558 and E132 phase
cohort on 7560 supply observed ground-state controls. A successful
comparison still requires an actual first ascent with the matched
state. Lower-speed arrivals on these dates, renewed roof jumps,
actors and collision resets are outside the comparison.

Reproduce the E364 and E345 fall gates for the correct earlier
World 8 entry. Join the roots by date using E397's release masks
and necessary position and raw-speed constraints. Propagate the
exact stock ground transitions to the first ordinary fall. Keep
both simultaneous direction pairs in the modeled input sets.
Allow 18 million fall checks per gate cohort, 18 million forward
represented advances for zero and 65 million for 248, 250,000
states per layer and 120 seconds per phase. Record seeded and
admitted states, completed dates and any interrupted arm.

If a match survives, retain a dated X, facing and force and its
exact steering and fall path. Limit each predecessor trace to
8 million checks or 45 seconds. The recovery target is a real
earlier-input support with an original-start replay confirming
camera X770 and warp control 6, a 7710 pipe entry, playable 8-1
and the calibrated axe. Keep bulk receipts under
`local/experiments/E414/`.

## Result

The authenticated cap line and roof give 11,454 dated positions
across the 23 starting dates. Both facings and 64 force phases
give 1,466,112 allowed dated states per fall signature. The
position and speed constraints admit eight positions per date for
the zero signature and 25 per date for the 248 signature. The
observed 7558 and 7560 controls agree with the timing, position
and movement states used in the comparison.

| Signature | Admitted origins | Movement advances | Peak states | Last frame | Matching releases |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 23,552 | 7,343,420 | 23,008 | 7630 | 0 of 56 |
| 248 | 73,600 | 41,378,771 | 146,919 | 7631 | 0 of 944 |

Both comparisons finish inside the caps. Changing when a full-speed
first landing occurs within these 23 dates, its X within the cap
line, or its facing and force produces zero qualifying ordinary
releases. This comparison adds no controller movie or timing gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E414-four-two-delayed-first-roof-envelope/landings.py \
  | diff -u experiments/E414-four-two-delayed-first-roof-envelope/evidence.json -
```
