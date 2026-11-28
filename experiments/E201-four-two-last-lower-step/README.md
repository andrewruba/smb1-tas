# E201 · Jump from the last lower stair toward the 4-2 warp chamber

E122 reaches the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch by 7710 can test the earlier 7912 boundary.
The actual playable split and calibrated original-start finish
determine any saving against R000's 17,868 displayed frames.

## Starting state and hypothesis

E113 launches its shallow hop on 7541 from X736.0625/Y64 at
raw speed 24. Four inward corrections reach X760.25/Y47 before
landing on the highest stair. The left-side probe next needs
integer X766 to find the inner edge of the wall. E101 also
jumps on 7542, from a wall stop with cached speed 39. That
uses a higher jump and its deepest contact is X758.125.

Start from E101's pinned [lower-step movie](../E101-four-two-lower-stair-hop/candidates/lower-step.fm2)
through 7539 at X734.5625/Y64/raw 40. Right+B on 7540 reaches
the observed X737.0625. The inherited Right+B on 7541 hits
the next stair. Left+Right+B on 7541 instead caps speed to
24 and projects X738.5625, just west of the right-side probe
threshold at integer X739. This could give a real f7542
shallow launch 2.5 pixels east of the E113 preparation.

`DoFootCheck` and `ImpedePlayerMove` can use leftward movement
on a deep foot sample to correct one pixel east. Initial
full walking speed may first overlap the roof at descending
Y37, but a westward stop at the shallowest X could leave
the foot outside again. An earlier airborne brake can delay
that first overlap one update while preserving enough speed
to enter it farther east. A small directional change after
the stop then tests the inward response. Confirm the actual
grounded launch and collision in replay.

## Bounded controller comparison

Use Right+B on 7540 and Left+Right+B on 7541. Launch on 7542
with A for one update, using either Right+B or B alone with
A. Use Right+B through the descent except for an optional
Left+B pulse on 7544–7548 followed by zero, two, four or six
B-only updates. Compare a continuous Right+B tail with a
Left+B turn on 7554–7557 held one or two updates, then B-only
through 7566. A selected late turn replaces any overlapping
early coast. Preserve movie commands and controller 2.

This bounds the comparison to 378 schedules before identical
movies merge, one restored comparison and at most 17,799
emulated updates through 7566. Observe f7541 ground and
cached speed, the first real f7542 jump, actual side/foot
corrections at Y37–47, deepest X, and Y48 support. X766 is a
geometry milestone. Live X784–838 at Y64–176 is the chamber
test. A chamber-side route qualifies for a separately defined
warp activation and pipe return. Independently replay a useful
new contact in pinned FCEUX from the original start.

```sh
python3 experiments/E201-four-two-last-lower-step/scout.py --check
python3 experiments/E201-four-two-last-lower-step/scout.py
```

## Verified results

All 378 changed movies and the restoration comparison complete.
Every trial obtains the intended X738.5625/Y64 support at raw and
cached speed 24 on 7541 and starts the shallow jump on 7542. The
next stair stops horizontal speed on that first jumping update at
Y60 and refreshes the stop on 7543 at Y56 in every trial. Thirty-seven
reach a normal Y48 landing. None records an inward foot correction
or reaches the inner probe or chamber.

Even with two raw units of braking on the launch, the lowest forward
speed would move X738.5625 to X739.9375 before collision. The right
side probe can already reach the stair there. E113 enters the
equivalent rising Y56 at X738.9375, one sixteenth of a pixel west of
the first integer X that puts the side probe inside the stair.

The [best shallow witness](candidates/later-shallow-launch.fm2)
is at X739.0625/Y60 with zero speed on 7542, then X738.0625/Y56 on
7543. It reaches X751.875/Y47 on 7560, 8.375 pixels west of E113's
deepest Y47 contact. Pinned FCEUX 2.8.0 matches all 28 overlapping
full-RAM snapshots. The [compact evidence](evidence.json) pins the
input histories and traces. No route qualifies for a warp latch or
playable split test.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E201-four-two-last-lower-step/candidates/later-shallow-launch.fm2 \
  --out local/experiments/E201/fceux-later-shallow-launch-001 --start 7539 --end 7566
python3 experiments/E201-four-two-last-lower-step/catalog.py \
  | diff -u experiments/E201-four-two-last-lower-step/evidence.json -
```
