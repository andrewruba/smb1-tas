# E515 · Find a later first stop on the fast 4-2 source line

Use R000 as the timing reference and E512 as the parent setup. E512's
plant-free gap-123 line gives two successive eastward corrections after
a deep contact at X1333.0625 on 7145. Its position-only bound allowed
eastward acceleration on the first recovery update. The actual contact
sets collision bits to 0xfe. The next movement reads this mask before
the terrain routine resets it. Measure what a blocked update costs
and look for a first stop an update farther east.

## Bounds

1. Authenticate the pinned E512 source, Y137 stop and two-east movies,
   and the complete E512 tall-jump archive. Compare every distinct
   plant-free right-masked first stop on 7144–7145 against a ceiling
   that on the very next update allows at most one eastward pixel at
   raw zero. Thereafter allow E512's optimistic acceleration and free
   preterminal corrections. Verify the actual 7146–7148 correction
   sequence and keep sources outside this mask class separate.
2. Check the vertical return from the pinned Y144 foot. Use verified
   dry jump constants to compare each distinct speed class and first
   A release times through the first downward return to Y128. Confirm
   against an original-start game trace and scope the model to free
   vertical movement from that foot, before any later terrain contact.
3. From the three latest distinct capped Y112 support dates in the
   E512 archive, use the matching untouched input prefix. Compare a
   fresh A on the next update or one or two updates later, each with
   holds of 1–32 updates. Keep Right+B, preserve simultaneous inputs
   in the source prefix, both controller ports and movie commands.
   Branch once per support using the bounded native harness. Allow
   288 changed histories and 46,000 advances including native controls.
   Inspect 7143–7160 for safe first stops and shallow feet, and separate
   wrong-room pointer changes from walls. Independently replay useful
   new timings from the original start.
4. Require a shallow pipe foot with camera X1216 or earlier and the
   doorway at X1348, then verify intended 47/0 latch by 7160, World 8
   pipe by 7710, playable 8-1 by 7912, and calibrated displayed axe.
   A passing position bound only earns targeted controller trials.
   Keep full output under ignored `local/experiments/E515/`.

### Observe the return past the deadline

From the original-start 7148 foot, try 1–6 A updates on the
immediate launch with each of the four horizontal pad masks from
E512. Follow with Right+B until 7172. Allow 24 histories and 7,900
advances. Record the earliest actual camera-safe Y128 support and
the closest shallow foot, even when they fall after 7160. Independently
replay an actual return so the distinction between the free-arc
crossing and the terrain support is observable.

## Results

The E512 archive has 12 different first-stop dates and heights in this
mask class. Every 7144 stop falls at least 23/16 pixel short by 7160.
For both pinned 7145 stops, enforcing the first blocked update reduces
the generous ceiling from X1348.0625 to **X1347.1875**, 13/16 pixel
short. Later updates still get the favorable acceleration and correction
allowance, without requiring a compatible vertical pose.

The 288 launch and release histories take 40,104 native advances.
Sixteen produce a camera-safe first stop, ten on 7144 and six on 7145.
The best shallow foot ties the parent's X1339.0625/Y128 on 7147 at
camera X1216. None of these regular tall launches first stops on
7146 or later while the camera and intended room pointer are safe.

From the Y144 foothold on 7148, the shortest free arcs take 17, 20
and 17 updates to descend to Y128 or deeper across the three stock
speed classes. The short original-start jump matches 15 vertical
updates. A separate 24-history native comparison observes 20 actual
shallow returns. The [earliest pinned return](candidates/late-shallow-return.fm2)
uses a one-update A press with Left+Right+B on 7149 and lands at
**X1338.3125/Y128 on 7165**, with camera X1211 and pointer 47/0.
All 25 native samples match original-start FCEUX. The best
camera-safe foot across the late trials is X1343.75 on 7171.
The earliest terrain return is five updates after the source deadline.

An earlier interior foothold or a different means of retaining the
room pointer would reopen the recovery. These inputs admit no 7160
source mouth or downstream timing replay.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E515-four-two-masked-pipe-recovery
python3 -B "$experiment/recovery.py" | diff -u "$experiment/evidence.json" -
```
