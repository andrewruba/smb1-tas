# E159 · Hop from inside the last 8-2 stair

R000 starts playable 8-3 on 13122 and finishes in 17,868
displayed frames. The usual no-fireworks ending needs the
six-interval timer by 12828 for the earlier 13101 split.
An earlier finish requires original-start validation in
pinned FCEUX 2.8.0. The ordinary lower Bullet Bill would
need to begin rightward flight by 12208, before the ordinary
Mario approach can reach its rightward firing threshold.
This experiment tests a distinct foothold in the last stair.

The pinned E150 inward-foot movie grounds on 12360 at
X3286.3125/Y80, raw speed zero, cache one and collision
mask 254. The left input on a fresh jump can retain a small
negative speed, so the west-side contact does not move
Mario farther west. A one-update A hold predicts the
first descending Y56 sample on 12370. At this depth the
solid foot sample reaches the stair, and `DoFootCheck`
uses the moving direction for the correction. Several eastward
corrections can reach beyond X3288, the head-probe depth.
A short right pulse above the side probe followed by left
braking may also reach X3294 at Y56–79. That would place
the left side probe inside the stair. The measured correction,
retained foothold and later section timing are separate outcomes.

## Fixed hop screen

Use the exact original-start E150 movie through 12360.
Start on 12361 with Left+A and hold A for 1–10 updates,
using neutral horizontal input for the rest of the jump
except for the optional pulses below. For every A duration,
try no pulse or start Right on 12367–12372 for 1, 2, 3,
5 or 8 updates. Follow that pulse with 0, 2 or 4 updates
of Left, then go neutral. Preserve A where it overlaps a
direction and preserve the original commands and controller 2.

The 910 variants and an automatic comparison with restoration
run to 12400, with a ceiling of 48,840 native updates.
Observe the invalid foot responses, positions at X3288 and
X3294, and the actual Y64 and Y48 footholds. Keep exhaustive
data in ignored `local/experiments/E159/`. A useful contact
earns a separate bounded continuation before any split claim.

```sh
python3 experiments/E159-eight-two-inner-stair-hop/hop.py --check
python3 experiments/E159-eight-two-inner-stair-hop/hop.py
```

## Native contacts and exact steering follow-up

The 910 variants produced 49 inward-foot milestones and
no sample at the left-probe threshold X3294 in Y56–79.
The best short hop reached X3292.8125/Y61 on 12377,
then grounded at X3291.8125/Y64 on 12378. The earliest
top was X3286.75/Y48 at raw 4 on 12372, 24 updates before
R000's top. The lower Bill in this parent is at
X3203.5625 on 12372. It is too far west to make the earlier
ending on an ordinary bounce, regardless of the earlier
top. Replays from power-on will check both exact selected
contacts against the native observations.

The first grid changed horizontal input in three blocks.
An all-mask local movement check can determine whether
different steering gets the shallow arcs to X3294 before
landing. Use the same 12360 start, and try all horizontal
masks at every update with A held on the first 1–4
updates only. Stop each path at its first ground or after
12379. The terrain is the observed solid stair from X3296
through 3327 with its surface at Y80. Use the E127 byte
recurrence and validate against the saved native states
and original-start checks. Keep exact deduplicated
movement states, with hard limits of 150,000 states per
frame and 3,000,000 updates per hold length. This is
a calculation from observed game data. Only a new
threshold-reaching input would earn a native continuation.

```sh
python3 experiments/E159-eight-two-inner-stair-hop/steer.py
```

## Bound the deeper lower-Bill alternative

The early top is 24 updates ahead of R000, but this
parent retains a later rightward lower Bill. A different
route beneath the flat floor would have to change the
bounce height or replace the bounce. Check the height
case even granting Mario a valid stomp below the floor.

The small-player box top is Y+20 and the Y184 Bill's
box bottom is Y204. Grant the overlap at Y184 and
every height allowed by that box. Shift the verified
E114 rising envelope by eight pixels and use its exact
horizontal overlap and flight equations. Compare the
resulting latest flight with a tighter first movement
bound. Start from the saved 8-2 control at 10979 and
grant any ground or air movement state on each of the
first 16 updates, using all B and directional masks in
the ground phase. Check the recurrence against the 16
saved stock updates and the loaded flat terrain. After
that grant +2 raw units per update through the first
32 flat updates and then full cap for every update.
There are no new emulator invocations in this bound.

```sh
python3 experiments/E159-eight-two-inner-stair-hop/bill_window.py
```
