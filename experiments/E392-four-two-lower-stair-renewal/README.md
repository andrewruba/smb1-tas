# E392 · Check repeated lower stair renewals in 4-2

The verified World 8 pipe latch is 7711, with playable 8-1 on
7933. A comparable latch by 7710 can catch playable 8-1 on 7912.
For this route the first target is a live inner left-side sample
at X766 or farther east at Y48 or deeper, before ordinary east
roof transit.

E377 grants exposed launches through X733.9375 on Y80, X717.9375
on Y96 and X701.9375 on Y112. E391 follows the first normal Y48
or Y64 foothold and closes repeated jumps from X761.3125 on Y48
and X749.5625 on Y64. It ends at a new Y80 or deeper support.
Check whether same-height or alternating returns to Y80, Y96 or
Y112 expand the lower grants enough to change that result.

## Bounded comparison

1. Verify the pinned PRG0 identity, E025 loaded stair tiles and
   E377 and E391 retained control receipts. Keep the E025/E310
   Y96 controls and E072 native Y80 foothold separate from the
   west-to-east mathematical grants. Check the local foot and
   side geometry at all five heights. The lower inner sides
   start at X734, X718 and X702 respectively. A launch already
   east of E377's bounds, a starting or renewed support on Y128
   or deeper, or an ordinary Y32 roof landing is outside this
   comparison.
2. Reuse E387 and E391's dry profiles, horizontal phase bitsets
   and reverse necessary lanes. Grant all five existing exposed
   launch bands with compatible dry caches. Admit positive raw
   in the unblocked band and raw zero with either remembered
   direction after a stop. From each height check all 99 dry
   fresh held-A profiles to their first ordinary support after
   its side sample. First seek additional post-side X on Y80,
   Y96 or Y112, and retain any direct X766 probe or solid head
   contact. Check the two-raw-unit strips west of the lower inner
   sides even where they are within E377's grants. A support in
   one of those strips could change the next grounded side check.
   Apply the original movement cap, foot precedence, ejection
   sign and raw reset in the forward pass. Charge at most 100
   ages per profile, 25,000 forward updates and 15 million
   phase and position operations to this first pass. Limit
   represented layer width to 120,000. End at Y207, the ordinary
   east roof release or a solid head hit and report unfinished
   profiles explicitly.
3. Check ordinary grounded steering between jumps. Compare a
   capped approach from the open part of each stair to a resumed
   step from its right-side blocked band. Use the retained
   collision bits, phase and sign if a reported support reaches
   one of the two-raw-unit strips. Separately check westward
   no-jump departures using E387’s retained force and fraction
   profiles. Translate their support bounds only where E025
   verifies the same geometry, and include later skipped support
   bands before Y128. Allow 30,000 vertical updates and 25,000
   scalar checks for these bounds. An unverified grounded tail
   or head hit remains an explicit opening.
4. If a lower support expands the envelope and its grounded
   bound holds, add it to the five-height closure and recheck
   against X766 and the E391 upper support targets. Allow two
   additional passes, 35,000 forward profile updates and
   18 million additional phase and position operations at the
   same layer cap. A stable pass may reuse E391's upper-target
   receipts only for identical or smaller source bounds. Keep
   any stronger support separate from a genuine controller
   witness. An unfinished pass remains partial.
5. A direct or continued X766 result with enough time for the
   latch earns a bounded stock witness check. Reproduce the
   unchanged source in pinned FCEUX before changed inputs.
   Allow 384 distinct normal controller schedules and 40,000
   native advances. Preserve simultaneous directions, P2 and
   FM2 commands. Require live chamber entry at X784 or farther
   east, warp control 6 and actual World 8 pipe latch by 7710.
   Verify playable 8-1 and the calibrated displayed axe from
   the original start in pinned FCEUX before claiming a gain.
   Keep bulk evidence in `local/experiments/E392/`.

## First relands and closure

All 495 fresh profiles finish. No first lower reland enters
either of the two raw-position units immediately west of its
next inner side. The renewed support bounds are therefore
tighter than the original exposed launch grants.

| Support | Initial launch grant | Renewed support upper bound | Next inner side |
| --- | ---: | ---: | ---: |
| Y80 | X733.9375 | X733.8125 | X734 |
| Y96 | X717.9375 | X717.8125 | X718 |
| Y112 | X701.9375 | X701.8125 | X702 |

The loaded right side stops positive raw motion through the
first post-reland ground sample. Even adding two raw units
from each renewed bound leaves that sample one raw unit west
of its next inner side. A full-speed approach from the open
part of the step also stops within the renewed bound. E391's
upper bounds of X761.3125 on Y48 and X749.5625 on Y64 cover
all transfers back to those heights from these same or smaller
launch grants. No new closure pass is needed.

The no-jump comparison checks all 768 force and fraction
profiles and their translated intervening support bands. Its
farthest grants on Y64, Y80, Y96 and Y112 are respectively
X742.6875, X726.6875, X710.6875 and X694.6875. The same-height
ground renewals stay within the corresponding bounds. This
stage uses 16,192 vertical updates and 19,420 scalar checks.

The jump screen uses 5,075,764 forward operations and
2,601,072 backward checks in 20,058 forward updates. Peak
width is 115,720 states. It finds no live X766 probe or solid
head hit. The five-height closure is stationary. Renewals on
Y128 or lower remain outside the comparison. No changed
movie qualifies, and the verified World 8 latch stays 7711.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E392-four-two-lower-stair-renewal/renewal.py \
  | diff -u experiments/E392-four-two-lower-stair-renewal/evidence.json -
```
