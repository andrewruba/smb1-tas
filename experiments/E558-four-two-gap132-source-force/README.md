# E558 · Carry all capped force phases into the gap-132 source

R000 is the timing reference. The E551 moving-lift and vine movie
reaches actual small-Mario source-pipe support on 7157 at X1332.3125,
Y128 and raw 40 with camera X1200. Its retained brake enters 47/0
on 7168. Test whether another horizontal force makes the foothold
ready for zero-scroll Down on 7167, without giving up any X or the
plant-free route.

Stock `LRAir` skips horizontal friction when Left and Right are
both released. An eastward airborne Right update at running cap
normally adds 228 modulo 256 to the horizontal force while moving
the same 40 sixteenths. Sixty-three eligible one-update releases can
select all 64 four-aligned forces. E332 tested this mechanism on the
different E311 route. E551 tested seven inherited brake substitutions
from its single force. Here the earlier stock controls produce the
different force values at the same actual 132-pixel source footing.

## Bounds

1. Authenticate the unbraked and correct-entry E551 original-start
   replays. Find the last 63 eligible airborne Rights up to the
   source footing on 7157. Use only updates whose movement and
   facing match the verified no-direction recurrence except for
   the force, and keep A, B and all other bits. Give each movie
   zero to 63 such releases, newest first. Replay 63 changed
   histories and the restored control through 7157. Allow 17,000
   native updates. Require unchanged position, camera, support
   date, vertical state and destination, and check the source
   plant slot. Keep distinct measured horizontal forces.
2. Compare all ordinary forward or stationary brake effects and
   independent Down from the live supported roots with the E289
   recurrence. Check the known E551 zero-scroll route from
   7157 through 7168. Scan through 7167 with a diagnostic grant
   of up to one added starting pixel to quantify the remaining
   mouth margin. Grant the extra position only for comparison.
   If 7167 has no actual plan, continue through 7168 and compare
   the preceding position and speed of safe recipes. Allow
   eight million checks through 7167 and eight million through
   7168, with E289's per-layer state limit.
3. Verify any earlier actual 47/0 Down from the original start
   in pinned FCEUX. Also allow one same-date recipe if it closes
   the safe-brake margin before the latch. Check zero saved
   scroll, camera at or west of X1216 and intended room by 7248.
   Only source by 7160, World 8 by 7710, playable 8-1 by 7912
   and calibrated displayed axe establish the timing goal.
   Preserve both ports, commands and opposing directions.
   Keep bulk evidence under ignored local E558.

### Match the brake on the earlier phase source

The new brake qualifies from E551's original force 80. Its 7157
position is one sixteenth east of E550's paired moving-lift route,
which has force 140. Remove Right on the seven latest eligible
E550 airborne updates to select force 80 while preserving A and
B. Follow the exact new brake on both movies. Add one original-start
FCEUX control through 7248 and compare each movement update, integer
X before Down, saved scroll and destination. This tests whether the
banked sixteenth changes the actual outcome at the same force.

## Results

The 63 changed histories and restored control take 11,317
native updates. They produce all 64 horizontal force phases
at the same original gap-132 pipe support on 7157. All 66
sampled positions, heights, movement states and camera values
agree with the original approach in every variant. The source
Piranha stays absent.

The exact brake comparison takes 1,040,282 checks. Eight
forces from 64 through 92 in steps of four admit Down on 7167.
The original force 80 qualifies without an airborne change.
On 7158–7166, hold Left on 7159 and both Left and Right on 7162.
Use neutral on the other seven updates, then Down on 7167.
The [original-start movie](candidates/capped-force-7167.fm2) enters
47/0 at X1348.9375, camera X1216 and zero saved scroll. The
intended room becomes playable on **7242**, one update earlier
than E551's retained brake. The fastest established 4-2 source
route still enters on 7161. This experiment measures the local
source and warp-room gain.

The force-matched control removes Right on 7151–7157 of the
older E550 approach. Both replays use the same brake and match
all ten horizontal speed and force updates. Their positions
differ by exactly **1/16 pixel** throughout the comparison.

| Observation | Earlier E550 position | E551 position lead |
| --- | ---: | ---: |
| Source support on 7157 | X1332.25 | X1332.3125 |
| Before Down on 7166 | X1347.9375 | X1348.0 |
| Down on 7167 | X1348.875 | X1348.9375 |
| Whole-pixel scroll on Down | +1 | 0 |
| Destination on 7169 | 66/8 | 47/0 |

The sixteenth moves the whole-pixel step to the update before
Down. Both movies advance 15 sixteenths on Down. Only the
faster approach remains in the same integer column, so the
descent repeats zero scroll and stays on the intended route.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E558-four-two-gap132-source-force
python3 -B "$experiment/phases.py" | diff -u "$experiment/evidence.json" -
```
