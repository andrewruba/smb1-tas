# E452 · Start the backward-facing bridge acceleration earlier in 4-2

R000 is the full-run reference. Start from the original E130
[thin-strip movie](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
after the final held update, 6963. Mario is grounded at X876.75,
raw 24, force 140, facing 3 and moving east, with the side timer
at 1. E441's after-6968 search finds its fastest live transfer with
Left+B on 6969 and A6 on 6970. It reaches raw 40 on 6976, the bridge
at X917.75 on 6982 and the far shore at X1072.75 on 7044 with
gap 131. Test the still-uncovered fresh jumps on 6965–6969.

Stock `X_Physics` sees the previous facing when choosing friction.
`OnGroundStateSub` can then change the facing with Left before a
fresh jump. With raw and cached speed at least 25, the following
airborne Right can use running friction doubled to 456/256 while
the facing stays left. Early capped speed can help the bridge even
if an early turn costs a small amount initially. Measure any changed
lift support or camera hold instead of inferring it from X alone.

## Bounded comparison

1. Authenticate the pinned E130 and E441 power-on observations.
   Restore E130 after 6963 and verify every available overlapping
   RAM sample against pinned FCEUX. Try A starting on 6965–6969
   for 1, 2, 3, 4, 6, 8, 10 or 12 updates, with Right+B held on
   the jump. The previous grounded update choices are Right+B,
   Left+B and Left alone. Otherwise use Right+B through 7056.
   Keep both controllers outside the intended changes and retain
   all original FM2 commands. Allow 120 variations and 19,000
   native updates including controls. Score 6982, first live
   far-shore support, 7044 and 7056. Require live pace and at least
   131 integer camera pixels to bank a gain over E441.
2. If a faster measured path reaches the moving lift alive and
   on pace for the shore, compare up to 12 compositions which add
   a fresh A on 7003–7006 for 20, 24 or 28 updates while retaining
   the winning bridge edits. Check actual vine contact and raw
   capped X through 7056, and source plant allocation through
   7085 when a vine appears. Allow up to 9,000 additional native
   updates. Pin a useful faster shore or vine arrival in original-
   start FCEUX. Only a measured 132-pixel approach at adequate pace
   earns a separate source and calibrated full-run comparison.

If the bridge improves while the own trajectory misses far-shore
support, pin one fastest live bridge diagnostic through 7056.
Retain its verified positional gain and observed failure separately
from the established E441 shore route.

Keep unselected FM2s and bulk output under ignored
`local/experiments/E452/`.

## Results

All 120 changed movies complete in 18,309 native updates. The
restored control matches all 20 overlapping FCEUX RAM samples.
Eleven tapes make a measured west-side lift stop. No changed tape
reaches live far-shore support, so the conditional vine comparison
has no qualifying starting state.

The fastest [bridge movie](candidates/earlier-bridge-restart.fm2)
uses Left+B on 6965 and one Right+B+A update on 6966. It reaches
raw 40 on **6974**, two updates earlier than E441, and reaches
**X919.0625/Y161 on 6982** at gap 131. The position is **21/16
pixels ahead** of E441 on the same frame. It enters the lift's west
X band on 6986 at X929.0625/Y177. Its player box is already below
the lift's collision box. The position improvement does not survive
to a live shore state, and no earlier source input qualifies.

Pinned FCEUX from power-on matches all 94 native RAM observations
through 7056, including the faster bridge and later fall.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E452-four-two-earlier-bridge-restart
python3 -B "$experiment/restart.py" | diff -u "$experiment/evidence.json" -
```
