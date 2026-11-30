# E580 · Turn from the intermediate 4-2 near-lip roof relands

Use R000 for timing. E579 reaches X935.5625 on 7660 at
raw −24. Even the favorable 7710 projection is 18/16 pixel
east of the pipe mouth. Its no-jump turn carries raw +9
through its 7632 roof departure. The E253 scouts observe
real Y32 relands in between the independently checked
7625–7626 and 7631 roots. These enter the lip from a
different movement phase. E253 followed its first three
steering updates with fixed Left. Check whether later
ground and air inputs preserve a better support, including
both fast and slow observed dry drop patterns.

## Bounds

1. Authenticate E253's scout movie hashes, measured
   7627–7630 Y32 roof relands east of X954 and west
   of X957 and the intended 7161 source. Require the
   physical 7236 room, camera X770, warp control 6,
   zero vertical speed and force at the footing, and
   the stock E025 terrain. Keep the complete observed
   motion and vertical fractions. Recheck one E253
   and the E579 original-start controls against the
   ordered model and verify the support comparators.
2. Test every effective ordinary non-A ground effect
   after these actual relands through first dry east
   release on 7628–7633. Use all four airborne
   directions below the brink throughout the drop.
   Admit both previous dry fall signatures, preserve
   exact X and motion, and end on first Y128 support
   or the checked support date. Exclude fresh A,
   a second roof reland and the separate east wall.
   Use up to two million ground moves in total and
   three million air moves and 150,000 states per
   date and fall pattern. Keep any truncated cohort
   and comparable controls explicit.
3. Require raw −24 and improve the respective measured
   support by one sixteenth on 7656–7660. Targets are
   X948.625, X944.0, X941.25, X937.6875 and X935.5.
   Require X933.0 or X930.5 on 7661 or 7662 to improve
   upon E579's favorable position at the later date.
   Rank qualifying supports by favorable X on 7710.
   Permit one changed native replay and one restored
   archive control in at most 8,200 advances. Pin the
   strongest qualifying path from original start
   through support in FCEUX. A plausible 7710 route
   then needs actual World 8 by 7710, playable 8-1
   on 7912 and the calibrated displayed axe. Preserve
   both ports, commands and simultaneous directions.
   Keep bulk output under ignored E580.

### Later exits from the earlier airborne relands

The recorded 7627–7630 states have no improving first
support. Their fastest dated turns cannot use as slow a
first outward step as E579. E543 and E548 reconstruct
all ordinary airborne steering from two stock pinned
prefixes through the 7625 and 7626 Y32 relands. Their
previous comparisons stop at 7628 releases. A farther-west
reland could take a longer grounded brake than those
starting near the brink, so check the later run-offs.

Reconstruct E543's 280 and E548's 1,199 exact relands
and compare the existing receipts. From those states use
the same ground and fall inputs for a first dry release
on 7629–7633, discarding earlier releases. Use the same
dated support targets, a separate limit of two million
ground moves and 150,000 ground states, and three million
air moves and 150,000 air states per date and signature.
Keep the same single verification allowance. No new
airborne takeoff dates or post-support controls enter this
extension.

## Results

The archived E253 scouts supply 123 measured relands and
116 distinct starting states. All 12 release and fall
comparisons finish in **12,990 ground moves** and **14,108
fall moves**. The slowest outward step on 7632 is raw +13.
E579's verified raw +9 on the same date starts its turn
with a stronger westward projection. No E253 continuation
reaches a same-date target.

| First release | E253 minimum outgoing raw speed | Earlier E543/E548 minimum outgoing raw speed |
| ---: | ---: | ---: |
| 7628 | +24 | Outside the later-exit comparison |
| 7629 | +21 | +19 |
| 7630 | +18 | +19 |
| 7631 | +15 | No release |
| 7632 | +13 | No release |
| 7633 | +10 | No release |

The E543 and E548 reconstructions exactly match the
previous receipts and include all 280 and 1,199 relands.
Incoming raw speeds are at least +32 and +29,
respectively. The later-release comparison takes
**128,280 ground moves** and **33,076 fall moves**.
Every path remaining on the roof after 7629 leaves on
7630. The 7629 and 7630 exits produce no earlier or
farther-west right-pipe support at the required pace.

All 256 carry bytes map to the two verified dry patterns.
The first shallow Y128 pipe sample is 28 updates after a
fast departure and 29 after a slow one. On the fast
pattern's second shallow sample, a raw −24 pose within
any comparison target would already have been above the
right pipe one update earlier. The terrain check confirms
the unobstructed sides and the prior foot tile throughout
those X ranges.

No changed candidate qualifies for original-start replay.
E579 remains the stronger 7660 support and the fastest
verified World 8 latch remains 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E580-four-two-intermediate-roof-reland-turn
python3 -B "$experiment/reland_turn.py" --play | diff -u "$experiment/evidence.json" -
```
