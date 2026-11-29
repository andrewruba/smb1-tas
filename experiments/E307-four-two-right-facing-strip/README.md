# E307 · Compare right-facing holds at the second 4-2 brick strip

E122 enters the correct World 4-2 source pipe on 7161 and the World 8
pipe on 7711. A correct source entry on 7160 could move the World 8
pipe entry to 7710 and playable 8-1 from 7933 to 7912. At the X864 brick
strip, the ordinary bridge approach needs at least X911.625 and 132
integer camera pixels on 6982.

## Starting states

Use E130's pinned [fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
through 6921 at X810.5625/Y176 with raw speed 40. The E130 native
`edge-6924-001` archive contains 48 histories at camera X745 on 6940
with Y118, vertical speed zero, raw horizontal speed zero, side timer
16, and rightward facing and moving direction. They give 44 distinct
full-RAM states. Four reach X856.9375 with force 48, 136, 192, or 248.
Use eligible states from this archive only and preserve their exact
controller prefixes, commands and controller 2. Check the archive report
and trace hashes and each selected input movie against the report.

The reference right-facing prefix is `run-h11-coast6-brake6.fm2`.
Its force is 248, cached speed is 40, its vertical position fraction
is 88 and its collision mask is 254. From the pinned E130 floor pose,
run Right+B with A on 6924–6934. Omit Right on 6926–6931 and use
Left+B+A on 6930. Resume Right+B after the A hold. It reaches the same
X856.9375 and camera X745 as the fastest left-facing E130 contact.

The subsequent invalid foot contacts can move Mario one pixel inward
and renew the camera hold. Right-facing changes when friction doubles
as his moving direction changes during the corrections and restart.
E130 recovered only its selected left-facing prefixes. E224 starts
with the 64 left-facing E215 movement states, and E214 and E217 start
their joint recoveries after the final side contact. The right-facing
case can therefore compare the initial turn and the restart together.

## Bounded comparison

Use E224's measured terrain and fixed vertical descent. Compare the
eight effective Left, Right and B combinations independently from
6941 through the airborne contact and fall. Check feet before sides.
Check actual Y176 ground on 6959 in matching controls. From 6960,
compare the effective E224 ground combinations and at most one fresh
jump in the hold. The furthest possible side contact in this vertical
phase is on 6948. The latest held update is on 6963.

Validate the unchanged pinned E130 left-facing control and the
right-facing archive observations through their recorded horizon of
6951 while the camera is held. The recurrence must agree on X, movement
and friction state, camera and side timer before the screen can score a
new input. Keep distinct X values during contact and deduplicate only
identical modeled states at the same update, with jump history retained.
The ceiling is 48 recorded starts, 160,000 states per layer and two
million modeled advances through 6963. The archive contains a fixed
number of roots. Keep full output under ignored `local/experiments/E307/`.

Score integer player X minus camera X on the last update with side
timer 1. At camera X745, a 132-pixel hold needs X877 or more. Also
compute the generous two-raw-units-per-update running projection to
6982. Pin a joint qualifier or a distinctive improvement in the held
position or final contact before drawing a movement conclusion. Limit
verification to one unchanged right-facing comparison and one selected
original-start FCEUX replay through 6982, using Right+B after the
selected hold. An earlier source pipe still requires a separate actual
bridge, correct 47/0 latch and downstream timing comparison.

```sh
python3 -B experiments/E307-four-two-right-facing-strip/strip.py check
python3 -B experiments/E307-four-two-right-facing-strip/strip.py screen
```

## Result

The recurrence matches all 528 native updates across the 48 eligible
histories and 23 held updates in the pinned left-facing replay. All 44
distinct RAM roots remain distinct in the movement model. The screen
completes 427,761 modeled advances, including 961 updates from applying
E224's best fixed recovery to these roots. From 6948 onward, when the
last possible brick contact has passed, an optimistic running bound
discards only branches that cannot tie the best held position or reach
the camera target.

The best right-facing hold is X872.25 at camera X745 on 6963 with raw
speed 15. Its 127 integer pixels trail the required separation by five.
Its optimistic bridge projection reaches X910.75 on 6982, 7/8 pixel
short of the forward target. The left-facing E224 control reaches
X876.75 on the same last held update, 4.5 pixels farther east. No
right-facing branch qualifies for a new replay or source timing test.

[Compact evidence](evidence.json) includes the best modeled input masks.

```sh
python3 -B experiments/E307-four-two-right-facing-strip/strip.py screen \
  | diff -u experiments/E307-four-two-right-facing-strip/evidence.json -
```
