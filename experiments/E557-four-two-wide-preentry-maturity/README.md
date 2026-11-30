# E557 · Measure the last safe preparatory steps on the 7161 source route

R000 is the displayed-axe reference. E311 and E289 enter
the intended source on 7161 and start the warp room on
7236. E435's stronger gap-133 route reaches X1347.9375 at
camera X1214 on 7159. Its 7160 step reaches X1349 but
carries +2 scroll. It enters correctly on 7161 and holds
X1349.9375 at camera X1216. E306 and E332 bound an earlier
ordinary zero-scroll entry from the capped approach, and
E529 closes the deliberately missed one-foot landing.
Their respective objectives leave the most advanced
usable preparatory position and braking speed for a real
7161 entry unmeasured. A changed phase could hold a new
sixteenth in the preparatory window and still preserve
the intended destination.

## Bounds

1. Authenticate E435's `fceux-wider`, E289's `wide-0`
   and E311's `fceux-transfer-001` observations
   against their original-start inputs. Confirm the
   grounded Y128 footing on 7151, the stock source
   tile probes, horizontal recurrence and camera
   through the matched 7161 latches. Check
   `ScrollHandler`, `DoFootCheck` and `HandlePipeEntry`.
2. From those three fixed physical supports, vary all
   effective dry grounded directional and B inputs
   without A through 7160. Retain absolute sixteenth
   X, exact motion, actual gap and ordinary positive
   camera changes. Admit only dry top support and
   camera X1216 or earlier. Test effective Down on
   7160 or 7161, requiring valid shallow mouth and
   zero saved whole-pixel scroll. Keep all distinct
   physical states. At equal states preserve the
   path with the greatest X across 7159 and 7160,
   then the lowest raw speed at that same position.
   Bound each root to 1.5 million updates and
   150,000 states per layer.
3. Compare positions and raw speed only among paths
   which also reach a predicted correct source.
   Prefer a true earlier latch, then greater X by
   7159, then an earlier more mature same-column
   brake with lower speed or a further 7160 fraction.
   An improvement over the E435 preparatory trace
   earns at most two original-start FCEUX replays of
   neighboring shapes through 7240, with at most
   14,480 total emulator advances. Require 47/0
   through actual descent and the intended room.
   An earlier latch earns World 8 by 7710, playable
   8-1 by 7912, and calibrated original-start axe
   verification before any timing claim.

Preserve both controller ports, FM2 commands and
opposed directions. Keep bulk output under ignored
`local/experiments/E557/`.

### Keep an extra pixel of camera reserve

The first comparison ties E435's overall preparatory
position. At E289's stronger camera X1215, the new
calculation reaches a further sixteenth than E289's
two measured brakes. Compare E435 and E289 under the
same X1215 ceiling. Authenticate E289's second replay
and score against both existing X1215 entries. Use
the same fixed footing and per-root movement bounds.
An earlier mature position at the stronger camera
qualifies for the original-start replay allowance
above. Keep 47/0 throughout descent and verify the
actual 7236 room date.

## Results

The movement recurrence matches all 30 archived dry
updates from the three original-start footholds. The
five comparisons complete 69,028 checks. They count
190 zero-scroll latch choices on 7161 across both
camera ceilings, and zero on 7160. The X1216 search
ties E435's preparatory position, with X1347.9375
and raw 19 on 7159.

Under camera X1215, the E435 start reaches at most
X1347 on 7159 among valid continuations. The E289
start reaches **X1347.0625 at raw 18**, two sixteenths
ahead of its first original-start brake and one ahead
of its second. In the [retained movie](candidates/earlier-source-prep.fm2),
the first four steps after support use Right+B,
Right, Left and Left+Right. Mario then coasts with
no buttons through 7160 and presses Down on 7161.
The order keeps one more sixteenth than both E289
controls on 7160 with a raw speed of 16.

| Movie | 7159 X / raw | 7160 X / raw | 7161 X / raw | Latch camera |
| --- | --- | --- | --- | ---: |
| E289 first brake | 1346.9375 / 19 | 1348 / 17 | 1348.9375 / 15 | 1215 |
| E289 second brake | 1347 / 18 | 1348 / 16 | 1348.875 / 14 | 1215 |
| E557 | 1347.0625 / 18 | 1348.0625 / 16 | 1348.9375 / 14 | 1215 |
| E435 | 1347.9375 / 19 | 1349 / 17 | 1349.9375 / 15 | 1216 |

Original-start FCEUX verifies the new preparation
and zero-scroll 47/0 entry on **7161**. The camera
stays at X1215 during descent and the intended room
is playable on **7236**. The useful gain is confined
to the X1215 approach. The earlier source date and
frame rule remain open.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E557-four-two-wide-preentry-maturity
python3 -B "$experiment/maturity.py" | diff -u "$experiment/evidence.json" -
```
