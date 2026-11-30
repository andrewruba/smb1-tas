# E549 · Start the running jump earlier on the gap-132 route

R000 is the displayed-axe reference. E436 reaches
X812.4375/raw 25 on the last held camera update, 6947.
E466 starts its first running jump on 6951 and reaches
X894.4375 on 6982 with camera gap 132. E468 carries
that gap to the source at full speed. It is 137/16
pixels short on 7160 before braking. E466 allows
independent ground preparation with the 6951 launch
fixed. E479 tests earlier launches on the different
6948 gap-133 release. Try to preserve cache 25 and
prepare the backward facing earlier on the 132 branch.

## Bounds

1. Authenticate the E436 and E466 original-start
   observations. Check `X_Physics`, `CheckForJumping`,
   `OnGroundStateSub` and `ScrollHandler`. Match the
   observed gap, speed and first dry launch. Use the
   three actual E436 coasting phases with the earlier
   running jump from their measured 6944 floor states.
2. From each floor, compare every ordinary nonnegative
   ground effect through the last held frame on 6947.
   Require at least gap 132 there and the actual Y112
   first strip. Compare fresh running-class A on
   6948–6951 with every effective horizontal launch
   mask. Use Right+B after launch through 6964.
   Rank separately by date and running jump class.
   Allow three million horizontal moves and 100,000
   exact preparation states per layer. Score the
   position fraction apart from geometry.
3. From at most six useful distinct preparations try
   A1/A3 on the selected date and one of the three
   real shore-edge taps on 6986–6988. Keep the actual
   retained gap, dry platform or shore footing and
   cap pace on 6982 and 7054. Allow 36 native movies
   and 50,000 total advances. Replay one earlier
   useful position or distinct support from power-on
   in FCEUX. A timing contender needs the actual 47/0
   source by 7160, World 8 by 7710, playable 8-1 by
   7912 and a faster calibrated axe. Preserve both
   ports, commands and simultaneous directions.
   Keep bulk traces under ignored `local/experiments/E549/`.

## Results

The three measured floors match all 60 control movement
updates. Their horizontal comparison takes **103,627**
moves. The strongest earlier route keeps cache 25
after Left+B on 6949. Right+A on 6950 uses the running
jump and returns to raw 40 with **5/16 pixel**
more X than the matched 6951 takeoff on 6964.

Across 36 native movies and 25,452 advances, 20 finish
on dry ground with raw 40 and at least gap 132. The
[retained replay](candidates/earlier-wide-running.fm2)
uses one A update on 6950 and the inherited shore
edge tap on 6987. Pinned FCEUX matches all 111 native
observations. It reaches X894.75 on 6982 and lands on
the shore on 7023 at **X997.25/Y176**. It keeps the
5/16-pixel lead to X1074.75 on 7054 with gap 132.

This gains a fraction through actual shore geometry.
Its dry capped projection on 7160 is X1339.75, still
**8.25 pixels** short of the mouth before braking.
No earlier source timing qualifies.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E549-four-two-gap132-earlier-running-hop
python3 -B "$experiment/hop.py" | diff -u "$experiment/evidence.json" -
```
