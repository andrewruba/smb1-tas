# E612 · Preserve the deep source foot after the 4-2 runoff

R000 is the displayed-axe timing reference. E609
gets 2.5 pixels ahead of E606 and reaches the source
side on 7156 at Y138. Its next contact loses another
pixel while it is still falling. The stock foot check
runs before the side check and accepts the first five
vertical subrows of a solid metatile. E609's unlanded
7158 pose has Y147. A short earlier left brake could
delay the first overlap until that lower row, while
keeping more eastward position and enough cached speed
for a fresh jump from Y144.

E584 reaches a body foot from a different much earlier
tall-pipe takeoff. E607 and E611 vary the rehop from an
actual 7145 support. This comparison uses E609's late
gap-117 runoff and first creates a new supported state
from that actual approach. Separately test whether a
leftward response to E609's existing 7156 side stop can
avoid the second ejection. Score both at the 7160 gate.

## Bounds

1. Authenticate original-start E609 and the reference
   E606 route, the stock movement and foot/side order,
   and the loaded source tiles. Record E609's exact
   uncaught fall, first correction and cached speed,
   and its repeated side stop. From the physical 7156
   stop, check the ordinary eight horizontal/B masks
   on 7157 and 7158, with Right+B afterward through
   7160. Allow 64 controller movies and 7,750 native
   advances. Measure any avoided refresh, actual X,
   camera, and remaining control at the deadline.
2. From the actual 7147 early capped runoff, compare a
   single contiguous Left+B brake starting on 7148–7153
   and ending on 7153–7156, then use Right+B. For each,
   independently use B alone on 7157 or the inherited
   Right+B. Allow 48 movies and 8,450 native advances
   through 7160. Compare the actual shallow and lower
   feet, first reset, camera and raw/cache speed. A
   real Y144 foot at camera X1216 or earlier may be
   followed by a fresh A on the next update with
   Right+B, Left+B, Left+Right+B, or A alone, using the
   inherited Right+B afterward. Choose at most two
   distinct useful contacts, and allow eight movies
   and 7,350 advances in this continuation.
3. Check actual mouth support and 47/0 by 7160 and
   compare the physical distance to X1348 against
   the remaining updates, granting cap speed and
   one favorable side correction per update as a
   generous screen for these source-side states.
   Retain one independently improved preparation in
   original-start FCEUX. If a real safe mouth appears,
   replay effective Down through the intended room.
   Check World 8 by 7710, playable 8-1 by 7912 and
   calibrated displayed axe before scoring the rule.

Preserve both controller ports, commands and both
simultaneous direction pairs. Keep full emulator
traces under ignored `local/experiments/E612/`.

## Results

All 64 signed responses to E609's existing side stop
keep 47/0 through 7160. Left alone on 7157 and neutral
on 7158 prevent the next west ejection. Mario keeps
camera X1215 and reaches **X1331 on 7160**, a gain of
**7/16 pixel** over E609. He is falling at Y155 and
still moving slightly west.

Eleven of the 48 earlier brakes give actual Y144
support on 7158. The [retained movie](candidates/late-body-preparation.fm2)
uses Left+B on **7148–7153**, Right+B until the body
foot, and Left+B+A on **7159**. It reaches the lower
foot at X1332.3125 and raw/cache 0/38, with camera X1216
and a fresh 16-update scroll hold. All eight new A
histories launch from the measured support. The
retained leftward A avoids the next west ejection.

| Frame | E609 X/Y | E612 X/Y | E612 raw / camera |
| --- | ---: | ---: | ---: |
| 7156 | 1331.375 / 138 | 1328.6875 / 138 | 35 / 1211 |
| 7157 | 1330.375 / 142 | 1330.9375 / 142 | 36 / 1213 |
| 7158 body foot | 1330.375 / 147 | 1332.3125 / 144 | 0 / 1216 |
| 7159 fresh A | 1330.4375 / 151 | 1332.1875 / 139 | -2 / 1216 |
| 7160 | 1330.5625 / 155 | 1332.125 / 134 | -1 / 1216 |

Original-start FCEUX matches all 14 native samples
on the selected route. It improves deadline
X by **25/16 pixel** and has 47/0 at X1216.
Granting cap speed and one favorable side correction
on each of the two remaining updates from 7158 gives
a maximum of **X1339.3125** among the measured paths.
The entrance starts at X1348, so none of these roots
reaches the 7160 source mouth or saves the rule.

[Compact evidence](evidence.json) · [Comparison rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E612-four-two-late-body-support
python3 -B "$experiment/body.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/body.py" --csv | diff -u "$experiment/results.csv" -
```
