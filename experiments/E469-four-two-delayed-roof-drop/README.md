# E469 · Shift the second warp-roof jump by one grounded update

R000 is the full-run reference. E122 and E442 reach the ordinary
X937.75 frame-7659 Y128 support and verify the World 8 latch on
7711. E131 and E442 reach X944.0625/Y128 on 7657 and leave too much
westward distance. The earlier mouth requires X812.9375 or less
on 7710. The goal is actual playable 8-1 on 7912, then an earlier
calibrated displayed axe.

E345 closes ordinary no-jump falls from its two measured slope
signatures and lock preparations. E442 retunes the force and
restart after fixed cap falls. E429 and E430 prepare the earlier
left-facing A8 reland at X837.0625/Y32 on 7578. Their force
variants test A30–A32 on 7579. The relaxed A31 route from X957
and raw +6 on 7634 has enough travel to reach the pipe by 7710
if reachable. A29 on **7580** instead reaches the 7634 downward
gate at **Y34** with fraction 120. It receives one ordinary
grounded movement change before the fresh jump. Compare whether
the altered launch force, height and contact row supply an earlier
useful westward support. This comparison ends at first pipe height
unless a candidate qualifies.

## Bounds

1. Verify the E429 and E430 pinned power-on movies, all eight
   measured same-position reland phases, the stock ROM, and the
   independent E122 and E131 terrain/first-support controls. Use
   the stock dry `CheckForJumping`, `JumpSwimSub` and ordered feet
   and sides. Compare running fresh A held 24–29 updates on
   7579 or 24–32 updates on 7580. For the latter compare every
   ordinary effective directional/B change on the prior ground
   row and require a running-class launch. Preserve both controller
   ports and all FM2 commands.
2. Use the E356 relaxed descending gate and E374 backward pace
   bound, then exact horizontal movement through the first
   downward sample. Keep greatest X per identical movement state
   and grant lesser X when applying the gate. Test all four
   horizontal effects through first pipe height with E350's stock
   foot and side order. A projected support must use X812.9375 or
   farther west by 7710 under the favorable E131 return allowance.
   Report granted positions separately from measured positions.
   Limit relaxed and backward comparison to eight million checks
   and exact comparison to eight million checks, 150,000 states
   per layer and 120 seconds. Report interrupted cohorts.
   If the 7710 gate admits no final support, score both A29 drops
   again with a four-pixel wider diagnostic cutoff. Compare the
   best endpoints with the optimistic E122 position, separately
   from the actual pipe gate.
3. A projected contender earns predecessor recovery and at most
   four NES input replays through 7711, followed by a pinned
   original-start candidate if a useful support or correct pipe
   entry survives. Keep bulk evidence in ignored
   `local/experiments/E469/`. Verify actual warp control 6, camera
   X770 and the intended World 8 entrance, then playable 8-1 and
   full-run timing for a real gain.

## Results

The cap reland provides eight measured horizontal phases on 7578
and 32 reachable motion states after the extra ground update.
The 15 new jump-timing cells admit 9,146 descending gate poses.
These include 369 positions attained at their exact horizontal
maximum. The other positions were granted to widen the bound.
None of the 15 cells reaches first pipe height at a pose that
projects to the 7710 mouth.

The 7580 A29 flight reaches its proposed Y34 gate on 7634 with
946 admitted position and motion pairs, including 22 positions
at the matching movement state's exact maximum. Both A29 cells
still empty before first pipe height when the comparison is
widened to X816.9375. That cutoff already gives 3.1875 pixels
more room than E122's optimistic X813.75 from its actual support.
No new physical drop qualified for an FM2 replay.

The relaxed and backward comparisons completed **2,809,088**
checks, and the exact comparisons completed **1,939,484**
checks without a cutoff. These results apply to the eight measured
A8 relands and the specified second-jump dates and holds. The
experiment did not produce an earlier World 8 latch.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E469-four-two-delayed-roof-drop/drop.py \
  | diff -u experiments/E469-four-two-delayed-roof-drop/evidence.json -
```
