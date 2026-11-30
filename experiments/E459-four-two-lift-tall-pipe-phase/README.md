# E459 · Combine the earlier 4-2 lift with the late tall-pipe jump

R000 is the full-run reference. The best verified 4-2 source entry
is 7161, the World 8 pipe is 7711 and playable 8-1 starts on 7933.
A candidate needs a correct 47/0 source by 7160, World 8 by 7710,
playable 8-1 by 7912 and the calibrated displayed axe, verified
from power-on with pinned FCEUX.

Use [E455's 7101 jump](../E455-four-two-descending-source-phase/candidates/late-tall-pipe-clearance.fm2).
Left+B on 7100, 7101 and 7108 reaches X1234.9375/Y72 at raw 40
on 7109. One more sixteenth would enter the pipe's blocking
column one update early. E457 preserves X and camera but changes
horizontal force by 28 on 7044 with a one-row A release on 6975.
Combine the measured lift change and tall jump. A different force
can change the timing of the borrow during the three brake rows
or the approach to the source, even when the earlier cap motion
matches. X_Physics and LRAir let an ordinary capped airborne
coast alter force without altering the running step.

## Bounds

1. Authenticate the E455 and E457 original-start ROM, FCEUX
   and RAM evidence. Replay stock E455 and its one-row A5 variant
   through 7163, recording full RAM at the lift, shore, prepared
   7099 footing, 7109 side probe, 7110 crossing and source
   top. Confirm whether the phase difference is isolated to
   acceleration force on 7099.
2. Use both measured FM2 histories and up to ten cap-coast
   preparations per history from selected documented airborne
   cap rows between 7045 and 7098. Verify parity of X, Y,
   camera, actors and motion on 7099 before using a preparation.
   Compare exact ground and air horizontal steps from 7100 to
   7112 with the running 7101 jump. Keep the stock terrain and
   first right side probe, allowing Right+B, B or Left+B each
   update, with no more than four Left+B rows. Compare the
   strongest states within 8/16 pixel of the unbraked pace.
   Preserve equal-X force differences and keep a legal input
   history per state. Cap the comparison at 4,000,000 exact
   advances and 140,000 distinct states per layer. Replay up
   to twelve new leaders through the pipe clearance in native
   NES playback and match the pinned restored control.
3. Carry up to eight replayed leaders through the late jump held
   12, 13, 14, 18, 22, 23, 24, 25, 26 or 27 updates. Measure the
   first source contact and farthest top support at camera X1216
   or earlier through 7160. Include the inherited E455 hold and
   compare one-row retuning on 7148–7158 on up to four competitive
   descents. A true safe mouth earns Down on the first attainable
   frame and full continuation. A changed source contact or
   strong retained phase earns one pin from power-on. Allow at
   most 220 replay histories and 80,000 total native advances
   after the initial measurement. Keep bulk data under ignored
   local/experiments/E459 and preserve both ports and FM2 commands.

### Carry the best source brake across the lift phases

The first one-row source comparison admits Left+Right+B on
7151 after the A13 tall-pipe descent. Transfer that exact row
to the verified earlier-lift clearance leaders using A13 and
A14. Score each through 7160. This adds at most 14 histories
within the existing ceiling. Pin the strongest real earlier-lift
composition from power-on.

### Reach the last camera-safe sixteenth earlier

The A13 comparison provides shallow Y128 support on 7148 at
full running speed. An exact grounded calculation gives
X1344.9375 at raw 40 on 7153, then X1346.4375 and X1347.9375
with Left+Right+B on 7154 and 7155. Both later steps are at
raw 24. This would match E450's last camera-safe position one
frame sooner. Check the pair on the eight clearance prefixes
at A13 and test independent Down on the following update for
the fastest earlier-lift result. This adds at most nine movies,
bringing the cap to 230 native histories and 100,000 native
advances. Pin the strongest earlier-lift result with the best
camera-safe top position.

For the single immediate-Down diagnostic, verify one additional
original-start FCEUX replay through 7290 and record the loaded
room and its first player-control update.

## Results

Power-on replays reproduce 65 archived E455 samples. The 6975
release gives lift support on 6986 and preserves the original
footing on 7099. The only RAM change on 7099 is horizontal
force, 228 instead of 200. With the inherited brake, Mario
reaches X1235.0625 before collision on 7109, **1/16 pixel
inside** the blocking column and 2/16 ahead of E455 before
the game moves him one pixel west and stops his run.

The 22 cap preparations give 12 distinct, physically measured
7099 force states at the same position. All match full RAM
except the force byte. The 51,186 exact movement checks give
459 distinct finishing movement states within the eight-sixteenth
window. All 12 selected native paths match the 156 modeled
movement updates. Several of the A5 paths regain the original
clearance and X1242.4375 at raw 40 on 7112, while keeping a
different fractional force.

The source comparisons complete **225 native histories and
93,131 advances**, including all phase and clearance batches
and restored controls. They see 15 first source stops, all on
7148. The one-row brake transfer reaches X1347.6875 on 7156.
The late two-row brake gives a stronger result. It preserves
the earlier lift release, uses hold A13 on 7101–7113 and
applies Left+Right+B on 7154 and 7155. For the
[selected movie](candidates/lift-tall-pipe-phase.fm2), the
pinned original-start replay matches all 19 sampled native
RAM states and reaches:

| Frame | X | Y | Raw speed | Camera | Destination |
| --- | ---: | ---: | ---: | ---: | --- |
| 7148 | 1332.4375 | 128 | 40 | 1201 | 47/0 |
| 7153 | 1344.9375 | 128 | 40 | 1213 | 47/0 |
| 7154 | 1346.4375 | 128 | 24 | 1215 | 47/0 |
| 7155 | 1347.9375 | 128 | 24 | 1216 | 47/0 |

The movie matches E450's last safe X **one frame earlier**.
An independent original-start Down on 7156 enters at
X1349.3125 with raw 22 and two pixels of saved scroll. It
initially reads 47/0, then changes to 66/8 on 7157. The
bonus room loads on **7230** and becomes playable on **7247**.
This confirms an earlier safe approach and wrong-room latch.
The intended source, World 8 latch and 8-1 timing do not advance.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E459-four-two-lift-tall-pipe-phase
python3 -B "$experiment/phase.py" | diff -u "$experiment/evidence.json" -
```
