# E343 · Carry every measured shifted 4-2 roof release through the fall

E122 and E311 enter the World 8 pipe on 7711. An equivalent latch by
7710 can catch the earlier interval and move playable 8-1 to 7912.
Use actual playable 8-1 and the calibrated displayed axe for timing.

E342's relaxed motion envelope still admits several exact E278
shifted-X releases. Its selected exact follow-up covers only 128
departures, all on 7632. Compare their earlier dates as well, keeping
all exact states through the fall. The verified `X_Physics`,
`DoFootCheck` and `DoPlayerSideCheck` branches establish the dry air
speed limit and the actual order of the corrective contacts.

## Starting states and bounds

Reproduce E342's 3,486 eligible exact releases from the ten archived
E278 preparations at 7620. Use the original E278 movie for each
input history. Verify E342's loaded roof, shaft and pipe map, the
frozen camera and the stored Y fraction 248. Retain one way to
arrive at each exact motion state and depth per release date.

Use the verified E145 falling step and E266's optimistic westward
movement bound. Enumerate all independent Left/Right masks at each
air update through the first Y128 incident, including below Y56.
The verified ordinary dry air path does not use B for horizontal
friction, and A stays released. Preserve both simultaneous directions.
Roof relands, new jumps, unobserved initial positions and other vertical
gravity classes are outside the comparison. Use E342's independently
bounded east-wall route. Preserve all masks and movie commands when
exporting. Stop at 24 million exact movement advances total and
250,000 states per layer. Prioritize 7630, 7631, 7629, 7628, 7627 and
7632, and report unfinished cohorts explicitly.

A support at or west of the X812.9375 room mouth under the optimistic
return earns up to four native controller replays from distinct
qualifying supports, keeping Left+B through the return, repeating
with Left alone, and pulsing Down on 7710. Retain inherited low
bridge-jump timing or use the matching E122 jump. Pinned original-start
FCEUX checks correct destination and playable split, and any actual
earlier split earns a calibrated full-run replay. No modeled projection
is scored as a split. Keep trial dumps under ignored
`local/experiments/E343/`.

## Result

The search reproduces all **3,486** exact E342 releases from the ten
measured preparations. The fall checks finish all six cohorts in
**2,292,668** exact advances. The widest layer has 25,866 states.
All 3,486 releases pass the initial braking bound. None produces a
right-pipe support that survives the westward position screen for
7710. No candidate earns a gameplay or timing replay.

This covers the measured shifted preparations with Y fraction 248
and no new jump or roof reland. The search preserves exact horizontal
and collision state under all four direction masks below the corner.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E343-four-two-all-shifted-roof-falls/fall.py \
  | diff -u experiments/E343-four-two-all-shifted-roof-falls/evidence.json -
```
