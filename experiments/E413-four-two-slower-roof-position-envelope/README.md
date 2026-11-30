# E413 · Check the slower first roof supports in 4-2

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch on 7710 can catch playable 8-1 on 7912.
E407 and E412 complete the frame-7546 support comparisons at
raw speed 40 for the zero and 248 fall signatures. E411 verifies
121 slower preparations from one last-air brake at full pace
through 7545. Earlier airborne braking can trade more position
for lower speed and new joint steering states. Check the entire
remaining dry position and raw-speed range for both signatures.

## Joint position and speed bound

The E400 cap line starts at X62.0625 on 7268 and reaches
X757.0625 on 7546 at +40 raw units per update. One raw position
unit equals one sixteenth of a pixel. E025's loaded roof and
E371's right-foot probe put the first Y32 support at X756.
That leaves 17 cumulative position units of loss from the cap
line. Work from this approach in the intended warp room, with
ordinary stair feet contacts and dry last flight. Exclude side
impediments, actors, and other interactions that reset motion.

On the late dry airborne updates, `X_Physics` at `$B51C`,
`LRAir` at `$B3AC` and `ImposeFriction` at `$B5CC` give a
228-unit friction step, doubled at most to 456. Speed can lose
at most two raw units per update in the high-speed air branch.
Authenticate that branch across at least the final four motion
updates in the [E411](../E411-four-two-slower-first-roof-support/evidence.json)
and [E412](../E412-four-two-earliest-248-position-envelope/evidence.json)
controls. The zero-signature final jump uses airborne movement
from 7536. The 248-signature final jump uses it from 7534.
A pre-landing speed of raw 24 or less spends at least 16 of the
17 position units on that update. The maximum acceleration on
the next update is two units, which spends at least 14 more.
Use this check to rule out an earlier entry into the low-speed
air branch within the cap-line budget.

If the landing finishes `d = 40 − raw` units below cap, the
last updates spend at least `d`, `max(0, d − 2)`,
`max(0, d − 4)` and `max(0, d − 6)` units going backward.
Already `d = 8` spends at least 20 units. For `d` from 1 to 7,
the required loss is `floor((d + 1)² / 4)`. Grant every
sixteenth from X756 through the resulting joint position cap.

| Landing raw speed | Minimum cumulative loss | Largest X on 7546 | X positions |
| ---: | ---: | ---: | ---: |
| 39 | 1 | 757.0 | 17 |
| 38 | 2 | 756.9375 | 16 |
| 37 | 4 | 756.8125 | 14 |
| 36 | 6 | 756.6875 | 12 |
| 35 | 9 | 756.5 | 9 |
| 34 | 12 | 756.3125 | 6 |
| 33 | 16 | 756.0625 | 2 |

Check the dry movement fields against the pinned last flights.
Carry cached speed equal to raw, rightward movement, the running
flag and timer zero. The attached final flights are long enough
for an ordinary ten-update running timer to expire. The force
remains four-aligned under the stock movement operations.
Check whether the simultaneous horizontal input can carry a
third facing to this root. On ordinary ground from rightward
movement, setting facing 3 selects the raw-24 cap. Its speed
loss and the next update exceed the same cumulative budget.
Retain both simultaneous direction pairs after landing.

## Bounded comparison

1. Authenticate the E411 original-start movie and trace receipts
   and its 121 supported slower states. Authenticate the E412
   east- and west-facing controls, the shared E025 roof and its
   E400 cap-line anchor. Check the retained 56 and 136 vertical
   fractions against the E342 zero and 248 collision signatures.
   Reproduce the E411 isolated result with at most 8 million
   represented advances and use the retained E412 full-speed
   result as the other control.
2. Enumerate the 76 slower X/raw pairs, both facings and 64
   force residues for each signature. The zero-signature arm
   has 121 controller-backed states and 9,607 grants. The
   248-signature arm has 9,728 grants. Classify each grant as
   a position, speed and force allowance pending actual earlier
   inputs. Reproduce the 56 E364 zero-signature releases on
   7630 and the 416 and 528 E345 248-signature releases on
   7630 and 7631, under the 18-million-update fall cap per
   cohort. Use E397's exact ground movement bitsets and E412's
   necessary X/raw-speed filter through the first ordinary fall.
   Allow 20 million forward moves for the zero-signature arm
   and 65 million for 248, up to 250,000 states per layer and
   120 seconds per arm. Keep the admitted counts and completion
   status separate. Record the last completed date and reason
   for any cap.
3. If a match occurs, recover at least one joint 7546 X, speed,
   face and force, and the exact steering and fall path. Allow
   up to 8 million represented predecessor checks and 45 seconds
   per matching arm. Report each surviving grant as a target
   for earlier-input reachability. Mark incomplete predecessor
   coverage separately. Later validation would need the actual
   root, World 8 warp control 6 and camera X770 before departure,
   the 7710 pipe, playable 8-1 and the original-start calibrated
   displayed axe. This arithmetic comparison uses existing
   local traces. Store bulk data under `local/experiments/E413/`.

The bound covers the ordinary frame-7546 Y32 feet landing with
the stock dry last flight and both normal fall signatures.
Faster preceding X, renewed roof jumps and motion resets from
side or actor contacts remain separate.

## Verified controls and comparison result

The three E411 traces verify 11 dry flight updates each. The
two E412 traces verify 13 each. The two fall signatures and
the shared X756 roof cutoff match the earlier measurements.
The effective grounded Left+Right check returns raw speed 24
even with B and a live timer. That row and its successor spend
at least 30 units, above the 17-unit allowance. The E411 control
reproduces all 5,923,822 ground moves and its zero matches.

| Fall signature | Admitted controller-backed states | Admitted grants | Ground moves | Peak states | Completed through | Exact release matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Zero | 121 | 1,927 | 5,970,151 | 17,972 | 7630 | 0 |
| 248 | 0 | 9,472 | 39,001,002 | 137,571 | 7631 | 0 |

Both passes complete below their movement, width and time caps.
The zero-signature arm reaches none of its 56 earlier releases.
The 248-signature arm reaches none of its 944 earlier releases.
No slower setup qualifies for earlier controller recovery. The
verified World 8 pipe remains on 7711 and playable 8-1 on 7933.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E413-four-two-slower-roof-position-envelope/slower.py \
  | diff -u experiments/E413-four-two-slower-roof-position-envelope/evidence.json -
```
