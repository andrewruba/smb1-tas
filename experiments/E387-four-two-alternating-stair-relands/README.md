# E387 · Bound renewed Y64 and Y48 stair footholds in 4-2

The verified route enters the World 8 pipe on frame 7711 and reaches
playable 8-1 on 7933. A real latch by 7710 can reach playable 8-1 on
7912. The first geometric gate for this lower route is an inner left
side sample at X766 or farther east at Y48 or deeper, before any
ordinary east-roof transit.

The retained E072 controller run lands on Y64 at X741.875 on 7545.
E385 grants a first Y64 launch from as far east as X743.375 and
finds at most X760.3125 on Y48. E376 gives that Y48 grant a
stationary same-height continuation for its 96 tested profiles.
E385 ends on the first normal support. A fresh hop might reach Y64
again after missing Y48, with eastward motion that never had to
reverse off the roof. Compare that lower reland and test repeated
or alternating Y64 and Y48 supports against the X766 gate.

## Bounded comparison

1. Reuse the E025 stair geometry, E381 vertical movement and foot
   ordering, E385's checked E072 root and E376's Y48 comparison.
   Check the 99 distinct dry held-A profiles from each of Y48 and
   Y64, plus the E381 ground-departure force and fraction table
   from Y48. Establish the descending Y48–52 normal-foot sample
   and count the Y53–63 deep-foot updates before first ordinary
   Y64 contact. Bound the first deep inward step using raw 40
   for fresh hops, the west-departure acceleration limit for the
   ground cases, and the stock speed reset and one-pixel response
   thereafter. Apply the first Y64 side check, including its left
   probe if the position bound admits it. Report both Y64 origin
   groups and the ground departure separately. Allow at most 100
   updates per profile, 30,000 vertical updates and 25,000 scalar
   approach calculations.
2. If the Y64 grant extends E385's root or the known same-height
   check leaves distinct arcs, compare both supported heights using
   E385's backward necessary position filter and forward raw and
   direction transitions. Start from the upper bounds verified in
   the preceding check and X760.3125 on Y48. Grant every viable
   supported position west of each bound and every compatible dry
   launch class. Include the three walking holds beyond E376's
   tested range. Check that ordinary grounded steering and waiting
   cannot cross the right-side stop before the next launch. An
   ordinary landing ends each arc after its side sample. Record
   any solid head contact separately. Select X766 inner probes,
   head hits and Y48 or Y64 supports that exceed their respective
   bounds when screening backward. Relax raw steps and support
   corrections for the backward filter only. Add the largest
   newly admitted same-height or alternate support to the next
   pass. Allow three passes, 24,000 profile updates, nine million
   forward and backward operations combined, and at most 120,000
   represented states per layer. Report a capped pass as partial.
3. Routes through Y32 roof support, a renewed launch from Y80
   or deeper, or a prior ordinary east-roof transit end this
   comparison. An unhandled solid head contact remains an explicit
   boundary and receives its own receipt if found. A mathematical
   grant that reaches X766 needs a stock controller witness. First
   reproduce the unchanged pinned source. Then allow up to 384
   changed controller schedules and 40,000 native advances. Keep
   both opposing inputs available along with controller 2 and FM2
   commands. A candidate must enter the live chamber, trigger warp
   control, and latch World 8 by 7710. Require pinned original-start
   FCEUX timing through playable 8-1 and the calibrated displayed
   axe for a gain. Keep bulk evidence in `local/experiments/E387/`.

## Lower reland result

Any branch that falls past the Y48–52 support samples on the west
must still be at X739.9375 or less. Fresh hops from either height
have at most three deep-foot checks on Y53–63. A grounded Y48
departure can get four, but it starts westward and gains at most
two raw speed units per update. The first inward deep-foot touch
clears speed and ejects one pixel west. Each later deep-foot
update can add at most one pixel, even granting an immediate change
of the remembered movement direction. At the first Y64 side check,
the position is still west of X750, so a left-side correction is
unavailable. The right side cannot advance X.

| Origin | Profiles | Most deep touches | Farthest granted Y64 support |
| --- | ---: | ---: | ---: |
| Fresh Y48 hop | 99 | 3 | X743.4375 |
| Fresh Y64 hop | 99 | 3 | X743.4375 |
| Y48 ground departure | 768 | 4 | X742.6875 |

The conservative Y64 grant extends E385's first descent envelope
by 1/16 pixel. The scalar stage checked 24,322 vertical updates,
8,007 contact calculations and 489 support samples to rule out
relocating to a separate western foothold at the same height.

## Alternating closure result

The first closure pass is stationary at X743.4375 on Y64 and
X760.3125 on Y48. It completes all 99 fresh profiles from each
height, including the three longer walking holds absent from E376.
The forward relaxation excludes neither remembered direction when
raw speed is zero. The backward screen grants any raw speed up to
40 and any compatible correction, then the forward pass uses the
stock deep-foot and side correction signs.

The pass completed 2,216,879 forward operations, 1,174,662
backward checks and 8,520 forward profile updates. Peak width was
100,955 states. No arc cleared either support bound or reached a
solid head contact or the live X766 inner side. Grounded waiting and
horizontal re-positioning on either stair stay within their launch
grants. The closure ends at ordinary roof landings, lower supports,
and the ordinary east roof release. No changed controller movie
qualified, so the verified World 8 latch remains 7711.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E387-four-two-alternating-stair-relands/alternate.py \
  | diff -u experiments/E387-four-two-alternating-stair-relands/evidence.json -
```
