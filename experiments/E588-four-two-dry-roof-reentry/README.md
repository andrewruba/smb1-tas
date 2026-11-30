# E588 · Check support after a brief dry 4-2 roof departure

R000 is the timing reference. E579 reaches the right pipe
at X935.5625 on 7660 at raw −24 and has a favorable
7710 position of X814.0625. The ordinary drop comparisons
stop if Mario lands back on the roof. E357 covers a first
fresh jump, before a possible second jump. Check a first
dry walk-off with no new A, an inward shallow reland and
a second takeoff or walk-off. A true Y32 reland can carry
a different X phase, facing and vertical fraction.

## Bounds

1. Authenticate the original-start E122 and E579 controls,
   the intended 7161 source and 7236 room, E146's opening
   cap and the active X770 warp lock. Use the loaded E025
   roof, shallow feet and side rows and the unmodified
   game movement. Check the two retained control drops.
2. From the measured 7596 cap position, grant all initial
   raw speeds and the favorable stock ground-speed
   relation, including early caps and skids. Check every
   admitted outward X and raw-speed pair on 7626–7635,
   starting at the earliest possible X957 crossing. Grant
   fall forces 96, 112 and 144 and enumerate every stored
   vertical fraction. During a dry fall allow up to two
   raw units of westward acceleration per update. Check
   exact shallow foot and side tiles at Y32–36. Grant a
   reset from the east wall separately and bound its
   distance to the roof. Allow 1.5 million arithmetic
   steps. Report the earliest relaxed entry and the
   earliest possible next dry release or fresh jump.
3. Check E342 and E348's earliest-position bounds for the
   second dry departure against the stronger E579 X for
   7710. Verify the fresh jump's first downward roof
   sample against E357's cap-only distance cutoff. Use
   the existing model receipts for both dry profiles and
   every retained slow-force profile. A surviving route
   earns a separate bounded exact controller recovery
   and one original-start FCEUX pin through useful
   footing, with both ports, commands and opposing
   directions preserved. An earlier World 8 candidate
   needs actual entry by 7710, playable 8-1 on 7912 and
   the calibrated displayed axe. Keep bulk work ignored.

## Results

The two original-start control falls match all 58 ordered
updates. E579 leaves the roof at X957.375 and raw +9 on
7632. Its four shallow samples end at X958.6875 on 7636.
Even if raw speed drops by two on every update, X on that
last shallow sample is still at least 958.375, east of the
first roof foot contact.

Across all speed and position grants the first possible
shallow Y32 reland is **7633**. It requires a granted
7632 run-off at X957 and raw +1. The next update at raw
−1 would bring Mario back to X956.9375. All three fall
forces first admit that same relaxed date. No controller
path to the granted pair was established.

| Fall force | Shallow samples after first departure | Earliest granted reland | Westmost granted X after an east-wall stop in that window |
| ---: | ---: | ---: | ---: |
| 96 | 5 | 7633 | 976.125 |
| 112 | 4 or 5 | 7633 | 976.125 |
| 144 | 4 | 7633 | 976.75 |

The screen uses 19,773 ground checks and 91,243 shallow
fall checks. A final ordinary departure after the reland
can start no earlier than **7634**. E342 and E348 already
grant all 820 possible outward X and speed pairs on that
date. Their favorable return reaches only X814.25 when
the separate wall allowance is included, **3/16 pixel
east** of E579's favorable X814.0625. The clear-shaft
bounds are X820.0625 at force 96 and X818.0 at force 112.
A later final departure leaves less return time even
if there is another brief reland first.

A fresh dry jump after the relaxed reland reaches its
first descending roof-height sample no earlier than
**7654**. The cap-only distance to E579's favorable
position requires that sample by **7652**. Neither
continuation qualifies for a changed controller replay.
The best verified World 8 latch remains 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E588-four-two-dry-roof-reentry
python3 -B "$experiment/reentry.py" | diff -u "$experiment/evidence.json" -
```

The comparison reads the E122 and E579 FCEUX archives
and the completed local E348 receipts.
