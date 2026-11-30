# E463 · Carry the stacked-brick release through the 4-2 vine and pipes

R000 is the full-run record. Use the original-start
[E461 release movie](../E461-four-two-stacked-strip-release-phase/candidates/release-force.fm2).
The release retains 15/16 pixel over E458 through X1097.8125/Y176,
raw 40 and camera gap 131 on 7055. At equal dates this capped
path is 39/16 pixel behind E447. One update later its horizontal
position is 1/16 pixel ahead of E447's matching date. At the
measured lift pose on 7005 it is X972.8125/Y153 and camera X841.
E446's proven vine jump starts on the following update from
X972.75/Y153 and camera X841 one date earlier.

Test whether adding A one update later reproduces the E446 coin
brick clearance and vine activation at the translated X, and
compare pressing A on E446's original date. Translate the near
and far running jumps separately. Horizontally matched positions
still have different actor or area-parser timing. The ordinary
source mouth needs X1348–1356 on 7160 or earlier, and the
intended destination must stay 47/0 during the ensuing descent.

## Bounds

1. Authenticate the E461 trace through 7055 and the E447 pinned
   comparison. From 7004 in E461 use Right+B through 7163 except
   for three independent A holds. Compare A24 on 7005 or 7006,
   A29 on 7061 or 7062 and A18 on 7100 or 7101. This is eight
   tapes. After observing the first grid, select one live
   plant-free route with a measured running near-pipe pass and
   successful far jump. Keep its vine input fixed and compare
   near lengths 28–30 and far lengths 17–19 at the same dates.
   Run at most eight additional tapes. Follow the exact input
   dates, stock small Mario probes and ordinary controller play.
   Restore E461 and match original-start RAM through 7055.
2. Score actual vine activation, raw-40 carry, X1352 plant state,
   both pipe-top supports and the camera and parser phase on
   7152. Use the E289 ordinary ground input classes and exact
   E447 source-mouth screen on at most two distinct plant-free
   grounded Y128 roots from 7147–7152. Keep the 131-pixel gap
   invariant for normal forward movement. Try actual Down
   histories through 7160 with zero saved integer scroll. Allow
   1.5 million model checks and 160,000 live states per root,
   and at most six native Down continuations per root. Keep
   controller 2 and every FM2 command outside the edits.
   End each native batch at 7163 and limit total NES advances
   to 28,000, including restored prefixes.
3. Independently pin the best correct latch or closest new
   plant-free continuation from power-on, together with its
   matched native observations. For a latch, continue the same
   movie through 7240 and measure the actual room. An intended
   room qualifies for the World 8 pipe by 7710, playable 8-1
   by 7912 and then the calibrated displayed-axe comparison.
   Retain the selected tape if it supplies a distinct measured
   plant or source state. Keep bulk output under ignored
   `local/experiments/E463/`.

## Results

The eight date combinations and eight local length variants
retain the full original-start controls in the harness. The
7005 lift jump still bumps the vine on **7027**, now at
**X1027.8125/Y77**. The translated 7006 jump bumps it on **7028**,
at X1030.3125. The X1352 plant stays absent in all 16 tested
movies through 7163.

Near-pipe A29 on 7061 lands on 7099. With the 7062 launch it
lands on 7100. A on 7100 launches from the first schedule, but
Mario takes a stop at the source side. It is too early after
the second near jump. A on **7101** works after both. The
same-date A28 and A30 variations move the near support one
update earlier and later respectively. The far A17 variants
stop short, while A18 and A19 reach the same source-top date
and running position.

The [retained capped movie](candidates/stacked-shore-cap.fm2)
uses A24 from 7005, A29 from 7061 and A18 from 7101. It lands on
the source top on **7149** at X1332.8125/Y128, raw 40, force 92
and camera X1201. At **7152** it reaches **X1340.3125/Y128**
at raw 40 and a 131-pixel camera gap. Every compared sample
from 7005 through 7153 is **1/16 pixel** farther east than
E447 on the corresponding **one-update-earlier** frame.
At equal frame 7152, E447 is still **39/16 pixels ahead**.
This preserves a local phase and plant-free controller transfer.

The 457,676 ordered ground checks examine two of three distinct
measured source roots. Each modeled root offers 61 zero-scroll
mouth poses and six are tried. All 12 in-game Down attempts
match the projected latch date, X, camera and zero saved
scroll. The earliest actual latch is **7159 at X1348.9375**,
raw 15 and camera **X1217**. It has already picked up 66/8 on
7158. Pinned original-start FCEUX verifies that the **66/8
bonus room loads on 7233**. Every tested latch has 66/8 by 7163.
The capped movie keeps the same missing camera pixel and no
earlier correct 47/0 source or next-section timing is verified.

The three batches take 26,418 NES advances. Each restored
control matches all 52 available E461 observations. The
pinned capped and Down replays each match all 160 overlapping
native samples. Only the capped FM2 is retained. The exact
Down schedule and original-start room observation are recorded
in the compact evidence.

[Compact evidence](evidence.json) · [Result rows](results.csv)

In a fresh ignored local experiment directory, reproduce the
controller schedules and their replays. With those receipts
available, the last command regenerates the compact report.

```sh
set -o pipefail
experiment=experiments/E463-four-two-stacked-shore-vine
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
python3 -B "$experiment/compose.py" initial
python3 -B "$experiment/compose.py" lengths
python3 -B "$experiment/compose.py" mouth
python3 -B "$experiment/compose.py" pin
python3 -B "$experiment/compose.py" report | diff -u "$experiment/evidence.json" -
```
