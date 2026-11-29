# E336 · Bound the high east-wall return in the 4-2 warp room

[E122](../E122-four-two-facing-clip-exit/README.md) starts playable
control in the warp room on 7236 and latches the World 8 pipe on
7711. Its playable 8-1 begins on 7933. An otherwise equivalent
pipe latch by 7710 can catch the measured earlier timer tick.
This comparison tests a necessary position bound for a high
approach to the east wall. It uses existing evidence and exact
integer arithmetic with no new controller replay.

## Route and starting state

Use the stock E122 original-start movie and pinned trace. On 7236
Mario is small, X24/Y176 with zero horizontal speed and force.
Use [E146's opening comparison](../E146-four-two-warp-opening-jumps/README.md)
through 7268, including its separate initial left-clamp bound. Its
furthest ordinary entrance position at the cap checkpoint is
X62.0625. After that checkpoint, bound each eastward update at the
raw running cap of 40, or 2.5 pixels. A body correction toward the
east requires nonpositive raw speed and zeroes it, so that correction
cannot add to a capped eastward step. The archived E122 warp lock
has camera X770 and warp control 6 on 7596.

The [E025 loaded map](../E025-next-route-tests/roof/README.md) shows a
solid main roof across X768–959, a shaft across X960–991 and a wall
beginning at X992. Small Mario's right side probe samples X+13 and
his right foot X+12. A late long jump could first reach the wall's
ordinary block-probe range at integer player X979 while above the
side-check gate. The `PlayerBGCollision` and `DoPlayerSideCheck`
branches skip those side probes before screen Y8. The hypothesis is
that entering the probe range high could change the turn or find
support on the wall farther east. E229 and E271 bound falling exits
and their ordinary wall stops. E107, E313 and E330 compare selected
jump paths and phases. This calculation isolates the route whose
first reach of X979 occurs at signed Y≤7, after warp control 6 locks
the camera, before any prior east-wall touch.

## Deterministic comparison

1. Verify the loaded roof, shaft, wall and low pipe geometry against
   E025 and the retained E122 trace. Check the ordinary cap, friction,
   side gating, collision correction, scroll clamp and pipe entry in
   the verified PRG0 source. Confirm the E146 opening endpoint and the
   E122 timing and actor state. The area has no enemy-stream entries.
   Warp activation kills the plants, and the already parsed pipes
   supply no new actor or platform motion during the measured lock.
2. Use X62.0625 on 7268 and the eastward cap to find the first
   possible update that reaches X979. Grant immediate zero horizontal
   speed and X978 at that earliest update, even if the route is too
   high to touch the wall. The first crossing into X979 cannot have
   negative raw speed before collision unless a position correction
   just reset that speed. A correction on the wall cannot move Mario
   west of integer X978. The camera's right clamp is farther east.
3. In the first eight subsequent updates, even granting the running
   cap at once for the purpose of locating nearby terrain, Mario
   cannot be west of X958. Starting at Y≤7 and allowing a generous
   five pixels of dry fall per update, those updates cannot reach
   pipe or floor height. Neither the roof's probes nor the open
   shaft supply an extra westward correction there. For an actual
   retreat, allow two raw units of westward speed gain each update
   up to raw 40. From the eighth update onward this grant is already
   at least a pixel per update, so also allowing any later one-pixel
   west correction cannot improve the bound. Ignore vertical pipe
   alignment and allow the full westward grant through 7710.
4. Compare the exact result in sixteenths of a pixel with X812.9375,
   the easternmost World 8 mouth position. A result at or west of
   the mouth calls for a separately defined controller test. Keep a
   compact receipt with the archived hashes, terrain intervals, frame
   bound and relaxed movement total.

The result applies to a first high approach to the east wall. The
roof's west edge and reversals that stay in the shaft west of the
wall-probe range are separate routes.

## Result

The loaded columns in the pinned warp room agree with the terrain
archive. The room's 0x61 roof is at metatile Y64 across X768–959.
The shaft east of it is clear through Y207. The X992 wall extends
from the top collision rows to the floor, and the nearest pipe top
is Y160. All E122 slots are inactive from warp lock through 7710.

The earliest possible X979 is on **7635**. The preceding cap bound
is X977.0625 on 7634. Grant X978 and raw speed zero on 7635, even
though the high approach does not get the ordinary wall correction
there. In the first eight subsequent updates the generous position
floor is X958 and the Y ceiling is 47. All leftward probes are in
open shaft columns there, apart from east-wall samples that cannot
push Mario west of X978. Grant two raw speed units of acceleration
each update to the cap, then keep every full westward step through
7710. The 75 updates cover at most 163.75 pixels, reaching only
**X814.25**, **1.3125 pixels east** of the mouth limit X812.9375.
No new game replay qualifies from that high wall approach.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E336-four-two-high-wall-return-bound/return_bound.py \
  | diff -u experiments/E336-four-two-high-wall-return-bound/evidence.json -
```
