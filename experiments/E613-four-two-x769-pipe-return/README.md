# E613 · Check the pipe return from the X769 camera lock

Use R000 for timing and E518 for the best verified 7711
World 8 entry. E610 reaches the right pipe at X935.75
on 7660, with raw and cached speed −24 and 24, facing
3, horizontal force 0, running speed 39, timer 0 and
vertical carry 64. E579 is 3/16 pixel farther west
with force 8, running speed 40 and vertical carry 184.
E574 lands farther east with force 16 and also carries
184. E610's inherited two-hop return enters on 7712.

The stock fresh-jump branch clears its vertical
accumulators and picks a profile from cached speed.
`DoFootCheck` samples the left and right metatiles
on the landing update before resetting movement
state. A legal Down still needs X812.9375 or farther
west at Y128. Determine whether the actual X769
support fields can improve the horizontal ceiling
or put Mario on the final mouth one update earlier.

## Bounds

1. Authenticate the original-start E610, E579 and
   E574 support and final-return traces, including
   the unchanged 7161 source and actual landing,
   running timer, running flag, facing, cached speed,
   carry and effective A bit. Verify the X769 pipe and
   roof tiles agree with the E025 geometry used for
   ordered movement. Match both jumps through the
   original 7712 World 8 latch.
2. From E610's exact 7660 support, give every distinct
   ground, airborne and fresh-jump horizontal effect
   through 7670 regardless of actual support. Check
   opening probes and apply E486's favorable tail,
   with and without one or more position corrections
   after 7670, through 7710 and 7711. Run the same
   exact early bracket for E579 and E574 at their
   own measured supports. Allow two million effects
   and 100,000 horizontal states per root and date.
3. From the fixed X769 right-pipe support, compare
   ordinary first-hop launch and steering through
   7672 and at most one second hop off the middle
   pipe, including one varied direction on its first
   two grounded or airborne updates. Use the E574
   ordinary return schedule thereafter, with Down or
   airborne Down+Left on 7710–7712. Keep distinct
   date and X at first left-pipe footing and at the
   actual mouth separately. Allow 4 million ordered
   moves and 170,000 states. A sixteenth at a live
   capped checkpoint, earlier left-pipe support at
   the control pace, or an earlier actual mouth earns
   at most two native comparisons and one selected
   original-start replay through playable 8-1.
4. If the exact X769 landing remains too far east, test
   one adjacent departure outside E610's four cohorts.
   From its actual 7609 roof pose, vary all effective
   non-A ground moves through first dry departure on
   7628. Use all horizontal air directions to the
   first Y128 support on 7656. Exclude a roof reland
   and east-wall turn. Keep raw −24 at X948.6875 or
   farther west, E538's measured camera-X770 cutoff.
   Allow 350 million represented ground moves, two
   million ground states, 12 million ordered air
   moves and 350,000 air states. An earlier support
   only earns a replay if its 7710 or 7711 projection
   beats the corresponding E610 bound.

Keep native replays within 10,000 advances and preserve
both ports, commands and simultaneous directions. Check
actual World 8 and playable 8-1 through 7940. A 7710
latch needs 7912 playable 8-1 and the calibrated displayed
axe. Keep bulk output ignored under E613.

## Results

The original-start controls match all 52 ordered
movements from each right-pipe footing through the
World 8 latch. The three roots have the same raw
speed, cache, facing and running timer. Their force,
running-speed byte, and vertical carry differ. The
relevant loaded roof and pipe tiles also agree at both
camera locks. `X_Physics` takes the same nonzero
`RunningSpeed` branch for 39 and 40. The fresh A
edges clear the previous vertical carry.

| Measured foothold | Free-acceleration X on 7710 | Exact opening, favorable X on 7710 | Exact opening, favorable X on 7711 |
| --- | ---: | ---: | ---: |
| E610, X769 | 814.25 | 815.6875 | 813.1875 |
| E579, X770 | 814.0625 | 815.5 | 813.0 |
| E574, X770 | 814.6875 | 816.125 | 813.625 |

The exact opening comparisons use 1,672,980 movement
effects. They allow the full horizontal effect set
through 7670 before granting two raw speed units per
update to the running cap. E610 reaches the ordinary
ceiling in both checkpoints. An allowed first side
correction after 7670 gives a weaker lower bound of
X816.6875 on 7710 or X814.1875 on 7711. The ordinary
7711 bound is still 4/16 pixel east of the mouth.

The ordered comparison finishes 3,861,898 movements
with a peak of 125,630 states. The [retuned return](candidates/x769-return-retune.fm2)
starts its second hop with B+A on 7685 at the same
raw −40 pace and drops the inherited A on 7690. It
lands on the left pipe on **7705 at X828.1875/Y128**,
five updates before E610. Mario stays grounded and
at the same horizontal pace through the mouth. The
7711 Down comparison reaches X813.25, 5/16 pixel
east of the threshold, and still enters on 7712.
The native batch uses 7,868 advances. Original-start
FCEUX verifies the retuned World 8 entry on **7712**
and playable 8-1 on **7933**, matching all 53 selected
native RAM samples.

The adjacent 7628 dry departure uses 18,527,445
represented ground moves and 4,030,832 ordered air
moves. Its 12 modeled support states tie E538 at X948.6875 on
7656 at raw −24. Favorable continuation reaches only
X817.1875 on 7710 and X814.6875 on 7711. It earns no
new replay. Neither the earlier left-pipe footing nor
the earlier right-pipe support advances the frame rule.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
experiment=experiments/E613-four-two-x769-pipe-return
python3 -B "$experiment/return_x769.py" --play | diff -u "$experiment/evidence.json" -
```
