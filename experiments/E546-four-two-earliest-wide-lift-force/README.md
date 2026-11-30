# E546 · Carry the earliest wide floor forces through the lift

R000 is the full-run reference. E541 carries a last-hold facing
change to the plant-free source at X1347.6875 on 7155. It begins
on the later 6960 or 6961 ground support. The E215 archive
contains an earlier support on 6959. Its camera is X745, its
remaining straight hold has three to five updates, and its
earliest useful full-pace E441 transfer reaches X1072.75 at the
shore. E453 starts after the last held update and fixes the
air steering. E416 and E419 close the scoped 132-pixel hold
geometry. A different measured dry force could still convert
the earlier 6959 hold into an extra position sixteenth.

## Bounds

1. Authenticate the E215 `coast-001` native trace and pin
   E441's original-start fast shore. Admit each actual first
   dry Y176 support at X869–872 and camera X745 on 6959,
   with last hold on 6961–6963. Verify loaded side, floor and
   overhead rows. Match each admissible archived stock
   grounded update through that last hold. Match E441's
   launch and horizontal trajectory through 6982.
2. Compare effective nonnegative grounded direction and B
   masks from each retained floor phase through its own
   last held update. Continue those at integer separation
   131 or larger into fresh A4–A7 launches on 6968–6971.
   Use independently controlled air directions to 6982 with
   the verified `X_Physics`, `OnGroundStateSub`, brick
   probes and `ScrollHandler` rules. Keep the greatest X
   per exact motion, vertical branch and gap. Stop at 12
   million model checks and 120,000 states per layer.
3. Compare at most four projected physical improvements,
   choosing distinct launch or hold shapes where possible.
   A gap 131 needs a raw-40 lead over E441's X917.75 bridge
   and X1072.75 dry shore. A gap 132 or wider needs E541's
   X915.1875 bridge and X1070.1875 dry shore. Replay up to
   eight paths through 7056, including at most one
   neighboring A hold per recipe, with at most 32,000
   advances. Measure actual first support and the held gap.
   A useful shore earns original-start pinned FCEUX. A
   surviving path can try up to six supported vine jumps
   on 7003–7006 with A20, A22 or A24 through 7056 and
   reuse the measured near and tall approach in a
   separately bounded continuation. A frame-rule claim
   requires correct source descent and the calibrated
   World 8 pipe, playable 8-1 and full displayed axe.

Preserve the other controller, movie commands and opposing
directions. Keep bulk data under ignored `local/experiments/E546/`.

## Results

E215 supplies 140 admitted histories and 116 distinct first-floor
phases. The model matches 404 measured held-floor updates and 14
original-start E441 bridge updates, including the running arc and
clearance checks. It completes 6,667,707 comparisons.

| Last held frame | Archive histories | Best held X | Integer gap at camera X745 |
| ---: | ---: | ---: | ---: |
| 6961 | 52 | 873.3125 | 128 |
| 6962 | 52 | 875.6875 | 130 |
| 6963 | 36 | 876.75 | 131 |

Only the 6963 cohort advances to the jump comparison. Its 6970
launches with A4–A7 reach at most X917.75 on 6982, tying E441.
E457 already verifies the useful A5 lift and its equal-pace shore.
The 6971 launches reach X917.5. The one faster clear arc uses A4
on 6969 and reaches X918.0625 on 6982, 5/16 pixel ahead of E441.
The longer 6969 A5 reaches X903.0625 at the first head probe on
6976, 15/16 pixel short of X904. These earlier floor archives
therefore tie the best A4 pace and the A5 clearance deficit that
E462 found from the fixed final hold.

Two native trials use 7,347 advances with the restored control.
The A4 route reaches X918.0625/Y138/raw 40 at camera X787
on 6982. Its first lift side correction on 6986 leaves
X927.0625/Y146 at camera X797 with raw speed zero and a
fresh 16-update hold. The A5 replay actually bumps the brick at
X903.0625/Y141 on 6976 and subsequently falls below the lift.
Both outcomes match the corresponding E462 contacts. No live
shore gain or new original-start trial qualifies.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E546-four-two-earliest-wide-lift-force
python3 -B "$experiment/early.py" | diff -u "$experiment/evidence.json" -
```
